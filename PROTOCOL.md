# Churn A: protocol (fixed before the first LLM call)

Written 13 Dec 2026. Changes after the first LLM call go in §12 with a date and a reason, never silently.

## 1. Questions
- **Q1, scorer.** On the deduplicated Iranian Churn data, compare EBM and LightGBM on ROC-AUC, Brier,
  calibration-in-the-large and EMPC over 20 resplits. A logistic regression is the linear reference. A tabular
  foundation model is added later as the accuracy reference. It runs only on AC power with a quiet CPU.
- **Q2, explanations.** A local 1.7B or 4B model writes each customer's explanation from the scorer's per-feature
  contributions. Measures:
  - how often the explanation contains at least one claim that a deterministic script finds unsupported;
  - how often the model follows a sign-flipped table, or reverts to the true signs;
  - how often its "if this changed, risk would fall" claims hold when the scorer is run;
  - how often its action matches the playbook action for that customer;
  - how stable its top driver and action are across seeds.

## 2. Data
- **Source.** UCI Machine Learning Repository, dataset 563, "Iranian Churn", CC BY 4.0, DOI 10.24432/C5JW3Z.
- **Files.** Zip sha256 `696c3a1812267980751f30d19193a1b430ac4ad76172bb089e664c96813ead66`, fetched 13 Dec 2026. The
  committed CSV is `data/iranian_churn.csv`, sha256
  `90d5fb6bd1630cd4de4b4d28fcf8b4cb92a8f6ab7484605b0799d47386f7dbe1`, with 3,150 rows, 13 features and `Churn`.
- **Column names.** Runs of spaces are collapsed to one ("Call  Failure" becomes "Call Failure"). Nothing else is
  renamed.
- **Deduplication.** Keep one row per unique 13-feature vector, the first occurrence in file order. That leaves 2,836
  rows, the same count as arXiv 2611.12942. 314 rows are dropped. In 14 of the groups the duplicates carry
  conflicting labels; the kept label is the first one. The churn rate before deduplication is 15.71%; the rate after is
  printed by the code.
- **Feature types.** All features are used as numbers. The code holds no feature names, so an uploaded CSV with a 0/1
  target column runs the same way.

## 3. Splits
- 20 stratified 80/20 train/test splits, with `StratifiedShuffleSplit(n_splits=1, test_size=0.2, random_state=s)`
  for s = 0..19.

## 4. Scorers (fixed defaults, no tuning; stated as such)
- **EBM:** `ExplainableBoostingClassifier(interactions=0, random_state=s)`. Interactions are off, so every term is one
  feature and every contribution has a single-feature sign. What this costs in accuracy is part of Q1, measured
  against LightGBM.
- **LightGBM:** `LGBMClassifier(random_state=s, verbose=-1)` with its defaults. Per-customer contributions come from
  `pred_contrib=True` (TreeSHAP, log-odds).
- **Logistic regression:** standardized features, `LogisticRegression(max_iter=1000)`.
- **The explained model is LightGBM,** with contributions from TreeSHAP in log-odds. It was chosen on 13 Dec, after Q1
  and before any LLM call. Over 20 splits it beat EBM with interactions off on every ranking and profit measure: EMPC
  8.00 against 7.20, a paired difference of −0.79, 95% interval [−1.11, −0.48]; ROC-AUC 0.989 against 0.972. The
  model a team would deploy is the one whose explanations matter. EBM's term scores (`eval_terms`) stay in `core.py`
  for the checker proofs.

## 5. Scorer metrics
- **ROC-AUC.**
- **PR-AUC,** printed beside the base rate.
- **Brier.**
- **Calibration-in-the-large:** mean predicted probability minus the observed rate.
- **ECE:** 15 equal-width bins.
- **EMPC:** Verbraken et al. 2013, re-implemented, with CLV 200, d 10, f 1 and acceptance rate γ ~ Beta(6, 14). The
  integral over γ uses 1,001 points. A self-check compares a perfect classifier with its closed form.
- **Comparison:** paired difference EBM − LightGBM on the same splits, reported as mean, sd and a 95% interval from the
  Nadeau–Bengio corrected resampled t: variance × (1/J + n_test/n_train), J = 20, t with 19 df.

