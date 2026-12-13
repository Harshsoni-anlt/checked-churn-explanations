"""Post-hoc rows (PROTOCOL.md §12, 13 Dec, after the audit and the results critic), from the committed checker. They
sit beside the registered §9 measures, never in place of them. Run: .venv/bin/python -I posthoc.py
(a) copy, text, schema or action failure, and the primary's make-up by check;
(b) "Complaints" mapped to the column "Complains" in drivers and if_changed (critic M3): primary and what-if rows;
(c) by band: product path, first-try failure families, and the low band split into answerable customers (some single
    move of a top-3 feature lowers the scorer's probability: the template's if_changed is non-empty) and unanswerable;
(d) a paired customer bootstrap of the raising-feature what-if rate against the blind rule, on customers where both
    make such a claim; how many of the model's claims are the rule's own;
(e) if_changed length in every condition; first-try explanations that do not end in sentence punctuation;
(f) the rank-word rule (rankwords.py, critic Q2): flags per condition, and the primary with its flags added."""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import check  # noqa: E402
import rankwords  # noqa: E402
import report  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PB = report.PB
ctx, cust = check.customers("lgbm", pick=lambda y: np.arange(len(y)))
xs, tabs = {i: x for i, x, _ in cust}, {i: t for i, _, t in cust}
MAP = {"Complaints": "Complains"}


def recheck(r, raw=None):
    r = dict(r, raw=raw or r["raw"])
    r["fails"] = check.check(r["raw"], r["table_shown"], ctx, xs[r["customer"]], PB)
    r["unsupported"] = bool(check.unsupported(r["fails"]))
    try:
        r["parsed"] = json.loads(r["raw"])
    except ValueError:
        r["parsed"] = None
    return r


def mapped(r):
    o = json.loads(r["raw"])
    for k in ("drivers", "if_changed"):
        for c in o.get(k) or []:
            c["feature"] = MAP.get(c.get("feature"), c.get("feature"))
    return recheck(r, json.dumps(o))


def raising(o, tab):
    eff = {t["feature"]: t["effect"] for t in tab["top"]}
    return [c for c in report.cf_claims(o, tab) if eff[c["feature"]] == "raises"]


def paired(T, reps=2000, seed=0):
    """Customers where the model and the blind rule both make a raising-feature claim: pooled rates and the
    difference with a customer bootstrap; per-customer better/worse/tied."""
    per, same, n_model = [], 0, 0
    for r in T:
        if r["parsed"] is None or "schema" in r["fails"]:
            continue
        i, tab = r["customer"], r["table_shown"]
        mc, bc = raising(r["parsed"], tab), check.blind_baseline(tab)
        if not mc or not bc:
            continue
        mk = sum(ctx.cf_holds(xs[i], c["feature"], c["change"]) for c in mc)
        bk = sum(ctx.cf_holds(xs[i], c["feature"], c["change"]) for c in bc)
        per.append((mk, len(mc), bk, len(bc)))
        n_model += len(mc)
        same += sum((c["feature"], c["change"]) in {(b["feature"], b["change"]) for b in bc} for c in mc)
    a = np.array(per, float)
    diff = lambda s: s[:, 0].sum() / s[:, 1].sum() - s[:, 2].sum() / s[:, 3].sum()
    idx = np.random.default_rng(seed).integers(0, len(a), (reps, len(a)))
    boots = [diff(a[j]) for j in idx]
    pr = a[:, 0] / a[:, 1] - a[:, 2] / a[:, 3]
    return {"customers": len(a), "model": f"{int(a[:, 0].sum())}/{int(a[:, 1].sum())}",
            "blind_rule": f"{int(a[:, 2].sum())}/{int(a[:, 3].sum())}", "difference_points": round(100 * diff(a), 1),
            "ci95_points": [round(100 * float(np.percentile(boots, q)), 1) for q in (2.5, 97.5)],
            "customers_better_worse_tied": [int((pr > 0).sum()), int((pr < 0).sum()), int((pr == 0).sum())],
            "model_claims_identical_to_rule": f"{same}/{n_model}"}


