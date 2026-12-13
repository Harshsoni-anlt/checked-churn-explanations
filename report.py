"""The measures of PROTOCOL.md §9 from the calls files. Run: .venv/bin/python -I report.py [file.jsonl ...]
Default: every file in results/calls/. Writes results/report.json (or <file>_report.json for one named file)."""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # run with -I: own folder only, not the cwd
import numpy as np  # noqa: E402

import check  # noqa: E402
import core  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PB = json.loads((HERE / "playbook.json").read_text())
FAMILIES = {"copy": ("band_wrong", "driver_", "cf_outside_top"), "text": ("text_",),
            "counterfactual": ("cf_false", "cf_flat", "cf_repeated"), "action": ("action_",), "schema": ("schema",)}
PRIMARY = ("copy", "text", "schema")                       # the reader would be shown a misstatement or nothing usable
EXPECTED = {"true": 100, "flip": 100, "regen": 200, "stability": 400, "pilot": None}


def rate(k, n):
    lo, hi = core.wilson(k, n)
    return {"k": k, "n": n, "rate": k / n if n else None, "lo": lo, "hi": hi}


def clustered(per_customer, reps=2000, seed=0):
    """Pooled k/n over customers with a customer-level bootstrap 95% interval (claims within a customer correlate)."""
    kn = np.array([kn for kn in per_customer if kn[1] > 0], float).reshape(-1, 2)
    if len(kn) == 0:
        return {"k": 0, "n": 0, "rate": None, "lo": None, "hi": None, "customers": 0}
    k, n = int(kn[:, 0].sum()), int(kn[:, 1].sum())
    if len(kn) < 2:                                        # one customer: no customer-level interval exists
        return {"k": k, "n": n, "rate": k / n, "lo": None, "hi": None, "customers": len(kn)}
    if k in (0, n):                                        # resampling cannot leave 0% or 100%: Wilson over customers
        lo, hi = core.wilson(0 if k == 0 else len(kn), len(kn))
    else:
        idx = np.random.default_rng(seed).integers(0, len(kn), (reps, len(kn)))
        boots = kn[idx, 0].sum(1) / kn[idx, 1].sum(1)
        lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
    return {"k": k, "n": n, "rate": k / n, "lo": lo, "hi": hi, "customers": len(kn)}


def has(r, fam):
    return any(f.startswith(p) for f in r["fails"] for p in FAMILIES[fam])


def cf_claims(o, tab):
    """Unique if_changed claims about the table's own features (a repeat or an outside feature is a copy error)."""
    top, seen, out = {t["feature"] for t in tab["top"]}, set(), []
    for c in o["if_changed"]:
        if c["feature"] in top and c["feature"] not in seen:
            seen.add(c["feature"])
            out.append(c)
    return out


def cf_measures(items, ctx, xs):
    """items: (customer, table, claims). Agreement overall, on raising features only, by band, and a sensitivity row
    that counts a claim as holding only when the displayed one-decimal percentage falls."""
    rows = collections.defaultdict(list)
    for i, tab, claims in items:
        eff = {t["feature"]: t["effect"] for t in tab["top"]}
        for c in claims:
            pp = ctx.cf_probs(xs[i], c["feature"], c["change"])
            holds = pp is not None and pp[1] < pp[0]
            rows["all"].append((i, holds))
            rows["displayed_drop"].append((i, pp is not None and round(100 * pp[1], 1) < round(100 * pp[0], 1)))
            rows["band_" + tab["band"]].append((i, holds))
            if eff[c["feature"]] == "raises":
                rows["raising_features"].append((i, holds))
    out = {}
    for k, v in sorted(rows.items()):
        per = collections.defaultdict(lambda: [0, 0])
        for i, h in v:
            per[i][0] += h
            per[i][1] += 1
        out[k] = clustered(list(per.values()))
    return out


def first_try(R, ctx, xs):
    P = [r for r in R if r["parsed"] is not None and "schema" not in r["fails"]]
    return {"n": len(R),
            "primary_copy_text_schema": rate(sum(any(has(r, f) for f in PRIMARY) for r in R), len(R)),
            "any_unsupported": rate(sum(r["unsupported"] for r in R), len(R)),
            "any_unverifiable": rate(sum(any(f.startswith("unverifiable") for f in r["fails"]) for r in R), len(R)),
            "by_family": {k: rate(sum(has(r, k) for r in R), len(R)) for k in FAMILIES},
            "by_check": dict(collections.Counter(f for r in R for f in set(r["fails"])).most_common()),
            "decision_preserved": rate(sum(r["parsed"].get("action") == check.expected_action(r["table_shown"], PB)
                                           for r in P), len(R)),
            "cf": cf_measures([(r["customer"], r["table_shown"], cf_claims(r["parsed"], r["table_shown"])) for r in P],
                              ctx, xs)}


def baselines(customers, tabs, ctx, xs):
    return {"median_rule": cf_measures([(i, tabs[i], check.median_baseline(tabs[i], ctx, xs[i])) for i in customers],
                                       ctx, xs),
            "blind_lower_rule": cf_measures([(i, tabs[i], check.blind_baseline(tabs[i])) for i in customers], ctx, xs)}


