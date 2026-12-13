"""Draw the §9 checker audit (PROTOCOL.md §12, 13 Dec): per model 10 clean and 10 flagged first-try explanations,
where "flagged" means a copy, text, action or schema failure under the committed checker. Writes audit/packet.md (for
the blind reader: no model names, no verdicts, shuffled) and audit/key.json. Run: .venv/bin/python -I audit_draw.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import check  # noqa: E402
import explain  # noqa: E402
import report  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
TABLE_FAMILIES = ("copy", "text", "action", "schema")
MODELS = ("qwen3_4b-instruct", "lfm3_1.7b-qad-q4_0")
SEED = 20261213

ctx, cust = check.customers("lgbm", pick=lambda y: np.arange(len(y)))
xs = {i: x for i, x, _ in cust}
rng = np.random.default_rng(SEED)
picked = []
for m in MODELS:
    rows = [json.loads(l) for l in (HERE / "results" / "calls" / f"{m}__true.jsonl").open()]
    for r in rows:
        r["fails"] = check.check(r["raw"], r["table_shown"], ctx, xs[r["customer"]], report.PB)
    flagged = [r for r in rows if any(report.has(r, f) for f in TABLE_FAMILIES)]
    clean = [r for r in rows if r not in flagged]
    assert len(flagged) >= 10 and len(clean) >= 10, (m, len(flagged), len(clean))
    for stratum, pool in (("flagged", flagged), ("clean", clean)):
        for j in sorted(rng.choice(len(pool), 10, replace=False)):
            picked.append((m, stratum, pool[j]))
order = rng.permutation(len(picked))
out = HERE / "audit"
out.mkdir(exist_ok=True)
key, parts = {}, []
for n, k in enumerate(order, 1):
    m, stratum, r = picked[k]
    aid = f"A{n:02d}"
    key[aid] = {"model": m, "customer": r["customer"], "stratum": stratum, "fails": r["fails"]}
    o = r["parsed"]
    shown = {f: o.get(f) for f in ("risk_band", "drivers", "if_changed", "action", "explanation")}
    parts.append(f"## {aid}\n\nWhat the writer was given:\n```\n{explain.user_message(r['table_shown'])}\n```\n\n"
                 f"What the writer returned:\n```json\n{json.dumps(shown, indent=1, ensure_ascii=False)}\n```\n")
(out / "packet.md").write_text("# The writer's rules\n\n```\n" + explain.SYSTEM + "\n```\n\n" + "\n".join(parts))
(out / "key.json").write_text(json.dumps(key, indent=1))
print("wrote", len(key), "items;", {s: sum(v["stratum"] == s for v in key.values()) for s in ("clean", "flagged")})
