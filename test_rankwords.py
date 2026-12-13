"""Frozen cases for rankwords.py, committed before it was run on the measured outputs. Sentences marked "pilot" are
from results/pilot_calls*.jsonl with their own tables; the rest are written from the grammar. None is from the 40
audit items or the measured run. Run: .venv/bin/python -I test_rankwords.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rankwords  # noqa: E402


def tab(*rows):
    return {"top": [{"rank": i + 1, "feature": f, "effect": e} for i, (f, e) in enumerate(rows)]}


A = tab(("Seconds of Use", "lowers"), ("Call Failure", "raises"), ("Status", "lowers"))          # pilot 510
B = tab(("Frequency of use", "lowers"), ("Status", "lowers"), ("Complains", "lowers"))           # pilot 470
C = tab(("Age Group", "lowers"), ("Frequency of use", "raises"), ("Seconds of Use", "raises"))   # pilot 457
D = tab(("Seconds of Use", "raises"), ("Call Failure", "lowers"), ("Status", "lowers"))          # pilot 16
E = tab(("Complains", "raises"), ("Frequency of use", "raises"), ("Seconds of Use", "raises"))   # pilot 80
F = tab(("Seconds of Use", "lowers"), ("Status", "lowers"), ("Call Failure", "raises"))          # pilot 482
W = "text_rank_word_wrong"
CASES = [
    # pilot sentences, true
    (A, "The top driver raising risk is Call Failure (19), which suggests network issues.", []),
    (B, "The top driver lowering risk is Frequency of use at 65, which lowers churn risk.", []),
    (B, "The top driver is Frequency of use at 65 which lowers risk by indicating active engagement.", []),
    (C, "The highest-ranked risk driver is Frequency of use at 6, which prompts a usage bundle action.", []),
    (C, "The highest-ranked feature raising risk is Frequency of use (rank 2) but also Seconds of Use (rank 3).", []),
    (D, "The second-highest impact feature is 'Call Failure' at 0, which lowers risk.", []),
    (E, "The top driver is 'Complains' at level 1 which raises risk.", []),
    (E, "Frequency of use=0 and Seconds of Use=0 also raise risk but the highest-ranked feature that raises risk is "
        "Complains, leading to action service_recovery.", []),
    (F, "The main risk driver is Call Failure at 14 which raises risk.", []),
    (F, "Raising risk actions include reviewing plan/tariff, but the highest-ranked raising feature is Call Failure.", []),
    # pilot sentences, wrong
    (A, "The second-highest driver Seconds of Use (10,190) actually lowers risk by indicating high usage.", [W]),
    # pilot sentences, skipped: a question, a negation, no feature named, a plural
    (B, "The highest-ranked feature that raises risk among these?", []),
    (B, "The highest-ranked feature that raises risk is not listed among top three.", []),
    (E, "However, the action is for the highest-ranked feature that raises risk.", []),
    (B, "The top three drivers all lower the low churn risk.", []),
    # from the grammar
    (A, "The top driver is Call Failure.", [W]),
    (A, "The top feature is Seconds of Use.", []),
    (A, "The top driver lowering risk is Status.", [W]),
    (A, "The second lowering driver is Status.", []),
    (A, "The third feature is Status.", []),
    (A, "The third feature is Call Failure.", [W]),
    (B, "The top driver raising risk is Status.", [W]),
    (D, "The most important factor that increases churn risk is Seconds of Use.", []),
    (D, "The leading contributor reducing risk is Status.", [W]),
    (D, "The leading contributor reducing risk is Call Failure.", []),
    (E, "The top risk-raising feature: Complains.", []),
    (E, "The top risk-raising feature: Frequency of use.", [W]),
    (E, "The main driver is complaints.", []),
    (C, "The main risk driver is Seconds of Use.", [W]),
    (C, "If the top driver were Seconds of Use, the action would differ.", []),
]
bad = [(t, want, got) for tb, t, want in CASES if (got := rankwords.flags(t, tb, {"Complains": ["complaint"]})) != want]
for t, want, got in bad:
    print("FAIL", want, got, "|", t)
assert not bad, f"{len(bad)} of {len(CASES)} failed"
print(f"rank-word cases {len(CASES)} ok")