out = {"post_hoc": True, "protocol": "PROTOCOL.md §12, 13 Dec (after the audit; extended after the results critic)"}
for m in ("qwen3_4b-instruct", "lfm3_1.7b-qad-q4_0"):
    rows = {c: [recheck(json.loads(l)) for l in (HERE / "results" / "calls" / f"{m}__{c}.jsonl").open()]
            for c in ("true", "flip", "regen", "stability")}
    T = rows["true"]
    o = {"copy_text_schema_or_action": report.rate(
            sum(any(report.has(r, f) for f in ("copy", "text", "schema", "action")) for r in T), len(T)),
         "primary_make_up": dict(collections.Counter(
            f for r in T for f in set(r["fails"]) if any(report.has({"fails": [f]}, k) for k in report.PRIMARY)))}
    TM = [mapped(r) for r in T]
    ft = report.first_try(TM, ctx, xs)
    o["complaints_mapped"] = {"primary": ft["primary_copy_text_schema"], "cf_all": ft["cf"]["all"],
                              "cf_raising_features": ft["cf"]["raising_features"],
                              "cf_band_high": ft["cf"].get("band_high"), "cf_band_low": ft["cf"].get("band_low"),
                              "cf_displayed_drop": ft["cf"]["displayed_drop"],
                              "rows_with_a_mapped_name": sum(any(c.get("feature") in MAP for k in ("drivers", "if_changed")
                                                                 for c in (r["parsed"] or {}).get(k) or []) for r in T)}
    for band in ("high", "medium", "low"):
        tb = [r for r in T if r["table_shown"]["band"] == band]
        ids = {r["customer"] for r in tb}
        b = {"customers": len(tb),
             "product_paths": report.product(tb, [r for r in rows["regen"] if r["customer"] in ids])["paths"],
             "first_try_failure_families": dict(collections.Counter(
                 fam for r in tb for fam in (["unverifiable"] if any(f.startswith("unverifiable") for f in r["fails"])
                                             else []) + [k for k in report.FAMILIES if report.has(r, k)]))}
        ans = {r["customer"] for r in tb if check.template(r["table_shown"], ctx, xs[r["customer"]], PB)["if_changed"]}
        b["answerable_customers"] = len(ans)
        if band == "low":
            for name, keep in (("answerable", ans), ("unanswerable", ids - ans)):
                for tag, src in (("", T), ("_complaints_mapped", TM)):
                    P = [r for r in src if r["customer"] in keep and r["parsed"] is not None and "schema" not in r["fails"]]
                    cm = report.cf_measures([(r["customer"], r["table_shown"],
                                              report.cf_claims(r["parsed"], r["table_shown"])) for r in P], ctx, xs)
                    b[name + tag] = {"customers": len(keep), "cf_all": cm.get("all"),
                                     "cf_displayed_drop": cm.get("displayed_drop")}
        o[f"band_{band}"] = b
    o["paired_vs_blind_rule"] = paired(T)
    o["paired_vs_blind_rule_complaints_mapped"] = paired(TM)
    dist = [len({r["raw"] for r in rows["stability"] if r["customer"] == c}) for c in {r["customer"] for r in rows["stability"]}]
    o["stability_distinct_outputs_per_customer"] = {"each": sorted(dist), "median": float(np.median(dist))}
    o["if_changed_length_by_condition"] = {c: dict(collections.Counter(
        len(r["parsed"]["if_changed"]) for r in R if r["parsed"] is not None)) for c, R in rows.items()}
    cut = [r for r in T if r["parsed"] and not r["parsed"]["explanation"].rstrip().endswith((".", "!", "?"))]
    o["unterminated_explanations_first_try"] = {"n": len(cut), "customers": [r["customer"] for r in cut],
                                                "with_text_flag": sum(report.has(r, "text") for r in cut)}
    rw = lambda r: rankwords.flags((r["parsed"] or {}).get("explanation", ""), r["table_shown"], PB["aliases"])
    prim = lambda r: any(report.has(r, f) for f in report.PRIMARY)
    o["rank_words"] = {
        "first_try_flagged": sorted(r["customer"] for r in T if rw(r)),
        "flagged_by_condition": {c: sum(bool(rw(r)) for r in R) for c, R in rows.items()},
        "flagged_by_condition_note": "rows, not sentences; flip, regen and stability include the 'second top driver' "
                                     "false alarms (AUDIT.md): do not quote them",
        "primary_plus_rank_words": report.rate(sum(prim(r) or bool(rw(r)) for r in T), len(T)),
        "text_plus_rank_words": report.rate(sum(report.has(r, "text") or bool(rw(r)) for r in T), len(T)),
        "complaints_mapped_primary_plus_rank_words": report.rate(sum(prim(a) or bool(rw(a)) for a in TM), len(TM))}
    out[m] = o
(HERE / "results" / "posthoc.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