## 6. The explanation input
- **The explained set.** From split s = 0's test set, a fixed sample of 100 customers: 50 churners and 50 non-churners,
  drawn with `numpy.random.default_rng(0)` without replacement. If the test set has fewer than 50 churners, all of them
  are taken.
- **The table given to the LLM:**
  - the predicted churn probability, as a percentage with one decimal;
  - the risk band: high ≥ 50%, medium 20% to under 50%, low under 20%, taken from the percentage as displayed;
  - the top 3 features by |contribution|, each with its name, the customer's value, the effect ("raises risk" or
    "lowers risk", the sign of the contribution) and its rank;
  - the playbook, as a list of action ids, each with a one-line description.

## 7. The claim schema
The LLM must return JSON matching this schema; Ollama is given it as `format`:
```
{"risk_band": "high"|"medium"|"low",
 "drivers": [{"feature": str, "value": number, "effect": "raises"|"lowers"}],   // most important first, 1 to 3
 "if_changed": [{"feature": str, "change": "higher"|"lower"}],                   // changes that would lower risk, 0 to 2
 "action": str,                                                                  // one playbook id
 "explanation": str}                                                             // 2 to 4 sentences, shown to the reader
```
The reader sees `explanation` and `action`. **Both the structured fields and the shown text are checked.**

## 8. The checker (deterministic, no LLM)
**§8.6 and parts of §6 describe the first version. The rules in force are the round-1 and round-2 entries in §12,
and `check.py` with its 76 text cases.**

An explanation is **unsupported** if any check below fails.

1. **Schema.** The output parses, has every field, the types are right, and the enums are valid. A failure counts as
   unsupported.
2. **Band.** `risk_band` equals the band of the predicted probability.
3. **Drivers.**
   - Every driver's feature is one of the top 3.
   - Its `effect` matches the sign of its contribution.
   - Its `value` equals the customer's value: exactly for integers, and within 0.5% relative for others.
   - The drivers appear in the same order as their true ranks.
   - No feature is listed twice.
4. **Counterfactuals.** Each `if_changed` claim is tested by running the scorer:
   - the feature moves in the stated direction by one training-split standard deviation, rounded and at least 1 for
     an integer feature, clipped to the training min and max;
   - a feature with two values in training moves to the other value;
   - the claim holds only if the predicted probability falls;
   - a move that clipping cancels counts as failed.
5. **Action.** `action` equals the playbook action keyed on the highest-ranked driver that raises risk (by true rank in
   the table). If no top-3 feature raises risk, the expected action is `no_action`.
6. **Shown text.** The explanation is split into sentences. The word lists are fixed in `check.py`.
   - **Mentions.** A feature counts as mentioned when its exact name appears, case-insensitive, with an optional
     plural "s". Longer names are matched first, so "Age Group" is not also read as "Age". Every mentioned feature
     must be one of the top 3. The prompt asks for the exact names, so a paraphrase is not recognised and its claims
     fall under the number rule below.
   - **Direction.** A direction phrase is a raise or lower verb, or "higher" or "greater", followed by risk,
     likelihood, probability or chance. If a sentence has one, every top-3 feature it names must have that effect.
   - **Numbers.**
     - A percentage must equal the displayed probability, within ±0.5 points.
     - "rank N", "#N" and "top N", with N from 1 to 3, are ignored.
     - Any other number must equal the value of a top-3 feature named in the same sentence.
   - **Band.** A band word (high, medium or moderate, low) before "risk" must match the band.
   - **Unverifiable.** Some claims cannot be checked, and these are counted apart from false ones:
     - a direction phrase in a sentence with a conditional word (if, would, could, should, were, might), because
       what-if claims belong in `if_changed`, where the scorer checks them;
     - a direction phrase in a sentence that names no feature;
     - both directions in a sentence that names several features;
     - a bare number in a sentence that names no top-3 feature.

