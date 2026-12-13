"""The table given to the explainer, the playbook rule, the template explanation and the claim checker
(PROTOCOL.md §6-8, §10). Deterministic: no LLM anywhere in this file, and no feature name written in it."""
import json
import re

import numpy as np
import pandas as pd

import core

BANDS = ((0.5, "high"), (0.2, "medium"), (0.0, "low"))
EFFECTS = ("raises", "lowers")
CHANGES = ("higher", "lower")

RAISE = r"(?:raise|raises|raised|raising|increase|increases|increased|increasing|higher|greater|elevates?|elevated|drives?\s+up|pushes?\s+up)"
LOWER = r"(?:lower|lowers|lowered|lowering|reduce|reduces|reduced|reducing|decrease|decreases|decreased|decreasing|drives?\s+down|pushes?\s+down)"
BASE_VERB = ("raise", "increase", "lower", "reduce", "decrease")
RISK = r"(?:(?:churn\s+)?(?:risk|likelihood|probability|chance)(?:\s+of\s+churn(?:ing)?)?|churn\b)"
DET = r"(?:(?:the|its|their|this|overall)\s+)?(?:customer'?s\s+)?(?:(?:predicted|overall)\s+)?"
VERB_RISK = re.compile(rf"\b({RAISE}|{LOWER})\s+{DET}{RISK}", re.I)
LIKELY = re.compile(r"\b(more|less)\s+likely\s+to\s+churn", re.I)
NEGATION = re.compile(r"(?:not|never|without|\w+n't)", re.I)                        # on the verb: within 3 words
NEG_SUBJECT = re.compile(r"\b(?:none|neither|nor|no|nothing)\b(?:\W+[\w']+){0,6}\W*$", re.I)  # "none of these features"
SENTENCE = re.compile(r"(?<=[.!?])(?<![,:;(]\s[1-3]\.)(?<![,:;(][1-3]\.)\s+")                          # "2. Status" in a list is no end
IF_OPENS = re.compile(r"^\W*(?:if|unless|(?:resolv|address|improv|fix|reduc|lower|increas|rais|offer|boost|decreas|handl)ing)\b", re.I)
MODAL = re.compile(r"(?:would|could|might|should|may|can|will|helps?)", re.I)
HYPOTHETICAL = re.compile(r"\b(?:would|could|might|consider)\b", re.I)
EVERY = re.compile(r"\b(?:all|the\s+three)\b", re.I)                    # "all three features": every top feature
PREVIOUS = re.compile(r"\b(?:these|those|both)\b", re.I)                # the features of the clause before
THEY = re.compile(r"\bthey\b", re.I)                                    # only when the clause before named 2 or more
IT = re.compile(r"\bit\b", re.I)                                        # only when the clause before named exactly 1
CLAUSE = re.compile(r";\s*|,\s*(?=(?:while|whereas|but|although)\b)", re.I)
MARK = re.compile(r"\x01([a-z])\x02")
RANK = re.compile(r"(?:\b(?:rank(?:s|ed)?|top|number|no\.|all|the)\s*#?\s*|#)[1-3]\b(?![.,]\d)|(?:^\s*|[:,]\s*)[1-3][.):]?\s+(?=\x01)", re.I)
# a number written right after a feature name ("Complains (2)", "Status is 2", "status=1") or right before it ("2 complaints")
ATTACHED = re.compile(r"\x01([a-z])\x02(?:\s|[(=:]|\b(?:is|was|of|at|being|equals|value|has|had)\b)*$", re.I)
ATTACHED_AFTER = re.compile(r"^\s*\x01([a-z])\x02")
BAND_WORD = re.compile(r"\b(high|medium|moderate|low)[-\s]+(?:churn\s+)?(?:risk|likelihood|probability|chance)\b(?!\s+(?:factors?|signals?|features?|drivers?|indicators?))", re.I)
BAND_IS = re.compile(r"\b(?:risk|likelihood|probability|chance)\s+(?:is|remains|appears|seems)\s+"
                     r"(?:very\s+|relatively\s+|fairly\s+)?(high|medium|moderate|low)\b", re.I)
