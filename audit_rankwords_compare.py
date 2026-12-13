"""Compare the blind reader's verdicts (audit/rankwords_labels.jsonl, saved verbatim first) with the rank-word rule
(audit/rankwords_key.json). A false alarm: the rule flags and the reader says "right". A miss: the rule passes and the
reader says "wrong". "none" and "unsure" are counted apart. Writes audit/rankwords_compare.json.
Run: .venv/bin/python -I audit_rankwords_compare.py"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import report  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
key = json.loads((HERE / "audit" / "rankwords_key.json").read_text())
lab = {d["id"]: d for d in map(json.loads, (HERE / "audit" / "rankwords_labels.jsonl").read_text().splitlines()) if d}
assert set(lab) == set(key), set(key) ^ set(lab)
cells = collections.Counter((key[i]["stratum"], lab[i]["verdict"]) for i in key)
n_f = sum(v for (s, _), v in cells.items() if s == "flagged")
n_p = sum(v for (s, _), v in cells.items() if s == "passed")
out = {"cells": {f"{s}/{v}": c for (s, v), c in sorted(cells.items())},
       "false_alarms": report.rate(cells[("flagged", "right")], n_f),
       "misses": report.rate(cells[("passed", "wrong")], n_p),
       "disagreements": [dict(id=i, **key[i], reader=lab[i]) for i in sorted(key)
                         if (key[i]["stratum"], lab[i]["verdict"]) in {("flagged", "right"), ("passed", "wrong")}
                         or lab[i]["verdict"] in ("none", "unsure")]}
(HERE / "audit" / "rankwords_compare.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