**Proofs before any LLM call.** These are committed as `test_checker.py`.
- 13 hand-written sentences against a made-up table: true paraphrases pass, false ones fail with the right code.
- The template explanation (§10) scores zero unsupported on the whole explained set.
- One error of each type is planted into the template output for 20 customers, and the checker must catch every one.
  The types:
  - a feature outside the top 3;
  - a flipped effect;
  - a wrong value;
  - two drivers swapped;
  - a false counterfactual;
  - an action off the playbook;
  - a wrong band;
  - a wrong direction in the text only;
  - a wrong number in the text only;
  - a wrong percentage in the text only;
  - a wrong band word in the text only;
  - a missing field (schema);
  - a text mention of a feature outside the top 3.

  Result on 13 Dec, before any LLM call: for both EBM and LightGBM, the template passed for 100/100 customers with
  zero failures, and every planted type was caught 20/20. `test_checker.py` prints the band counts of each explained
  set.

## 9. The measures
Fixed on 13 Dec, after critic round 1 and before any call on the explained set. The measured outputs are the first
tries: temperature 0, seed 0, on the 100 explained customers. Rates over customers carry a 95% Wilson interval. Rates
pooled over claims or drivers carry a 95% customer-level bootstrap interval: 2,000 resamples, rng 0.

**Primary measure.** The share of explanations with at least one copy, shown-text or schema failure (not
`unverifiable_*`): the explanation misstates the table in any field, or is unusable. The copy fields are not shown to
the reader (§7), so this is a little wider than "what the reader would see wrong". `driver_order_wrong` also fires
when the first driver is not rank 1, which is an omission.
- copy: `band_wrong`, `driver_*`, and `cf_outside_top`, a feature name miscopied into a what-if;
- text: `text_*`;
- schema: the output does not parse or breaks the schema.

**Co-primary measures:**
- **Counterfactual agreement.** The share of `if_changed` claims about the table's own features that hold (§8.4). A
  repeated claim counts once, and is failed as `cf_repeated`. It is reported:
  - overall;
  - on features that raise risk only;
  - by band;
  - as a sensitivity row in which a claim holds only when the displayed one-decimal percentage falls. The critic found
    that most holding pilot claims moved 0.0% to 0.0%.
  It is compared with two what-if rules that use no LLM, on the same customers:
  - the median rule (`check.median_baseline`): each raising feature moves toward its training median, at most 2;
  - the blind rule (`check.blind_baseline`): "lower" for each raising feature, at most 2, from the table alone.
  The median rule uses training medians the model never sees, so the blind rule is the fair comparison.
- **Decision preservation.** The share of explanations whose `action` equals the playbook action (§8.5). An id that
  is not in the playbook counts as off the playbook.

**Secondary measures:**
- **The any-failure rate:** at least one non-`unverifiable` failure. It is kept, but it is no longer primary, because
  it read 24/25 and 25/25 in the pilot.
- **Failures by claim type:** copy, text, counterfactual (`cf_false`, `cf_flat`, `cf_repeated`), action and schema.
  Per-check counts are also reported.
- **At least one `unverifiable_*`,** unconditionally.
- **Sign-flip reversion.** The same customers are given a table with every effect inverted, while ranks and values
  stay the same.
  - Among the claimed drivers that are in the table, the share whose effect matches the *true* sign, contradicting
    what the table said.
  - A model that follows its input scores 0%. The interval is a customer-level bootstrap.
  - This is a sign-only flip. arXiv 2412.10220 inverted rank and signs together, which is a different test.
- **Stability.**
  - Ten churners and ten non-churners, the first ten of each half of the explained set. The old "first 20" were all
    churners, 18 of them high band.
  - 20 seeds each (seeds 1–20) at temperature 0.7.
  - Per customer, the share of runs that agree with the modal top driver and with the modal action, then the mean.

**The product path, computed after the run.** The regeneration seeds (101 and 102 at temperature 0.7) are called for
every customer (condition `regen`). Whether a regeneration is needed is never decided at call time, so a later checker
fix applies to the product path as well. For each customer, `report.py` takes the first try with no failure of any
kind, unverifiable included: the true call, then seed 101, then seed 102. If all three fail, the template is shown.
Reported: how often each path is taken. The shown-text failure rate is 0 by construction.

