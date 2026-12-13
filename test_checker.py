"""The two proofs required before any LLM call (PROTOCOL.md §8):
1. the template explanation scores zero failures on the whole explained set;
2. every planted error type is caught, for 20 customers each.
Plus hand-written text cases for false alarms. Run: .venv/bin/python -I test_checker.py"""
import copy
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # run with -I: own folder only, not the cwd
import check  # noqa: E402

PB = json.loads((pathlib.Path(__file__).parent / "playbook.json").read_text())


def plant(kind, out, tab, ctx, x):
    """One error of one type, or None if this customer cannot carry it."""
    o, top, d0 = copy.deepcopy(out), tab["top"], tab["top"][0]
    other = next(f for f in ctx.features if f not in {r["feature"] for r in top})
    if kind == "driver_outside_top":
        o["drivers"][0]["feature"] = other
    elif kind == "driver_effect_wrong":
        o["drivers"][0]["effect"] = "lowers" if d0["effect"] == "raises" else "raises"
    elif kind == "driver_value_wrong":
        o["drivers"][0]["value"] = d0["value"] * 1.5 + 1
    elif kind == "driver_order_wrong":
        o["drivers"][0], o["drivers"][1] = o["drivers"][1], o["drivers"][0]
    elif kind == "cf_false":
        bad = [(r["feature"], ch) for r in top for ch in check.CHANGES if ctx.cf_effect(x, r["feature"], ch) == "false"]
        if not bad:
            return None
        o["if_changed"] = [{"feature": bad[0][0], "change": bad[0][1]}]
    elif kind == "cf_repeated":
        if not o["if_changed"]:
            return None
        o["if_changed"] = [o["if_changed"][0], dict(o["if_changed"][0])]
    elif kind == "driver_first_not_rank1":
        o["drivers"] = o["drivers"][1:]
        kind = "driver_order_wrong"
    elif kind == "action_not_an_id":
        o["action"] = "give_discount"
        kind = "action_off_playbook"
    elif kind == "action_off_playbook":
        o["action"] = next(a for a in PB["actions"] if a != out["action"])
    elif kind == "band_wrong":
        o["risk_band"] = next(b for b in ("high", "medium", "low") if b != tab["band"])
    elif kind == "schema":
        del o["if_changed"]
    elif kind == "text_direction_wrong":
        s = f"{d0['feature']} ({check.fmt(d0['value'])}) {d0['effect']} risk."
        o["explanation"] = o["explanation"].replace(s, s.replace(d0["effect"], "lowers" if d0["effect"] == "raises" else "raises"))
    elif kind == "text_number_wrong":
        s = f"{d0['feature']} ({check.fmt(d0['value'])})"
        o["explanation"] = o["explanation"].replace(s, f"{d0['feature']} ({check.fmt(check.num(d0['value'] * 1.5 + 1))})")
    elif kind == "text_percent_wrong":
        s = f"{100 * tab['p']:.1f}%"
        o["explanation"] = o["explanation"].replace(s, f"{100 * tab['p'] + 5:.1f}%")
        kind = "text_number_wrong"
    elif kind == "text_band_wrong":
        o["explanation"] = o["explanation"].replace(f"({tab['band']} risk)", f"({o_band(tab)} risk)")
    elif kind == "text_feature_outside_top":
        o["explanation"] += f" {other} also matters."
    assert o != out, kind
    return kind, o


def o_band(tab):
    return next(b for b in ("high", "medium", "low") if b != tab["band"])


KINDS = ["driver_outside_top", "driver_effect_wrong", "driver_value_wrong", "driver_order_wrong", "cf_false",
         "action_off_playbook", "band_wrong", "schema", "text_direction_wrong", "text_number_wrong",
         "text_percent_wrong", "text_band_wrong", "text_feature_outside_top", "cf_repeated", "driver_first_not_rank1",
         "action_not_an_id"]


