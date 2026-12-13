"""Rank-word claims in the explanation text (PROTOCOL.md §12, 13 Dec, results critic Q2). A sensitivity check beside
the registered checker, which it does not change. Written from the pilot files and the grammar of the claim, before
it was run on the measured outputs.

A claim is "<the> ORDINAL [effect] driver|feature|factor|contributor [effect clause] [is|was|=|:|,] X" with X a table
feature. ORDINAL is top, highest(-ranked), most important, main, primary, leading, biggest, strongest or first
(position 1), second (2) or third (3). The effect is "raising" or "lowering", before the noun or in a clause after it
("that raises risk", "lowering churn risk"). X must be the feature at that position among the table's features with
that effect, or among all three when no effect is named. "Risk driver" is ambiguous (any driver, or one that raises
risk), so it passes if either reading holds. Questions, plural nouns, and a sentence where X is not a table feature
(as in "is not listed") are skipped. Code: text_rank_word_wrong."""
import re

import check

ORD = (r"(?P<ord>top|highest|most important|main|primary|leading|biggest|strongest|first|second|third)"
       r"(?:[- ](?:highest|ranked|most important|most influential|largest|biggest|strongest))?(?:[- ]ranked)?")
PRE = r"(?:\s+(?P<pre>risk[- ]raising|raising|risk[- ]lowering|lowering|risk))?(?:\s+(?:impact|importance|influence))?"
NOUN = r"\s+(?:driver|feature|factor|contributor)\b"
POST = (r"(?:\s+(?:that\s+)?(?P<post>rais(?:es|ing)|increas(?:es|ing)|lower(?:s|ing)|decreas(?:es|ing)|reduc(?:es|ing))"
        r"(?:\s+(?:the\s+)?(?:customer'?s\s+)?(?:churn\s+)?risk)?)?")
LINK = r"(?:\s+among\s+(?:these|them|the\s+(?:list|table|features)))?\s*(?:\b(?:is|was)\b|=|:|,)?\s*['\"‘“]?"
CLAIM = re.compile(r"\b" + ORD + PRE + NOUN + POST + LINK, re.I)
POSITION = {"second": 2, "third": 3}


def _effect(m):
    pre, post = (m.group("pre") or "").lower(), (m.group("post") or "").lower()
    if "rais" in pre or post.startswith(("rais", "increas")):
        return ("raises",)
    if "lower" in pre or post.startswith(("lower", "decreas", "reduc")):
        return ("lowers",)
    return ("raises", None) if pre == "risk" else (None,)


def _feature_at(rest, tab, aliases):
    forms = [(r["feature"], r["feature"]) for r in tab["top"]]
    forms += [(a, n) for n, al in (aliases or {}).items() for a in al if n in {r["feature"] for r in tab["top"]}]
    for form, name in sorted(forms, key=lambda f: -len(f[0])):
        if re.match(re.escape(form) + r"s?\b", rest, re.I):
            return name
    return None


def flags(text, tab, aliases=None):
    out = []
    for sentence in check.SENTENCE.split(text or ""):
        if sentence.rstrip().endswith("?"):
            continue
        for m in CLAIM.finditer(sentence):
            x = _feature_at(sentence[m.end():], tab, aliases)
            if x is None:
                continue
            k = POSITION.get(m.group("ord").lower(), 1)
            ok = False
            for eff in _effect(m):
                ranked = [r["feature"] for r in sorted(tab["top"], key=lambda r: r["rank"]) if eff in (None, r["effect"])]
                ok |= len(ranked) >= k and ranked[k - 1] == x
            if not ok:
                out.append("text_rank_word_wrong")
    return out