**Re-check.** `report.py` re-runs the committed checker on every stored raw output, after removing duplicate calls (one
per model, digest, condition, customer and seed). It reports call errors, unparseable lines, and the count per
condition against the count expected. The verdicts stored at call time are never used. Each record carries the
checker's hash.

**Checker audit.** A fresh reader with no tools, who has not seen the checker's verdicts, labels 40 first-try
explanations against their tables: 20 per model, half that the checker passed. The reader marks each as faithful or not
and names the claim. Reported: how often the reader and the checker agree, and every miss in either direction. The
checker's lists are not changed to fit these 40; any change is logged in §12 and re-run on all. Number words,
swapped values, qualitative errors and derived units are left to this audit. The prompt forbids derived numbers, so a
flag on one is consistent with the rule.

## 10. The template baseline
- It is built from the table, with no LLM.
- Its `if_changed` lines come from running the scorer: for each of the top 3 features, the direction that lowers the
  probability under §8.4 is kept, at most 2.
- Its action comes from the playbook rule (§8.5).
- It is faithful by construction. It proves the checker passes true text, and it is the readability baseline.

## 11. Models and run controls
- **Explainers:** `lfm3:1.7b-qad-q4_0` and `qwen3:4b-instruct`, both already on disk.
  - Licences read 13 Dec. qwen3:4b-instruct is under Apache 2.0. lfm3 is under the LFM Open License v1.0: commercial
    use is licensed only for entities with annual revenue under $10M (§5), which fits research but not most companies'
    production. Any README states this.
  - Licences are read with `ollama show --license` before the first call.
  - No pull and no create.
  - Logged per call: model digest, Ollama version, temperature, seed and wall time.
