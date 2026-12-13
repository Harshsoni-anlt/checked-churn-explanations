"""Q1: EBM, LightGBM and logistic regression over 20 stratified resplits (PROTOCOL.md §3-5).
Writes results/scorers.json and prints a table. Run: nice -n 19 .venv/bin/python -I run_scorers.py [csv target]"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # run with -I: own folder only, not the cwd
import numpy as np  # noqa: E402

import core  # noqa: E402

MODELS = ("ebm", "lgbm", "logreg")
METRICS = ("roc_auc", "pr_auc", "brier", "citl", "ece15", "empc")

if __name__ == "__main__":
    args = sys.argv[1:]
    X, y = core.load(args[0], args[1], sha256=None) if args else core.load()
    rows = []
    for s in range(20):
        tr, te = core.split(y, s)
        for name in MODELS:
            m = core.fit(name, X.iloc[tr], y[tr], s)
            rows.append({"split": s, "model": name, **core.scorer_metrics(y[te], core.proba(m, X.iloc[te]))})
        print(f"split {s} done", flush=True)
    n_te = len(te)
    n_tr = len(y) - n_te
    summary = {}
    for name in MODELS:
        summary[name] = {k: {"mean": float(np.mean([r[k] for r in rows if r["model"] == name])),
                             "sd": float(np.std([r[k] for r in rows if r["model"] == name], ddof=1))} for k in METRICS}
    pairs = {}
    for a, b in (("ebm", "lgbm"), ("ebm", "logreg"), ("lgbm", "logreg")):
        pairs[f"{a}-{b}"] = {k: core.corrected_interval(
            [ra[k] - rb[k] for ra, rb in zip([r for r in rows if r["model"] == a], [r for r in rows if r["model"] == b])],
            n_tr, n_te) for k in METRICS}
    out = {"n_rows": len(y), "churn_rate": float(y.mean()), "n_train": n_tr, "n_test": n_te,
           "base_rate_test_mean": float(np.mean([r["base_rate"] for r in rows])),
           "summary": summary, "paired": pairs, "rows": rows}
    res = pathlib.Path(__file__).resolve().parent / "results"
    res.mkdir(exist_ok=True)
    if not args:
        (res / "scorers.json").write_text(json.dumps(out, indent=1))
    print(f"\nrows {len(y)}, churn {y.mean():.4f}, train {n_tr}, test {n_te}, 20 splits")
    print(f"{'':8}" + "".join(f"{k:>16}" for k in METRICS))
    for name in MODELS:
        print(f"{name:8}" + "".join(f"{summary[name][k]['mean']:9.4f}±{summary[name][k]['sd']:.4f}" for k in METRICS))
    for pair, d in pairs.items():
        print(f"{pair:12}" + "".join(f"  {k} {v['mean']:+.4f} [{v['lo']:+.4f},{v['hi']:+.4f}]" for k, v in d.items()))