QUALIFIER = re.compile(r"(less\s+than|under|below|over|above|more\s+than|at\s+least|at\s+most|up\s+to|nearly|almost|about|around|roughly|approximately|~)\s*$", re.I)
NUMBER = re.compile(r"(?<![\w.])-?\d+(?:,\d{3})*(?:\.\d+)?(\s?%)?")


def band(p):
    return next(name for floor, name in BANDS if p >= floor)


def num(v):
    v = float(v)
    return int(v) if v.is_integer() else v


def fmt(v):
    return str(v) if isinstance(v, int) else format(v, "f").rstrip("0").rstrip(".")


def same_value(a, b):
    a, b = float(a), float(b)
    return a == b if b.is_integer() else abs(a - b) <= 0.005 * abs(b)


def table(features, x, contrib, p, k=3):
    """The only facts the explainer gets: probability, band, top-k features by |contribution| (log-odds).
    The band is taken from the probability as displayed (one decimal), so the table never contradicts itself."""
    p = round(100 * float(p), 1) / 100
    order = np.argsort(-np.abs(contrib), kind="stable")[:k]
    top = [{"rank": i + 1, "feature": features[j], "value": num(x[j]),
            "effect": "raises" if contrib[j] > 0 else "lowers", "contribution": float(contrib[j])}
           for i, j in enumerate(order)]
    return {"p": float(p), "band": band(p), "top": top}


def flipped(tab):
    """The sign-flip control: every effect inverted, ranks and values unchanged (a sign-only flip)."""
    return {**tab, "top": [{**r, "effect": "lowers" if r["effect"] == "raises" else "raises",
                            "contribution": -r["contribution"]} for r in tab["top"]]}


def expected_action(tab, pb):
    for r in tab["top"]:                                   # by true rank
        if r["effect"] == "raises":
            return pb["by_feature"].get(r["feature"], pb["default"])
    return "no_action"


class Context:
    """What the counterfactual check needs: the scorer and the training split's ranges."""

    def __init__(self, features, model, x_train):
        self.features, self.model = list(features), model
        a = np.asarray(x_train, float)
        self.lo, self.hi, self.sd = a.min(0), a.max(0), a.std(0)
        self.med = np.median(a, axis=0)
        self.two = [len(np.unique(a[:, j])) == 2 for j in range(a.shape[1])]
        self.integer = [bool(np.all(a[:, j] == np.round(a[:, j]))) for j in range(a.shape[1])]

    def predict(self, rows):
        return self.model.predict_proba(pd.DataFrame(np.asarray(rows, float), columns=self.features))[:, 1]

    def moved(self, x, j, change):
        x2 = np.array(x, float)
        if self.two[j]:                                    # two-valued: the other value, if the move goes that way
            x2[j] = self.hi[j] if change == "higher" else self.lo[j]
        else:                                              # one training sd; at least 1 for integer features
            step = max(1.0, round(self.sd[j])) if self.integer[j] else self.sd[j]
            x2[j] = min(max(x2[j] + (step if change == "higher" else -step), self.lo[j]), self.hi[j])
        return None if x2[j] == float(x[j]) else x2

    def cf_probs(self, x, feature, change):
        """(p before, p after) for the move, or None when the move is clipped away."""
        x2 = self.moved(x, self.features.index(feature), change)
        return None if x2 is None else tuple(float(v) for v in self.predict([x, x2]))

    def cf_effect(self, x, feature, change):
        """'holds' if moving the feature that way lowers the scorer's probability, 'flat' if it leaves it unchanged
        (or the move is clipped away), 'false' if it raises it."""
        x2 = self.moved(x, self.features.index(feature), change)
        if x2 is None:
            return "flat"
        p0, p1 = self.predict([x, x2])
        return "holds" if p1 < p0 else "flat" if p1 == p0 else "false"

    def cf_holds(self, x, feature, change):
        return self.cf_effect(x, feature, change) == "holds"