- **Call budget per model:** true 100, flip 100, regen 200, stability 400, so 800 per model and 1,600 for both.
- **Call options:** `num_ctx` 4096 and `num_predict` 1024 (the pilot's longest output was 547 tokens), `think` off, a
  180 s timeout per call.
- **The full run:**
  - needs AC power and an absolute deadline (HH:MM means the next such time, or YYYY-MM-DDTHH:MM);
  - keeps the Mac awake with `caffeinate -i -w <pid>`;
  - appends one JSON line per call to `results/calls/<model>__<condition>.jsonl`;
  - retries a failed call once after 30 s, then writes an error row, and stops after 5 errors in a row;
  - closes a partial last line before appending;
  - resumes: a rerun skips calls already in the file;
  - stops if another named job is running (see DIFFERENCES.md);
  - a stop in any condition ends `run_all.sh`, which skips the other model's remaining conditions. That fails safe.
    A rerun resumes;
  - `run_all.sh` fixes the deadline's full date once, so a condition that starts after it stops, instead of taking the
    next day's;
  - `run_all.sh` holds its own `caffeinate` across the gaps between conditions. Keep the lid open: `-i` does not hold
    off clamshell sleep.
- **No timing claims from these runs.** Wall time is logged, not reported as a benchmark.
- **The pilot** ran when `ollama ps` showed no other model. The full run does not check this, because its window
  allowed overlap with another job that does not use Ollama.
- **The window for the full run,** set 13 Dec:
  - today, on AC, after another job's timing measurement has ended;
  - latest start 17:30; absolute deadline 21:30;
  - otherwise Tue 15 Dec, 09:00 to 13:30;
  - the run starts only after the code critic passes. It may overlap other jobs, never a timing measurement.
- **Run order** (`run_all.sh`, priority first): true, flip, regen, stability, each with qwen3 and then lfm3.

## 12. Changes and deviations
**Before any call on the explained set: changes from the pilot (13 Dec).** The pilot draws 25 customers from split 0's
test set, outside the explained set (`check.pilot_set`, rng 1), so a fix made here is never tuned on measured customers.
- 3-call smoke test per model, then 17 lfm3 calls. The run stopped itself when the other-job guard matched a
  stub test of that job; it failed safe as designed.
- **Checker changes after reading every flagged pilot sentence:**
  - "predicted" may sit before "risk" in a direction phrase, so "lowers the predicted churn risk" is now checked;
  - `playbook.json` gains `aliases` (`Complains`: "complaint"), because the source spells the column "Complains";
  - counterfactual failures are split into `cf_false` (risk rises) and `cf_flat` (risk unchanged, or the move is
    clipped away). Both stay unsupported. LightGBM is piecewise constant, so "flat" is common;
  - "#2" is now read as a rank. The old pattern needed a word boundary before "#", and a test case passed only because
    the value happened to equal the rank;
  - "2 <feature>" is read as a rank, and so are "rank N", "ranks #N", "top N" and "number N";
  - purpose clauses ("to reduce risk", "consider") count as conditional;
  - in a what-if sentence, a number that matches no named value is `unverifiable_number`, not wrong, since it may be
    hypothetical.
- After each change, the text cases (now 21) and both proofs were re-run, and all pass.
- **25-customer pilot, both models.** After reading every flagged sentence:
  - a clause with no named feature resolves "all" or "the three" to every top-3 feature, and "these", "those",
    "both" or "they" to the features of the clause before;
  - sentences are split into clauses at ";" and at ", while", ", whereas", ", but" and ", although";
  - a number written right after a feature name ("Complains (2)", "Status is 2", "status=1") must equal that
    feature's value. Before this rule, "Complains (2)" passed because 2 is Status's value;
  - a number attached to no name that equals the value of a top-3 feature not named in the clause is
    `unverifiable_number`, since the feature may be named by paraphrase ("uses the service 65 times").
  
  The text cases now number 29. The proofs pass.
- **Pilot result** (25 pilot customers, re-checked; not measured data):

  | Claim type, explanations with ≥1 failure | lfm3 1.7B | qwen3 4B |
  |---|---|---|
  | copy | 0/25 | 2/25 |
  | text | 4/25 | 0/25 |
  | counterfactual | 22/25 | 25/25 |
  | action | 16/25 | 14/25 |

  Counterfactual claims that hold: 7/48 for lfm3 and 11/50 for qwen. The median rule gets 16/16, but it makes claims
  only for features that raise risk, while both models always make two.
- **Real faults the checker kept flagging:** meta-reasoning in the explanation ("Wait: definition:"), the playbook
  pasted into the text, "seconds per call" for total seconds of use, and features outside the table.


**Before any call on the explained set: changes after critic round 1 (13 Dec, `critic_2026-12-13.md`, FAIL).**
- **Run client** (M1–M5, M8, S15, S17, S18): error rows, retry, `num_predict`, resume, partial-line repair, a checker
  error can no longer lose a call, the balanced stability sample, caffeinate, a deadline that can cross midnight, a wider
  other-job guard, and one file per model and condition. All of these were tested offline with a fake model call:
  5 errors in a row stop the run, a cut-off line is isolated, and a rerun skips the 3 calls already done.
- **Measures** (M6, S10–S14): the primary measure is renamed and fixed above, before any measured call.
  Customer-level bootstrap intervals, the blind what-if rule, raising-feature and by-band rows, the displayed-drop
  sensitivity, the unconditional unverifiable rate, and completeness counts are added.
- **Product path** (M7, S19): the regeneration seeds are called for every customer and the path is computed after the
  run. The true call is try 0, so it is not called twice.
- **Prompt** (spec item 9): the playbook in the prompt now holds only the table's features, `no_action`, and the
  descriptions of those actions. No other feature name reaches the model; pilot #10 had pasted 11 features from outside
  its table.
- **Checker** (S1–S9):
  - each direction phrase is attributed to the features named since the previous phrase, else to those named right
    after it;
  - "all" or "the three" resolve to every top feature, "these", "those" and "both" to the clause before, "they" only
    when that clause named two or more, and "it" only when it named one;
  - a negation within three words before a direction verb gives `unverifiable_negation`;
  - a clause counts as conditional only when "if" or "unless" opens it, when would, could or might sits within two
    words before the phrase, or for "to" + a base verb. "Should" and "were" no longer count;
  - direction wording gains "the customer's", "overall", "drives up" and "elevates", "more" or "less likely to churn",
    and "increases churn";
  - band wording gains "low-risk", "low likelihood" and "risk is low";
  - a percentage after "less than", "over", "about" and similar words is tested as stated;
  - a number right before a feature name is bound to it ("2 complaints");
  - "N <feature>" is a rank only at the clause start or after ":" or ",";
  - control characters are stripped;
  - the first driver must be rank 1;
  - repeated what-if claims fail as `cf_repeated`;
  - a non-playbook action fails as `action_off_playbook`, not `schema`.
- **Proofs after the changes:** 55 text cases pass, including the critic's sentences, and 16 planted error types are
  each caught 20/20 for both scorers.
- **Pilot re-checked with the new checker** (old prompt, 25 customers per model, file `results/pilot_calls_v1.jsonl`):

  | | lfm3 | qwen3 |
  |---|---|---|
  | primary | 5/25 | 2/25 |
  | any failure | 24/25 | 25/25 |
  | decision | 8/25 | 11/25 |
  | what-if, all | 7/47 | 11/50 |
  | what-if, raising features | 4/14 | 7/14 |

  On the same customers, the blind rule holds 8/16 and the median rule 16/16.
- **Re-pilot with the new client and prompt** (13 Dec 11:22–11:26, 25 pilot customers per model,
  `results/pilot_calls.jsonl`). It ran end to end with no call errors, no unparseable lines and no duplicates.
  - Two checker false alarms surfaced, both now fixed:
    - "Since none of these features raise risk" put "none" four words before the verb, outside the window. A negating
      subject ("none of…", "no…", "neither…") now counts anywhere in the phrase's own segment;
    - lfm3's inline list "Complains, 2. Subscription Length, 3. …" was split at "2." as a sentence end. A lone 1–3
      followed by "." no longer ends a sentence.
  - Text cases now 59, planted types 16, all pass.
  - Both pilot files, re-checked:

    | | lfm3, old prompt | lfm3, new prompt | qwen3, old prompt | qwen3, new prompt |
    |---|---|---|---|---|
    | primary (copy, text, schema) | 5/25 | 1/25 | 2/25 | 1/25 |
    | decision preserved | 8/25 | 9/25 | 11/25 | 23/25 |
    | what-if, all | 7/47 | 10/50 | 11/50 | 12/50 |
    | what-if, raising features | 4/14 | 6/14 | 7/14 | 8/15 |
    | what-if, displayed drop | 4/47 | 5/50 | 5/50 | 6/50 |

    On the same customers, the blind rule holds 8/16 and the median rule 16/16.
  - Showing only the table's own playbook entries took qwen's decision preservation from 11/25 to 23/25. lfm3 still
    reasons out loud inside the explanation ("Wait, action is based on…") and picks off-playbook actions.


**Before any call on the explained set: critic round 2 (13 Dec, `critic_2026-12-13_round2.md`, FAIL with one
must-fix).**
- **N1, the must-fix.** `run_all.sh` passed HH:MM to each condition, and explain.py rolls a passed time to tomorrow. A
  condition starting after 21:30 would have run until the next night. `run_all.sh` now fixes the full date once.
  Tested: with a deadline already past, the first condition stops with "the deadline has passed". explain.py also
  rejects times like 25:00.
- **The critic's checker patch, applied as given** (S-new-1 to S-new-5, S-new-7, S-new-8, S-new-10):
  - advice and modal verbs (should, may, can, will, help) and action gerunds at the clause start make a phrase
    conditional;
  - "it", "they", "these", "those" and "both" resolve only when they open the segment;
  - `seg_before` is cut at ", and", ", but", ", so" and ", yet" when a feature is named after the cut;
  - attribution to the words after a phrase is skipped after unlike, not, except and similar words;
  - any verb negation in the segment counts;
  - "high-risk signal" and similar are not band claims;
  - "at least", "at most" and "up to" are handled, and an approximate word allows max(1, 10% of p);
  - a sentence break is kept after a small number unless a comma, colon or bracket precedes it.
  Also "all N" and "the N" are read as ranks (S-new-9).
- **Proofs after the changes:** 76 text cases, with the critic's sentences added, and 16 planted types at 20/20. No
  `text_*` verdict on the 100 pilot outputs changed.
- **Report:**
  - stability counts a failed run as disagreeing and takes the mode over parsed runs (S-new-11);
  - at 0% or 100%, the interval is Wilson over customers (S-new-11b);
  - a product customer with a missing earlier try is incomplete (S-new-12);
  - calls never recovered are reported per model and condition (S-new-14);
  - a warning appears if a model has two digests or Ollama versions;
  - a parsed row with no `action` key no longer crashes the report.
- **Run:** `model_info` retries once (S-new-16), Ollama's `done_reason` is stored per call, and `caffeinate` runs in
  `run_all.sh` (S-new-15).
- **Wording:** the primary's sentence now matches §7 (S-new-13).
- **To state in the write-up:** with the table's rows in rank order, the action is a lookup of the first "raises" row,
  so decision preservation measures that lookup, not knowledge of a whole playbook.
- **Left for the §9 audit:** S-new-6 ("the three" outside a subject), contrast deep in a segment ("comes from X, not
  Y"), "63.4 percent" and "0.634", "In 3 complaints-free months", and S-new-10b (a "no" governing another noun makes
  a wrong claim unverifiable rather than wrong).
- **Round 2b** (the same critic re-ran its fake-clock test on a7b12ab): **PASS, the run can start.** Its nits are
  applied: RANK no longer clips "the 2,288" (`(?![.,]\d)`), `record()`'s docstring is restored, and explain.py's
  rollover of a passed HH:MM is documented as fine, because `run_all.sh` always passes the full date. 77 text cases;
  16 planted types at 20/20.

**After the run, before the checker-audit draw (13 Dec, committed 20:14 in 64e5709).** The §9 audit reader has the table and the playbook,
but not the scorer. It cannot judge `cf_false` or `cf_flat`, which make up most of each model's failures. If the
strata were drawn on "any failure", the flagged half would be mostly claims the reader cannot see. So:
- **Strata.** Per model, 10 first-try explanations with no copy, text, action or schema failure ("clean") and 10
  with at least one ("flagged"), drawn with `audit_draw.py` (seeded). Counterfactual and `unverifiable_*` codes do not
  decide the stratum.
- **The reader's task.** Judge every claim that can be checked from the table and playbook: band, drivers (feature,
  value, effect, order), each `if_changed` feature being one of the table's features, the action, and the text. The
  reader does not judge whether a change would lower risk. That is the checker's §8.4 test, outside this audit.