def text_cases():
    """True paraphrases must pass; false ones must fail with the right code. A made-up table, no model."""
    tab = {"p": 0.634, "band": "high", "top": [
        {"rank": 1, "feature": "Complains", "value": 1, "effect": "raises", "contribution": 1.2},
        {"rank": 2, "feature": "Status", "value": 2, "effect": "raises", "contribution": 0.8},
        {"rank": 3, "feature": "Seconds of Use", "value": 610, "effect": "lowers", "contribution": -0.4}]}
    feats = ["Call Failure", "Complains", "Status", "Seconds of Use", "Age", "Age Group", "Frequency of use"]
    cases = {
        "This customer is at high risk of churning (63.4%).": [],
        "Complains (1) is the top driver and raises the churn risk.": [],
        "Complains and Status both increase the likelihood of churn.": [],
        "Seconds of Use, at 610, is associated with lower risk.": [],
        "Seconds of Use ranks #3 among the drivers.": [],
        "Order: 1 Complains, 2 Status, 3 Seconds of Use.": [],
        "Status (3) raises risk.": ["text_number_wrong"],
        "Complains (1) raises risk; 3.": ["unverifiable_number"],
        "To reduce risk, consider lowering Seconds of Use.": ["unverifiable_conditional"],
        "If Status were 1, the customer would be safer.": ["unverifiable_number"],
        "If Status were 1, churn risk would be 71.0%.": ["unverifiable_number", "text_number_wrong"],
        "The customer's Seconds of Use (610) raises risk.": ["text_direction_wrong"],
        "Complains (2) raises risk.": ["text_number_wrong"],
        "Churn risk is 71.0%.": ["text_number_wrong"],
        "This is a low risk customer.": ["text_band_wrong"],
        "Age Group is a factor.": ["text_feature_outside_top"],
        "If Complains were resolved, it would lower risk.": ["unverifiable_conditional"],
        "These factors raise risk.": ["unverifiable_direction"],
        "The customer made 9 calls.": ["unverifiable_number"],
        "Seconds of Use (610) raises the predicted churn risk.": ["text_direction_wrong"],
        "The customer has complaints, which raise risk.": [],
        "Complains and Status: these features all raise risk.": [],
        "These features all raise risk.": ["text_direction_wrong"],
        "Complains (1) is the top driver. Status (2) also matters. These raise risk.": [],
        "Status (2) matters. These lower risk.": ["text_direction_wrong"],
        # from the critic, 13 Dec: false alarms that must pass or be unverifiable, false negatives that must fail
        "Since none of these raise risk, no action is needed.": ["unverifiable_negation"],
        "Seconds of Use (610) is not raising risk.": ["unverifiable_negation"],
        "Seconds of Use (610) does not lower risk.": ["unverifiable_negation"],
        "Complains (1) raises risk, and Seconds of Use is 610.": [],
        "Complains (1) raises risk. They use the service 610 seconds, which lowers risk.":
            ["unverifiable_direction", "unverifiable_number"],
        "Seconds of Use (610) lowers risk, unlike Complains (1).": [],
        "The top driver raises risk.": ["unverifiable_direction"],
        "Seconds of Use (610) raises risk and Complains (1) lowers risk.": ["text_direction_wrong", "text_direction_wrong"],
        "Seconds of Use is 610. It lowers risk.": [],
        "Seconds of Use is 610. It raises risk.": ["text_direction_wrong"],
        "Churn risk is less than 70%.": [],
        "Churn risk is over 90%.": ["text_number_wrong"],
        "Churn risk is about 63%.": [],
        "This customer is low-risk.": ["text_band_wrong"],
        "The customer's churn risk is low.": ["text_band_wrong"],
        "Complains (1) makes the customer more likely to churn.": [],
        "Seconds of Use (610) makes the customer more likely to churn.": ["text_direction_wrong"],
        "Seconds of Use (610) drives up the risk.": ["text_direction_wrong"],
        "Seconds of Use (610) raises the customer's churn risk.": ["text_direction_wrong"],
        "Seconds of Use (610) increases churn.": ["text_direction_wrong"],
        "The customer made 2 complaints.": ["text_number_wrong"],
        "Complains (1) raises risk, so the agent should offer a bundle.": [],
        "Seconds of Use (610) raises risk, so the agent should act.": ["text_direction_wrong"],
        "Lowering Seconds of Use would reduce risk.": ["unverifiable_conditional"],
        "Complains contributes to increasing risk.": [],
        # from the re-pilot, 13 Dec 11:2x
        "Status (2) matters. Since none of these features raise risk, no action is needed.": ["unverifiable_negation"],
        "No complaint was made. Status (2) raises risk.": [],
        "Ranked: 1. Complains, 2. Status, 3. Seconds of Use.": [],
        "Seconds of Use is 61.": ["text_number_wrong"],
        # from critic round 2, 13 Dec (its patch applied): true claims pass or are unverifiable, false ones still fail
        "Resolving the complaint should lower risk.": ["unverifiable_conditional"],
        "Addressing the complaint can reduce churn risk.": ["unverifiable_conditional"],
        "A callback about the complaint will help reduce risk.": ["unverifiable_conditional"],
        "Complains (1) and Status (2) raise risk. They use the service 610 seconds, which lowers risk.":
            ["unverifiable_direction", "unverifiable_number"],
        "Complains (1) is the strongest driver, and Seconds of Use (610) lowers risk.": [],
        "Complains (1) is the top driver but Seconds of Use (610) lowers risk.": [],
        "Complains is 1. Seconds of Use (610) lowers risk.": [],
        "Status is 2. Seconds of Use (610) lowers risk.": [],
        "This lowers risk, unlike Complains (1).": ["unverifiable_direction"],
        "Seconds of Use (610) is not a factor that raises risk.": ["unverifiable_negation"],
        "Complains (1) is a high-risk signal, and overall risk is high.": [],
        "Churn risk is around 60%.": [],
        "Churn risk is at least 60%.": [],
        "Churn risk is at most 60%.": ["text_number_wrong"],
        "Complains (1) raises risk. Addressing Complains should lower risk.": ["unverifiable_conditional"],
        "All 3 features matter, and Complains (1) raises risk.": [],
        "Seconds of Use is the 2,288 figure.": ["text_number_wrong"],
        "Status (2) raises risk while Seconds of Use (610) raises risk.": ["text_direction_wrong"],
        "Status (2)\x01z\x02 5 raises risk.": ["text_number_wrong"],   # marker characters: no crash
        "Seconds of Use (610) lowers risk, while Complains (1) and Status (2) both raise risk.": [],
        "Seconds of Use (610) raises risk, while Complains (1) raises risk.": ["text_direction_wrong"],
        "They used 610 seconds, and Status is 2.": ["unverifiable_number"],
        "They used 999 seconds, and Status is 2.": ["text_number_wrong"],
    }
    for text, want in cases.items():
        got = check.check_text(text, tab, feats, PB.get("aliases"))
        assert got == want, (text, got, want)
    return len(cases)