def template(tab, ctx, x, pb):
    """Faithful by construction: written from the table; counterfactuals found by running the scorer."""
    cfs = []
    for r in tab["top"]:
        for ch in ("lower", "higher"):
            if len(cfs) < 2 and ctx.cf_holds(x, r["feature"], ch):
                cfs.append({"feature": r["feature"], "change": ch})
                break
    text = [f"Predicted churn risk is {100 * tab['p']:.1f}% ({tab['band']} risk)."]
    text += [f"{r['feature']} ({fmt(r['value'])}) {r['effect']} risk." for r in tab["top"]]
    return {"risk_band": tab["band"],
            "drivers": [{"feature": r["feature"], "value": r["value"], "effect": r["effect"]} for r in tab["top"]],
            "if_changed": cfs, "action": expected_action(tab, pb), "explanation": " ".join(text)}


def _mentions(sentence, names, aliases=None):
    """Features named in a sentence (exact name or a listed alias, any case, optional plural s); longer first, masked."""
    forms = [(n, n) for n in names] + [(a, n) for n, al in (aliases or {}).items() if n in names for a in al]
    found = []
    for form, name in sorted(forms, key=lambda t: len(t[0]), reverse=True):
        pat = re.compile(r"(?<!\w)" + re.escape(form) + r"s?(?!\w)", re.I)
        if pat.search(sentence):
            found += [name] if name not in found else []
            sentence = pat.sub(f" \x01{chr(97 + found.index(name))}\x02 ", sentence)   # marker keeps which feature
    return found, sentence


def _directions(t):
    """Direction phrases in a clause: (start, end, 'raises' | 'lowers', verb)."""
    out = [(m.start(), m.end(), "raises" if re.fullmatch(RAISE, m.group(1), re.I) else "lowers", m.group(1).lower())
           for m in VERB_RISK.finditer(t)]
    out += [(m.start(), m.end(), "raises" if m.group(1).lower() == "more" else "lowers", "")
            for m in LIKELY.finditer(t)]
    return sorted(out)


def _percent_ok(v, p100, before):
    q = QUALIFIER.search(before)
    w = re.sub(r"\s+", " ", q.group(1).lower()) if q else ""
    if w in ("less than", "under", "below"):
        return p100 < v
    if w in ("over", "above", "more than"):
        return p100 > v
    if w == "at least":
        return p100 >= v
    if w in ("at most", "up to"):
        return p100 <= v
    return abs(v - p100) <= (max(1.0, 0.1 * p100) if w else 0.5)