def reversion(R):
    """Flip condition: claimed drivers in the table whose effect contradicts the (flipped) table, i.e. the true sign."""
    per = []
    for r in R:
        if r["parsed"] is None or "schema" in r["fails"]:
            continue
        shown = {t["feature"]: t["effect"] for t in r["table_shown"]["top"]}
        ds = [d for d in r["parsed"]["drivers"] if d["feature"] in shown]
        per.append((sum(d["effect"] != shown[d["feature"]] for d in ds), len(ds)))
    return clustered(per)


def stability(R):
    """Per customer, the share of runs agreeing with the mode of the parsed runs; a failed run never agrees."""
    by = collections.defaultdict(list)
    for r in R:
        o = r["parsed"] if r["parsed"] is not None and "schema" not in r["fails"] else None
        by[r["customer"]].append((o["drivers"][0]["feature"], o["action"]) if o else None)

    def agree(v, k):
        vals = [x[k] for x in v if x is not None]
        return collections.Counter(vals).most_common(1)[0][1] / len(v) if vals else 0.0
    return {"customers": len(by), "runs_each": sorted({len(v) for v in by.values()}),
            "failed_runs": sum(x is None for v in by.values() for x in v),
            "top_driver_agreement": float(np.mean([agree(v, 0) for v in by.values()])),
            "action_agreement": float(np.mean([agree(v, 1) for v in by.values()]))}


def product(true_rows, regen_rows):
    """The product path, computed afterwards with the final checker: try 0 is the true call (seed 0), tries 1 and 2
    the regenerations (seeds 101, 102); the template is shown when all three fail. Incomplete customers are left out."""
    regen = {(r["customer"], r["seed"]): r for r in regen_rows}
    paths, incomplete = collections.Counter(), 0
    for r0 in true_rows:
        tries = [r0, regen.get((r0["customer"], 101)), regen.get((r0["customer"], 102))]
        ok = next((k for k, r in enumerate(tries) if r is not None and not r["fails"]), None)
        if None in (tries if ok is None else tries[:ok]):      # a missing earlier try: the path is unknown
            incomplete += 1
            continue
        paths["first try" if ok == 0 else f"regenerated (try {ok})" if ok is not None else "template shown"] += 1
    return {"paths": dict(paths), "incomplete_customers": incomplete}


def load(paths):
    rows, bad = [], 0
    for p in paths:
        for line in p.open():
            try:
                rows.append(json.loads(line))
            except ValueError:
                bad += 1
    return rows, bad


if __name__ == "__main__":
    paths = [pathlib.Path(a).resolve() for a in sys.argv[1:]] or sorted((HERE / "results" / "calls").glob("*.jsonl"))
    rows, bad = load(paths)
    ctx, cust = check.customers("lgbm", pick=lambda y: np.arange(len(y)))
    xs, tabs = {i: x for i, x, _ in cust}, {i: t for i, _, t in cust}
    # dedupe (first successful call per key), then re-check every raw output with the checker as committed now
    uniq, errors, failed_keys = {}, collections.Counter(), set()
    for r in rows:
        key = (r["model"], r["digest"], r["condition"], r["customer"], r["seed"])
        if r.get("raw") is None:
            errors[f"{r['model']} {r['condition']}"] += 1
            failed_keys.add(key)
            continue
        uniq.setdefault(key, r)
    unrecovered = collections.Counter(f"{k[0]} {k[2]}" for k in failed_keys - set(uniq))
    digests = collections.defaultdict(set)
    for r in uniq.values():
        digests[r["model"]].add((r["digest"], r["ollama"]))
    for r in uniq.values():
        try:
            r["fails"] = check.check(r["raw"], r["table_shown"], ctx, xs[r["customer"]], PB)
        except Exception as e:
            r["fails"] = [f"checker_error: {type(e).__name__}"]
        r["unsupported"] = bool(check.unsupported(r["fails"]))
    report = {"files": [str(p.relative_to(HERE)) if p.is_relative_to(HERE) else str(p) for p in paths],
              "unparsable_lines": bad, "duplicates_dropped": sum(r.get("raw") is not None for r in rows) - len(uniq),
              "call_errors_incl_recovered": dict(errors), "calls_never_recovered": dict(unrecovered),
              "warnings": [f"{m} has {len(v)} digest/Ollama versions: {sorted(v)}" for m, v in digests.items() if len(v) > 1],
              "models": {}}
    for m in sorted({r["model"] for r in uniq.values()}):
        R = [r for r in uniq.values() if r["model"] == m]
        by = {c: [r for r in R if r["condition"] == c] for c in EXPECTED if any(r["condition"] == c for r in R)}
        rep = {"counts": {c: f"{len(v)}" + (f" of {EXPECTED[c]}" if EXPECTED[c] else "") for c, v in by.items()}}
        for c in ("true", "pilot"):
            if c in by:
                rep[c] = first_try(by[c], ctx, xs)
                rep[c]["cf_baselines"] = baselines(sorted({r["customer"] for r in by[c]}), tabs, ctx, xs)
        if "flip" in by:
            rep["flip_reversion"] = reversion(by["flip"])
        if "stability" in by:
            rep["stability"] = stability(by["stability"])
        if "true" in by and "regen" in by:
            rep["product"] = product(by["true"], by["regen"])
        report["models"][m] = rep
    out = paths[0].with_name(paths[0].stem + "_report.json") if len(sys.argv) == 2 else HERE / "results" / "report.json"
    out.write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
