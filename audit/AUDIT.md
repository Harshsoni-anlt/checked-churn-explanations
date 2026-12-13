# Checker audit, 13 Dec (PROTOCOL.md §9, design in §12)

40 first-try explanations from the true condition: per model, 10 the checker called clean and 10 it flagged, on the
families a reader can check from the table (copy, text, action, schema). Drawn by `audit_draw.py` (seed 20261213)
and committed with the key before the reader started (64e5709).

The reader was a second language model, blind to the checker's verdicts (no person), given only the packet: no model names, no verdicts, shuffled, strata not mentioned. It
did not judge whether a what-if change would lower risk. Its exact brief is in `reader_prompt.md`, recovered from the
run record after the reviewer asked for it. The labels were saved verbatim (806063d).

**What was fixed before the labels, and what was not.** Only the item-level comparison (the table and the list of
misses) was pre-specified, in `audit_compare.py` at 05b60d8. The by-stratum rates and the whole claim-level section
were added to the script in 6849509, after the labels had been read. They are **post hoc**. Their counts were
re-derived independently by the results critic. Commit order proves the order of commits, not when the labels first
reached the author.

**Lower bounds.** Treat lfm3's text rate (1/100) and its registered primary (16/100) as lower bounds. The checker
does not read ordinal or superlative rank words ("second-highest", "the highest-ranked feature that raises risk is
X"). The audit found one such miss on the clean side (A11) and three more on the flagged side (A15, A18, A28), caught
there only through the action. The computed figure is the rank-word row below: 19/100, itself a lower bound. qwen
has no such wrong claim.

**What lfm3's 16/100 is made of.** 15 are "Complaints" for the column "Complains" in `if_changed`, a field the reader
is not shown. The other one is text. With the spelling mapped, lfm3's primary is 1/100. See `results/posthoc.json`.

## By stratum: post hoc (half the sample is flagged by design, so "39 of 40" is not a population rate)
- **False alarms** (checker flagged, reader called it faithful): 0 of 20 [Wilson 0.00, 0.16]. qwen 0/10, lfm3 0/10.
- **Checker misses** (checker clean, reader found an error): 1 of 20 [0.01, 0.24]. qwen 0/10, lfm3 1/10 [0.02, 0.40].
- The what-if verdicts (`cf_false`, `cf_flat`), which drive the co-primary and the product path, were **not
  audited**: the reader has no scorer.

The one miss: **A11** (lfm3, customer 531). "The second-highest lowering driver is Frequency of use at 233", but
Frequency of use is rank 1. The checker reads ranks written as digits ("rank 2", "#2", "top 3", "the 2"), not
ordinal words. §9 leaves number words to this audit, so the checker was not changed.

## Claim level, on the 20 items both flagged: post hoc (counted by `audit_compare.py` as extended in 6849509)
- **Same fields flagged: 12** (A02, A03, A05, A07, A09, A10, A13, A16, A29, A34, A39, A40).
- **The reader also flagged the explanation: 8, all lfm3.** The checker flagged only the action, or the action and
  `if_changed`:
  - 5 restate the wrong action in the text, and nothing else: A06, A22, A23, A24, A35. For example, "offer a bundle
    … via usage_bundle" when no feature raises risk.
  - 2 name the wrong feature as the top one raising risk: A15, A18 ("The highest-ranked feature raising risk is Call
    Failure" when rank 1, Complains, raises risk).
  - 1 does both: A28.
- **The checker flagged a field the reader did not: 0.**

So, on this sample, every lfm3 action error also reached the shown text (8 of 8). None of qwen's 6 did. The
registered primary (copy, text, schema) leaves action out, and the checker does not read "top/highest-ranked feature
that raises risk" as a rank claim. A post-hoc row that adds action to the primary is in `results/posthoc.json`
(§12). Which of the two is the headline, and whether a dated checker change is wanted, is for the critic.

## The reader's "unsure" items
- **A01** (lfm3): in a what-if sentence, "increasing Status to 1" when Status is already 1. The checker marks the
  sentence `unverifiable_conditional`, so neither side calls it a false claim.
- **A21** (lfm3): adds units the table does not give ("10 months", "1678 seconds of use per day"). Derived units are
  left to this audit (§9). The prompt forbids them.

## Noted by the reader, not judged
- In A25 and A27 (lfm3), the direction in a what-if sentence contradicts the output's own `if_changed`.
- Several outputs read meanings into codes the table does not define (for example "Status = 1, active").

## The rank-word rule's own blind check (critic Q2, 13 Dec)
`rankwords.py` and its 30 frozen cases were committed before the rule was run on any measured output (4a4dcb3). It
was run once (`posthoc.py`, c9ab7c5). A fresh sample, leaving out the 40 audited first tries, had 15 sentences it
flagged and 15 rank claims it passed, from all conditions and both models (`audit_rankwords_draw.py`, seed
20261214). The packet, the key and the brief were committed before the reader started. The labels were saved
verbatim (93b8da7) and compared by a script committed before they arrived (2a227f4).
- **Misses:** 0 of 15 passed claims [Wilson 0.00, 0.20], **among claims the rule parses.** The passed pool held
  only sentences the rule's grammar already matched, so this measures how well it judges what it parses, not how
  many rank claims it finds. Two first-try claims fall outside its grammar: lfm3 517 (a question) and 540 (reverse
  order, "Call Failure is the highest-ranked raising factor"). Both are already in the primary.
- **False alarms:** 4 of 15 flags [0.11, 0.52]: 4 of 12 in the other conditions and 0 of 3 on first tries. The draw
  ran once. Its seed happened to take all three first-try flags from the pool of 51, which the critic found happens
  in 4 of 100 nearby seeds. All four false alarms are one construction, "The second top driver is 'Status'": the rule
  skips the word "second" and reads "top driver". Across all 1,600 calls the rule flags 55 sentences, and 8 of them
  use "second top". All 8 are lfm3 regen; none is on a first try. (The 51 in the draw's pool leave out the 40
  audited first tries.)
- **Reading conventions.** The second reader's brief gave the rule's own conventions ("the top driver" means rank 1;
  judge it right if either reading holds). That fits a test of the rule's implementation, not of its conventions.
- **The six first-try flags** (lfm3 customers 59, 274, 289, 452, 531 and 564) are each confirmed wrong by an
  independent reader:
  - 289, 452 and 564 by this sample's reader;
  - 531, 59 and 274 by the first audit's reader (A11, A15 and A28).
  
  So the first-try row in `results/posthoc.json` is not affected by the false-alarm construction. That row is lfm3's
  primary with rank words added, 19/100, still a lower bound, and qwen's, 4/100.
- **Independence.** The rule's author had read the 40 audit items and the critic's round-1 list of customers before
  writing it. One part of its grammar, "among the list", comes from a measured output (lfm3 517, audit item A18),
  not the pilot. It changes no flag, because that sentence is a question and is skipped. The row's credibility comes
  from the frozen cases and the blind confirmation of all six flags, not from the authorship.
- **The rule was not changed after the sample.** `flagged_by_condition` for flip, regen and stability includes the
  8 "second top" false alarms, so do not quote those counts.