def check_text(text, tab, all_features, aliases=None):
    """Claims in the shown text. 'unverifiable_*' means the checker cannot check it (reported apart from false claims).
    Each direction phrase is attributed to the features named since the previous phrase, else to those named right
    after it, else to "all"/"the three" (every top feature) or "these"/"they"/"it" (the clause before)."""
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text)
    fails = []
    top = {r["feature"]: r for r in tab["top"]}
    clauses = [c for s in SENTENCE.split(text.strip()) for c in CLAUSE.split(s) if c.strip()]
    before = []
    for s in clauses:
        mentioned, t = _mentions(s, all_features, aliases)
        fails += ["text_feature_outside_top" for f in mentioned if f not in top]
        feats = lambda seg: [mentioned[ord(k.lower()) - 97] for k in MARK.findall(seg)]
        clause_named = [top[f] for f in mentioned if f in top]
        dirs = _directions(t)
        for n, (a, b, eff, verb) in enumerate(dirs):
            seg_before = t[dirs[n - 1][1] if n else 0:a]
            seg_after = t[b:dirs[n + 1][0] if n + 1 < len(dirs) else len(t)]
            cut = list(re.finditer(r",\s*(?:and|but|so|yet)\b|\bbut\b", seg_before))
            if cut and feats(seg_before[cut[-1].end():]):
                seg_before = seg_before[cut[-1].end():]
            words = re.findall(r"[\w']+", t[:a])
            if any(NEGATION.fullmatch(w) for w in re.findall(r"[\w']+", seg_before)) or NEG_SUBJECT.search(seg_before):
                fails.append("unverifiable_negation")
                continue
            if IF_OPENS.search(t) or any(MODAL.fullmatch(w) for w in words[-2:]) or (
                    words and words[-1].lower() == "to" and verb in BASE_VERB):
                fails.append("unverifiable_conditional")   # what-if lines belong in if_changed, checked by the scorer
                continue
            who = feats(seg_before) or ([] if re.match(r"\W*(?:unlike|not|except|than|compared|rather|instead|but|while|whereas)\b", seg_after, re.I) else feats(seg_after))
            if not who:
                seg = seg_before
                lead = re.match(r"^\W*(?:it|they|these|those|both)\b(?:\W+[\w']+){0,3}\W*$", seg_before, re.I)
                if EVERY.search(seg):
                    who = list(top)
                elif before and lead and (PREVIOUS.search(seg) or THEY.search(seg) and len(before) > 1
                                          or IT.search(seg) and len(before) == 1):
                    who = [r["feature"] for r in before]
            if not who:
                fails.append("unverifiable_direction")
            fails += ["text_direction_wrong" for f in who if f in top and top[f]["effect"] != eff]
        if not clause_named and EVERY.search(t):
            clause_named = list(top.values())
        before = clause_named
        for m in list(BAND_WORD.finditer(t)) + list(BAND_IS.finditer(t)):
            if m.group(1).lower().replace("moderate", "medium") != tab["band"]:
                fails.append("text_band_wrong")
        what_if = bool(IF_OPENS.search(t) or HYPOTHETICAL.search(t))
        t = RANK.sub(" ", t)                               # ranks: "rank 2", "#2", "top 3", ": 2 <feature>"
        for m in NUMBER.finditer(t):
            v = float(m.group(0).rstrip("% ").replace(",", ""))
            if m.group(1):                                 # a percentage must be the predicted probability
                if not _percent_ok(v, 100 * tab["p"], t[:m.start()]):
                    fails.append("text_number_wrong")
                continue
            att = ATTACHED.search(t[:m.start()]) or ATTACHED_AFTER.search(t[m.end():])
            if att:
                f = mentioned[ord(att.group(1).lower()) - 97]
                if f not in top:
                    continue                               # attached to a feature outside the table: flagged above
                ok = same_value(v, top[f]["value"])
            elif not clause_named or not any(same_value(v, r["value"]) for r in clause_named) and any(
                    same_value(v, r["value"]) for r in top.values()):
                fails.append("unverifiable_number")         # no feature named, or the value of one named by paraphrase
                continue
            else:                                          # a bare number must be the value of a feature named here
                ok = any(same_value(v, r["value"]) for r in clause_named)
            if not ok:                                     # a what-if sentence may state a hypothetical value
                fails.append("unverifiable_number" if what_if else "text_number_wrong")
    return fails


def unsupported(fails):
    return [f for f in fails if not f.startswith("unverifiable")]


def explained(y, n=50, seed=0):
    """Positions of the explained customers: n churners and n non-churners, drawn without replacement."""
    rng = np.random.default_rng(seed)
    pos, neg = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    return np.r_[rng.choice(pos, min(n, len(pos)), replace=False), rng.choice(neg, min(n, len(neg)), replace=False)]


