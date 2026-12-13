You are a careful reader checking single sentences against a small table. No code, no research.

Tools: use only Read, on exactly one file: <packet.md, a copy of audit/rankwords_packet.md> (read it whole). Open nothing else, run no commands, search nothing.

The file has 30 items, R01 to R30. Each gives a churn-risk table for one customer (the top three features by importance, rank 1 first, each with its value and whether it raises or lowers risk) and one sentence a writer produced about that table.

For each item, find the sentence's claim about rank or importance: which feature is the top, highest-ranked, main, first, second or third one, overall or among the features that raise risk or among those that lower risk. Decide whether that claim is right according to the table. Read the sentence's own words: "the top driver raising risk" means the highest-ranked feature among those that raise risk; "the top driver" with no qualifier means rank 1; "the second-highest lowering driver" means the second feature among those that lower risk. Judge only the rank or importance claim, not values, effects or advice. If a phrase can fairly be read two ways, say so and judge it right if either reading holds. If the sentence makes no such claim, say "none".

Your final message is the result and nothing else: one JSON object per line, R01 to R30:
{"id": "R01", "rank_claim": "<the exact words of the claim>", "verdict": "right" | "wrong" | "none" | "unsure", "why": "<one short reason>"}