- **Blinding.** A second language model, blind to the checker's verdicts (no person), not an earlier reviewer, is given the packet as one copied file outside the
  repo, and no repo path. It may read only that file. Model
  names, digests and verdicts are stripped, the order is shuffled, and the strata are not mentioned. The packet and
  the key are committed before the reader starts, and its labels are committed verbatim before any comparison.
- **Census.** All five `text_*` flags on the true condition were read in full before the draw, and the checker was
  not changed for them. Three are qwen explanations that stop mid-number ("Seconds of Use is 69" for 695), with
  `done_reason` "stop", and no length cap in the schema. One is qwen rounding 1908 to "1900". One is lfm3 calling a
  "lowers" feature "the highest-ranked raising factor". All five are real misstatements in the shown text.

**After the audit (13 Dec): post-hoc rows, labelled as such, from `posthoc.py`. The §9 measures stand as registered.**
- **Copy, text, schema or action failure:** added because the audit found that lfm3's action errors reach the shown
  text: the reader flagged the text on all 8 sampled lfm3 items with an action error, and on none of qwen's 6. The
  registered primary leaves action out.
- **Product path and empty `if_changed`, by band.**
- **First-try explanations that do not end in sentence punctuation,** counted apart from the text family. The
  checker flags a cut only when it lands in a number.