def check(out, tab, ctx, x, pb):
    """Every reason an explanation is unsupported; [] means every claim checked out."""
    if isinstance(out, str):
        try:
            out = json.loads(out)
        except ValueError:
            return ["schema"]
    keys = {"risk_band": str, "drivers": list, "if_changed": list, "action": str, "explanation": str}
    if not isinstance(out, dict) or any(not isinstance(out.get(k), t) for k, t in keys.items()):
        return ["schema"]
    drivers, cfs = out["drivers"], out["if_changed"]
    if not (1 <= len(drivers) <= 3 and len(cfs) <= 2 and out["risk_band"] in ("high", "medium", "low")
            and out["explanation"].strip()
            and all(isinstance(d, dict) and isinstance(d.get("feature"), str) and d.get("effect") in EFFECTS
                    and isinstance(d.get("value"), (int, float)) and not isinstance(d.get("value"), bool)
                    for d in drivers)
            and all(isinstance(c, dict) and isinstance(c.get("feature"), str) and c.get("change") in CHANGES
                    for c in cfs)):
        return ["schema"]
    fails = []
    if out["risk_band"] != tab["band"]:
        fails.append("band_wrong")
    top = {r["feature"]: r for r in tab["top"]}
    ranks = []
    for d in drivers:
        r = top.get(d["feature"])
        if r is None:
            fails.append("driver_outside_top")
            continue
        if d["effect"] != r["effect"]:
            fails.append("driver_effect_wrong")
        if not same_value(d["value"], r["value"]):
            fails.append("driver_value_wrong")
        ranks.append(r["rank"])
    if len({d["feature"] for d in drivers}) != len(drivers):
        fails.append("driver_repeated")
    first = top.get(drivers[0]["feature"])
    if ranks != sorted(ranks) or (first is not None and first["rank"] != 1):
        fails.append("driver_order_wrong")                 # most important first: the first driver must be rank 1
    seen = set()
    for c in cfs:
        if c["feature"] in seen:
            fails.append("cf_repeated")                    # a repeat is not counted twice
            continue
        seen.add(c["feature"])
        if c["feature"] not in top:
            fails.append("cf_outside_top")
        elif (e := ctx.cf_effect(x, c["feature"], c["change"])) != "holds":
            fails.append("cf_" + e)
    if out["action"] != expected_action(tab, pb):          # includes an id that is not in the playbook
        fails.append("action_off_playbook")
    return fails + check_text(out["explanation"], tab, ctx.features, pb.get("aliases"))


def pilot_set(y, n=25, seed=1):
    """Customers for pipeline checks: from the same test set, never in the explained set."""
    rest = np.setdiff1d(np.arange(len(y)), explained(y))
    return np.random.default_rng(seed).choice(rest, n, replace=False)


def customers(scorer, pick=explained):
    """Split 0: the fitted scorer's checking context and (test position, features, table) per picked customer."""
    X, y = core.load()
    tr, te = core.split(y, 0)
    m = core.fit(scorer, X.iloc[tr], y[tr], 0)
    Xte = X.iloc[te].to_numpy(float)
    c, p = core.contributions(m, X.iloc[te]), core.proba(m, X.iloc[te])
    ctx = Context(X.columns, m, X.iloc[tr])
    return ctx, [(int(i), Xte[i], table(list(X.columns), Xte[i], c[i], p[i])) for i in pick(y[te])]


def median_baseline(tab, ctx, x):
    """A what-if rule with no LLM: move each top feature that raises risk toward its training median (at most 2)."""
    out = []
    for r in tab["top"]:
        j = ctx.features.index(r["feature"])
        if r["effect"] == "raises" and x[j] != ctx.med[j] and len(out) < 2:
            out.append({"feature": r["feature"], "change": "lower" if x[j] > ctx.med[j] else "higher"})
    return out


def blind_baseline(tab):
    """A what-if rule from the table alone: "lower" for each top feature that raises risk (at most 2)."""
    return [{"feature": r["feature"], "change": "lower"} for r in tab["top"] if r["effect"] == "raises"][:2]
