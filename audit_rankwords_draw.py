"""Fresh blind sample for the rank-word rule (PROTOCOL.md §12, critic Q2): up to 15 sentences it flags and 15 rank-word
claims it passes, from all conditions and both models, leaving out the 40 audited first tries. Writes
audit/rankwords_packet.md (shuffled, no models, no verdicts) and audit/rankwords_key.json.
Run: .venv/bin/python -I audit_rankwords_draw.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import check  # noqa: E402
import explain  # noqa: E402
import rankwords  # noqa: E402
import report  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
AL = report.PB["aliases"]
audited = {(k["model"], k["customer"]) for k in json.loads((HERE / "audit" / "key.json").read_text()).values()}
pools = {"flagged": [], "passed": []}
for f in sorted((HERE / "results" / "calls").glob("*.jsonl")):
    for line in f.open():
        r = json.loads(line)
        m = f.stem.split("__")[0]
        if r["condition"] == "true" and (m, r["customer"]) in audited:
            continue
        try:
            text = json.loads(r["raw"])["explanation"]
        except (ValueError, KeyError, TypeError):
            continue
        for s in check.SENTENCE.split(text):
            if s.rstrip().endswith("?"):
                continue
            claim = any(rankwords._feature_at(s[c.end():], r["table_shown"], AL) for c in rankwords.CLAIM.finditer(s))
            if claim:
                item = {"model": m, "condition": r["condition"], "customer": r["customer"], "seed": r["seed"],
                        "sentence": s.strip(), "table": r["table_shown"]}
                pools["flagged" if rankwords.flags(s, r["table_shown"], AL) else "passed"].append(item)
rng = np.random.default_rng(20261214)
picked = [(st, pools[st][j]) for st in ("flagged", "passed")
          for j in sorted(rng.choice(len(pools[st]), min(15, len(pools[st])), replace=False))]
order = rng.permutation(len(picked))
key, parts = {}, []
for n, k in enumerate(order, 1):
    st, it = picked[k]
    rid = f"R{n:02d}"
    key[rid] = {k2: it[k2] for k2 in ("model", "condition", "customer", "seed")} | {"stratum": st}
    parts.append(f"## {rid}\n\nThe table:\n```\n{explain.user_message(it['table'])}\n```\n\nThe sentence:\n> {it['sentence']}\n")
(HERE / "audit" / "rankwords_packet.md").write_text("\n".join(parts))
(HERE / "audit" / "rankwords_key.json").write_text(json.dumps(key, indent=1))
print("pools", {k: len(v) for k, v in pools.items()}, "drawn", len(key))