def prove(scorer):
    ctx, rows = check.customers(scorer)
    rows = [(x, tab) for _, x, tab in rows]
    outs = [check.template(tab, ctx, x, PB) for x, tab in rows]
    bad = [(i, check.check(o, t, ctx, x, PB)) for i, ((x, t), o) in enumerate(zip(rows, outs)) if check.check(o, t, ctx, x, PB)]
    assert not bad, bad[:3]
    assert all(json.loads(json.dumps(o)) == o for o in outs)
    caught = {}
    for kind in KINDS:
        n = 0
        for (x, tab), out in zip(rows, outs):
            r = plant(kind, out, tab, ctx, x)
            if r is None:
                continue
            want, o = r
            got = check.check(o, tab, ctx, x, PB)
            assert want in got, (kind, got, o, tab)
            n += 1
            if n == 20:
                break
        assert n == 20, (kind, n)
        caught[kind] = n
    bands = {b: sum(t["band"] == b for _, t in rows) for b in ("high", "medium", "low")}
    print(f"{scorer}: template {len(rows)} customers, 0 failures; bands {bands}")
    print("planted errors caught: " + ", ".join(f"{k} {v}/20" for k, v in caught.items()))
    print("example template:", json.dumps(outs[0]))


if __name__ == "__main__":
    print(f"text cases {text_cases()} ok")
    for scorer in ("lgbm", "ebm"):
        prove(scorer)
