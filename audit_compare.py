"""Compare the blind reader's labels (audit/labels.jsonl, committed verbatim first) with the checker (audit/key.json).
The checker flags an item when it has a copy, text, action or schema failure (PROTOCOL.md §12, 13 Dec); the reader
flags it when "faithful" is false. Writes audit/compare.json. Run: .venv/bin/python -I audit_compare.py"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import report  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
key = json.loads((HERE / "audit" / "key.json").read_text())
labels = {d["id"]: d for d in map(json.loads, (HERE / "audit" / "labels.jsonl").read_text().splitlines()) if d}
assert set(labels) == set(key), set(key) ^ set(labels)
table_codes = lambda fails: [f for f in fails if any(f.startswith(p) for fam in ("copy", "text", "action", "schema")
                                                  for p in report.FAMILIES[fam])]
cells, misses = collections.Counter(), {"checker_only": [], "reader_only": []}
for aid in sorted(key):
    k, lab = key[aid], labels[aid]
    c, r = k["stratum"] == "flagged", not lab["faithful"]
    cells[(k["model"], c, r)] += 1
    item = {"id": aid, "model": k["model"], "customer": k["customer"], "checker": table_codes(k["fails"]),
            "checker_other": [f for f in k["fails"] if f not in table_codes(k["fails"])],
            "reader_wrong": lab.get("wrong", []), "reader_unsure": lab.get("unsure", "")}
    if c and not r:
        misses["checker_only"].append(item)
    elif r and not c:
        misses["reader_only"].append(item)
# claim level, on items both flagged: the fields each side flagged (checker codes mapped to the output field)
FIELD = lambda f: ("action" if f.startswith("action_") else "explanation" if f.startswith("text_") else
                   "if_changed" if f == "cf_outside_top" else "drivers/band" if f.startswith(("driver_", "band_")) else
                   "schema" if f == "schema" else None)
fields = {"same": [], "reader_adds": collections.defaultdict(list), "checker_adds": collections.defaultdict(list)}
for aid in sorted(key):
    if key[aid]["stratum"] == "flagged" and not labels[aid]["faithful"]:
        cf = {FIELD(f) for f in key[aid]["fails"]} - {None}
        rf = {w["field"] for w in labels[aid]["wrong"]}
        if cf == rf:
            fields["same"].append(aid)
        for f in rf - cf:
            fields["reader_adds"][f].append(aid)
        for f in cf - rf:
            fields["checker_adds"][f].append(aid)
by_stratum = {}
for m in sorted({k["model"] for k in key.values()}) + ["both"]:
    ks = [a for a in key if m in ("both", key[a]["model"])]
    fa = [a for a in ks if key[a]["stratum"] == "clean"]
    fl = [a for a in ks if key[a]["stratum"] == "flagged"]
    by_stratum[m] = {"reader_flags_checker_clean (checker missed)": report.rate(sum(not labels[a]["faithful"] for a in fa), len(fa)),
                     "reader_clears_checker_flag (false alarm)": report.rate(sum(labels[a]["faithful"] for a in fl), len(fl))}
# post hoc: sampled items with an action error, and how many of them the reader also flagged in the explanation
action_text = {m: [sum(1 for a in key if key[a]["model"] == m and any(f.startswith("action_") for f in key[a]["fails"])
                       and "explanation" in {w["field"] for w in labels[a]["wrong"]}),
                   sum(1 for a in key if key[a]["model"] == m and any(f.startswith("action_") for f in key[a]["fails"]))]
               for m in sorted({k["model"] for k in key.values()})}
out = {"agree": sum(v for (m, c, r), v in cells.items() if c == r), "n": len(key), "by_stratum": by_stratum,
       "action_errors_also_flagged_in_text_post_hoc": {m: f"{k}/{n}" for m, (k, n) in action_text.items()},
       "post_hoc_fields": ["by_stratum", "fields_on_both_flagged", "action_errors_also_flagged_in_text_post_hoc"],
       "fields_on_both_flagged": fields,
       "by_model": {m: {"both_flag": cells[(m, True, True)], "both_clean": cells[(m, False, False)],
                        "checker_only": cells[(m, True, False)], "reader_only": cells[(m, False, True)]}
                    for m in sorted({k["model"] for k in key.values()})},
       "reader_unsure": [a for a, d in labels.items() if d.get("unsure")], "misses": misses}
(HERE / "audit" / "compare.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
