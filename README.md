# Checked churn explanations

Can a small language model running on a laptop explain a churn score to a retention agent without making things up?
Two models, qwen3 4B and lfm3 1.7B, each explained the same 100 customers from a short table produced by a churn
model. Each answer holds a short explanation and a retention action, which the agent sees. It also holds fields the
agent does not see: the drivers it names, and up to two "what-if" changes that would lower the customer's risk. A
rule-based checker, with no second model involved, tested the claims it can parse against the table and against the
churn model itself.

Figures marked post hoc were decided after the run. Every other figure was registered in `PROTOCOL.md` before any
call on these 100 customers. Intervals are 95%.

## What it found

- **Copying the table.** qwen3 misstated it in 4 of 100 answers: three stop in the middle of a number ("Seconds of
  Use is 69" for 695), and one rounds 1908 to "1900". lfm3 misstated it in 16 of 100, but 15 of those are one
  spelling slip: it wrote "Complaints" for the column "Complains", in a field the agent does not see. With that
  spelling mapped, lfm3's figure is 1 of 100 (post hoc). Adding the wrong rank claims that the checker cannot read
  ("the highest-ranked feature that raises risk is X") gives lfm3 at least 19 of 100, or 7 with the spelling mapped.
  qwen3 stays at 4 (post hoc).
- **Picking the action.** The prompt gives the rule: the action belongs to the first table row that raises risk. So
  this measures following a lookup, not knowing a playbook. qwen3 picked the right action for 89 of 100 customers,
  lfm3 for 63. In all 8 audited lfm3 answers with a wrong action, the reader also found an error in the text the
  agent sees, usually the wrong action restated (post hoc).
- **What-if claims** ("lowering X would lower this customer's risk"). Overall, 97 of qwen3's 200 claims held, and 70
  of lfm3's 185. On features that raise risk, 87 of 118 held for qwen3 and 67 of 105 for lfm3. A one-line rule with
  no language model, which says "lower it" for each such feature, held 94 of 125 times.
  - **qwen3** did about as well as the rule. Paired by customer, its share of claims that held was 1.3 percentage
    points lower: −1.3 points [−7.0, +4.5] (post hoc). 96 of qwen3's 118 claims were the rule's own
    (post hoc).
  - **lfm3** did worse: −10.1 points [−19.6, −0.7], or −17.6 [−27.7, −6.8] with the spelling mapped (post hoc). The
    gap widens because all of lfm3's "Complaints" claims say to raise complaints, so none of them holds.
  - **A second rule** moves each such feature toward its training median. It held 116 of 124 times, but it uses
    figures the models never saw.
- **Low-risk customers.** For 21 of the 53 low-risk customers, no one-step change to a listed feature lowers the
  churn model's risk, so every what-if claim for them fails (post hoc). On first tries, both models always gave two
  what-if changes, the most the prompt allowed (post hoc).

So the models' what-if claims did no better than a one-line rule. Suppose model text is shown only when the checker
finds nothing wrong or unverifiable, after up to two retries. Then the plain template is shown instead for 73 of 100
customers with qwen3 and 82 of 100 with lfm3. Among low-risk customers it is shown for 52 of 53 with either model
(post hoc). For 51 of those 53 customers with qwen3, and 52 with lfm3, the first try had failed on a what-if claim,
which the agent never sees (post hoc). The checker blocks only what it can detect. It does not read reasons, units
or rank words, and 2 of the 18 lfm3 answers it would let through add units the table does not give ("13 days",
"seconds of use per day"; post hoc).

## Limits

- **Sample:** one dataset, one churn model and 100 customers, half of whom churned. The data's own churn rate is 16%,
  so a sample at that rate would hold more low-risk customers.
- **What the models saw:** only the table, not the churn model. Matching the blind rule may be close to the best
  they could do with that.
- **The what-if test** moves one feature by one training standard deviation, and by at least 1 for whole-number
  features. A two-valued feature switches value, and moves stop at the training range. Other moves could behave
  differently.
- **The checker** reads only what it can parse.
  - **Main audit:** a blind second reader checked it on 40 answers, half drawn from answers the checker had flagged.
    Answer by answer, the two disagreed on 1 of the 40. The reader could not judge what-if claims.
  - **Rank-word audit:** a second blind check tested the rank-word rule. Of 15 claims the rule flagged, the reader
    judged 4 correct. Of 15 it passed, the reader judged none wrong (post hoc). None of the 4 was on a first try,
    and all six first-try flags were confirmed wrong, so the 19 and 7 above stand.
  - **Who checked:** both readers were language models, not people, and so were the reviews cited in `PROTOCOL.md`
    §12.
- **Pre-registration:** `PROTOCOL.md` fixed the registered measures before any call on the 100 measured customers. A
  pilot on 25 other customers came first and shaped the checker and the prompt. Later changes are dated in its §12.
  The commit ids it cites are from the private working history, so the order of those steps cannot be checked from
  this repository.
- **Not a benchmark:** no timing claims are made, because other jobs shared the CPU during the run.
- **Platform:** the figures that depend on the churn model have been reproduced exactly only on macOS on Apple
  silicon (see below).

## Rerun it

**Reproduce the figures from the stored outputs.** No model call is needed. Work in a git clone, because the last
step compares against the committed files. You need Python 3.13. On macOS, LightGBM also needs OpenMP:
`brew install libomp`.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r env/requirements.lock
.venv/bin/python -I test_checker.py && .venv/bin/python -I test_rankwords.py
.venv/bin/python -I report.py > /dev/null && .venv/bin/python -I posthoc.py > /dev/null
.venv/bin/python -I audit_compare.py > /dev/null && .venv/bin/python -I audit_rankwords_compare.py > /dev/null
.venv/bin/python -I verify.py
git diff --exit-code results audit
```

`verify.py` refits the churn model and checks that every stored table equals the recomputed one. It also checks the
README figures it lists against the JSON files in `results/` and `audit/`.

**Platform.** The steps that refit the churn model are `report.py`, `posthoc.py` and the table check in `verify.py`.
They reproduce exactly on macOS on Apple silicon, where the figures were made. LightGBM's fit differs on Linux: in one
CI run on Ubuntu, 1,480 of the 1,600 stored tables differed from the refit. So CI runs those steps on macOS only. The
checker's tests and both audit comparisons pass on Linux too.

**Collect new outputs.** As written, this runs on macOS only, because it checks for AC power with `pmset`. You need
[Ollama](https://ollama.com) (the run used 0.40.17) with `qwen3:4b-instruct` and `lfm3:1.7b-qad-q4_0`. Move
`results/calls/` aside first: the run skips every call already stored there. Then run
`bash run_all.sh HH:MM > results/run_all.log 2>&1`. New outputs can differ from the stored ones.

## What is where

| Path | What |
|---|---|
| `PROTOCOL.md` | Questions, measures and run rules, fixed before the measured calls; dated changes in §12 |
| `results/report.json` | The registered measures, recomputed from the raw outputs |
| `results/posthoc.json` | Rows added after the run, each marked post hoc |
| `results/calls/` | All 1,600 raw outputs: 4 conditions × 2 models |
| `check.py`, `rankwords.py` | The checker and the separate rank-word rule |
| `audit/` | Both blind checks: packets, keys, labels and comparisons |
| `DIFFERENCES.md` | How this tree differs from the one that ran |

## Data and licences

- **Code:** Apache 2.0 (`LICENSE`).
- **Data:** the Iranian Churn dataset, UCI Machine Learning Repository, CC BY 4.0 (`NOTICE`, `data/SOURCE.md`).
- **Models**, which are not included:
  - qwen3 4B is under Apache 2.0;
  - lfm3 1.7B is under the LFM Open License v1.0, under which commercial use is licensed only for entities below $10M
    in annual revenue.