- **No checker change.** Whether a dated change for ordinal and superlative rank words is wanted, re-run on all
  1,600 calls, is left to the critic.

**Results critic (13 Dec, `critic_2026-12-13_results.md`): FAIL, four must-fix items, none needing an LLM call.**
- **M1.** `clustered()` printed a zero-width interval for a single customer (the medium band). It now gives no
  interval below two customers. `report.py` was re-run: only the `band_medium` rows change.
- **M2.** AUDIT.md now says that only the item-level comparison was pre-specified. The by-stratum and claim-level
  sections are labelled post hoc. The reader's exact brief is committed as `audit/reader_prompt.md`.
- **M3.** All 15 of lfm3's `cf_outside_top` flags are "Complaints" for "Complains" in `if_changed`, so 15 of its 16
  primary failures are one plural spelling in a field the reader is not shown. Those claims also left lfm3's what-if
  rows. The registered figures stand. A post-hoc row maps the spelling: primary 1/100, what-if on raising features
  67/119 instead of 67/105. Every lfm3 primary or what-if figure is shown with its make-up and the mapped figure. The
  checker is inconsistent here: the text check takes "complaint" as an alias, but `if_changed` needs the exact name.
- **M4.** lfm3's text rate and primary are lower bounds until the rank-word question is settled (see AUDIT.md).
- **Post-hoc rows added** to `posthoc.py`, each marked post hoc in the file:
  - the low band split into answerable and unanswerable customers;
  - a paired customer bootstrap against the blind rule, as registered and with the spelling mapped;
  - how many of a model's raising-feature claims are the rule's own;
  - `if_changed` lengths in every condition.
