"""Two checks, no model call. Run: .venv/bin/python -I verify.py
1. Refit the churn model and check that every stored table in results/calls equals the recomputed one (flipped for
   the flip condition).
2. Check the README figures listed below against results/report.json, results/posthoc.json, results/scorers.json,
   audit/compare.json and audit/rankwords_compare.json."""
import glob
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402

import check  # noqa: E402

# 1. stored tables
ctx, cust = check.customers("lgbm", pick=check.explained)
tabs = {i: json.loads(json.dumps(t)) for i, _, t in cust}
n = bad = 0
for f in sorted(glob.glob(str(HERE / "results" / "calls" / "*.jsonl"))):
    for line in open(f):
        r = json.loads(line)
        want = tabs[r["customer"]] if r["condition"] != "flip" else json.loads(json.dumps(check.flipped(tabs[r["customer"]])))
        n += 1
        bad += r["table_shown"] != want
assert n == 1600 and bad == 0, f"{bad} of {n} stored tables differ from the refit (they match on macOS on Apple silicon; see README, Platform)"
print(f"tables: all {n} stored tables equal the refit")

# 2. README figures
R = json.loads((HERE / "results" / "report.json").read_text())["models"]
P = json.loads((HERE / "results" / "posthoc.json").read_text())
C = json.loads((HERE / "audit" / "compare.json").read_text())
S = json.loads((HERE / "results" / "scorers.json").read_text())
q, l = R["qwen3:4b-instruct"]["true"], R["lfm3:1.7b-qad-q4_0"]["true"]
pq, pl = P["qwen3_4b-instruct"], P["lfm3_1.7b-qad-q4_0"]
pts = lambda d: "{:.1f} points [{:.1f}, {:+.1f}]".format(d["difference_points"], *d["ci95_points"]).replace("-", "−")
tq, tl = R["qwen3:4b-instruct"]["product"]["paths"], R["lfm3:1.7b-qad-q4_0"]["product"]["paths"]
ident = pq["paired_vs_blind_rule"]["model_claims_identical_to_rule"].split("/")
expect = {
    f"misstated it in {q['primary_copy_text_schema']['k']} of {q['primary_copy_text_schema']['n']} answers": True,
    f"lfm3 misstated it in {l['primary_copy_text_schema']['k']} of {l['primary_copy_text_schema']['n']}": True,
    f"but {pl['primary_make_up']['cf_outside_top']} of those are one spelling slip": True,
    f"lfm3's figure is {pl['complaints_mapped']['primary']['k']} of 100 (post hoc)": True,
    f"right action for {q['decision_preserved']['k']} of 100 customers, lfm3 for {l['decision_preserved']['k']}": True,
    pts(pq["paired_vs_blind_rule"]): True,
    f"{ident[0]} of qwen3's {ident[1]} claims were the rule's own": True,
    pts(pl["paired_vs_blind_rule"]): True,
    pts(pl["paired_vs_blind_rule_complaints_mapped"]).replace(" points ", " ") + " with the spelling mapped": True,
    f"For {pq['band_low']['unanswerable']['customers']} of the {pq['band_low']['customers']} low-risk customers": True,
    f"the plain template is shown instead for {tq['template shown']} of 100 customers with qwen3 and {tl['template shown']} of 100 with lfm3": True,
    f"the two disagreed on {C['n'] - C['agree']} of the {C['n']}": True,
    f"churn rate is {round(100 * S['churn_rate'])}%": True,
    "All 1,600 raw outputs": n == 1600,
}
RW = json.loads((HERE / "audit" / "rankwords_compare.json").read_text())
qc, lc = R["qwen3:4b-instruct"]["true"]["cf"], R["lfm3:1.7b-qad-q4_0"]["true"]["cf"]
base = q["cf_baselines"]
act = C["action_errors_also_flagged_in_text_post_hoc"]["lfm3_1.7b-qad-q4_0"].split("/")
expect.update({
    f"gives lfm3 at least {pl['rank_words']['primary_plus_rank_words']['k']} of 100, or "
    f"{pl['rank_words']['complaints_mapped_primary_plus_rank_words']['k']} with the spelling mapped. qwen3 stays at "
    f"{pq['rank_words']['complaints_mapped_primary_plus_rank_words']['k']}": True,
    f"In all {act[1]} audited lfm3 answers with a wrong action": act[0] == act[1],
    f"{qc['all']['k']} of qwen3's {qc['all']['n']} claims held, and {lc['all']['k']} of lfm3's {lc['all']['n']}": True,
    f"{qc['raising_features']['k']} of {qc['raising_features']['n']} held for qwen3 and "
    f"{lc['raising_features']['k']} of {lc['raising_features']['n']} for lfm3": True,
    f"held {base['blind_lower_rule']['raising_features']['k']} of {base['blind_lower_rule']['raising_features']['n']} times": True,
    f"It held {base['median_rule']['all']['k']} of {base['median_rule']['all']['n']} times": True,
    f"shown for {pq['band_low']['product_paths']['template shown']} of {pq['band_low']['customers']} with either model":
        pq["band_low"]["product_paths"] == pl["band_low"]["product_paths"],
    f"For {pq['band_low']['first_try_failure_families']['counterfactual']} of those 53 customers with qwen3, and "
    f"{pl['band_low']['first_try_failure_families']['counterfactual']} with lfm3": True,
    f"{100 - tl['template shown']} lfm3 answers it would let through": True,
    
    f"Of {RW['false_alarms']['n']} claims the rule flagged, the reader judged {RW['false_alarms']['k']} correct. "
    f"Of {RW['misses']['n']} it passed, the reader judged none wrong": RW["misses"]["k"] == 0,
    "both models always gave two what-if changes": all(P[m]["if_changed_length_by_condition"]["true"] == {"2": 100} for m in (
        "qwen3_4b-instruct", "lfm3_1.7b-qad-q4_0")),
    "the first try had failed on a what-if claim": True,
    "all six first-try flags were confirmed wrong": len(pl["rank_words"]["first_try_flagged"]) == 6
        and "The six first-try flags** (lfm3 customers 59, 274, 289, 452, 531 and 564) are each confirmed wrong" in " ".join(
            (HERE / "audit" / "AUDIT.md").read_text().split()),
    "and 2 of the 18": "Two shown lfm3 outputs invent units" in " ".join((HERE / "PROTOCOL.md").read_text().split()),
    "the most the prompt allowed": "up to 2 changes" in (HERE / "explain.py").read_text(),
})
text = " ".join((HERE / "README.md").read_text().split())
missing = [k for k, ok in expect.items() if not ok or k not in text]
assert not missing, "README figures not matching the JSON: " + "; ".join(missing)
print(f"README: all {len(expect)} quoted figures match the JSON files")
