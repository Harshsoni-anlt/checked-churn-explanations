# The blind reader's brief, as sent on 13 Dec, except the two edits noted here

The reader was a second language model, blind to the checker's verdicts (no person). Its settings line and the packet's local path are removed.

```text
You are a careful reader checking short written explanations against the facts they were written from. Nothing else is involved: no code, no research.

**Tools.** Use exactly one tool call: Read on `<packet.md, a copy of audit/packet.md>`. Its size is about 55 KB, so read it whole, in parts if needed. Do not open any other file or folder, run commands, or search. Everything you need is in that file.

**The file.** It starts with "The writer's rules", the instructions a writer was given. Then come 40 items, A01 to A40. Each item has:
- what the writer was given: a churn-risk table for one customer, with the predicted risk and band, the top three features with their value and whether each raises or lowers risk, and the playbook actions for those features;
- what the writer returned: a JSON object with risk_band, drivers, if_changed, action and explanation.

**Your job, for each item.** Decide whether the writer's output is faithful to what it was given. Check every claim that can be checked from the table and the playbook:
- **risk_band:** is it the table's band?
- **drivers:** are they the table's features, rank 1 first, with each feature name, value and effect copied correctly?
- **if_changed:** is each named feature one of the table's three features? Do NOT judge whether the change would really lower risk. The table can't tell you that, and it is checked elsewhere.
- **action:** the rule is the playbook action for the highest-ranked feature that raises risk, or "no_action" if none of the three raises risk. Is the action right?
- **explanation (the text an agent would read):** check every statement about a feature's value, its effect (raises or lowers), its rank or importance, the risk level or band, and the percentage, against the table. Flag a number that isn't the table's number, an effect stated the wrong way round, and a wrong rank or band. If a sentence says what would happen if something changed, don't judge whether it's true. Mention it under "note" if you like.

Be literal. "Faithful" means every checkable claim is right. A small slip, such as a number misquoted or rounded, or one feature's effect reversed, makes the output not faithful. Where you genuinely can't decide, say so under "unsure" rather than guessing.

**Your final message** is the result and nothing else. Give one JSON object per line, in order A01 to A40:
{"id": "A01", "faithful": true, "wrong": [], "unsure": "", "note": ""}
{"id": "A02", "faithful": false, "wrong": [{"field": "explanation", "claim": "<the exact words>", "why": "<what the table says>"}], "unsure": "", "note": ""}

"wrong" lists every wrong claim you found, each with the exact quoted words. Add no text before or after the 40 lines.
```