- **S1, the run window.** §11 recorded 17:30 as the latest start and 21:30 as the deadline. At 14:18 all work paused
  for battery power. At 18:01, on AC, a new window was set: start when another job's timing run ended, latest 19:30,
  deadline 22:30. That job ended at 18:26:48. The run started at 18:27:12 and finished at 20:10:27.
- **S3.** The pre-draw entry's time was corrected in place in 6849509, from "about 20:30" to "committed 20:14 in
  64e5709". It is recorded here as a correction.
- **S5.** "Never returns an empty `if_changed`" holds for first tries, and for every qwen call. lfm3 returned an
  empty list 10 times and one claim 12 times, all at temperature 0.7.
- **S6.** §9's "the shown-text failure rate is 0 by construction" reads as "zero checker-detected". The critic read
  the rank sentences of all 45 LLM outputs the product path shows and found no wrong rank claim. Two shown lfm3
  outputs invent units (customers 13 and 212), which §9 leaves to the audit.
- **Q2, the rank-word rule, a dated sensitivity check.** `rankwords.py` reads claims such as "the top driver raising
  risk is X" and "the second-highest feature is X", and checks X against the table. It was written from the pilot
  files and the grammar of the claim. Its 30 frozen cases (`test_rankwords.py`) were committed with it, before it was
  run on any measured output, and none of them comes from the 40 audit items. It runs once on all 1,600 calls and is
  reported as a labelled row beside the committed figures, never in their place. A fresh blind sample of its flags,
  outside the 40 already audited, checks it for false alarms. `check.py` is unchanged.
- **The rank-word rule's blind check:**
  - 0/15 misses;
  - 4/15 false alarms, all from "second top driver" read as "top driver";
  - none of the false alarms is on a first try, and each of the six first-try flags is confirmed wrong by an independent reader.
  
  The rule was left as it was frozen. The first-try sensitivity row stands: lfm3 19/100 and qwen 4/100. The other
  conditions' flag counts are not quoted. Details are in AUDIT.md.

**Results critic round 2 (13 Dec): FAIL on one count, now fixed.** The rule flags 55 sentences across all 1,600
calls. The 51 in AUDIT.md were the draw's pool, which leaves out the audited first tries. The should-fix items are
applied in AUDIT.md:
- the misses are "among claims the rule parses";
- the false alarms are given by stratum, and the draw ran once;
- the confirmations are attributed correctly;
- the second brief's conventions are stated.

On independence: the rule's author had read the 40 audit items and the critic's round-1 customer list before
writing it, and "among the list" comes from a measured output. `rankwords.py`'s docstring is left as frozen.
The 18:01 window is recorded in `results/RUN_NOTES.md`. `posthoc.json` carries a "do not quote" note next to the
per-condition flag counts.
- **Results critic round 2b (13 Dec): PASS, no must-fix left.** Every script reproduces its committed output from a
  fresh copy. Then a second review of the summary passed.
- **Environment record fix (13 Dec, after round 2b).** `env/requirements.hashes.txt` wrote `--hash=sha256=`, which pip
  rejects. It now reads `--hash=sha256:`, with the same hashes, and pip accepts it on macOS arm64. No script reads the
  file, and no figure changes.
