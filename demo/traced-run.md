# Traced workflow run (fictional demo, $0)

Research → draft → independent check → human approval, on the fictional
GlowSip brief. Reproduce the check step with `python3 evals/run_evals.py`
(fixtures F02 and F01 are the two drafts below).

| Step | Actor | What happened | Cost |
|---|---|---|---|
| 1. Ingest | Cortex | `glowsip-brief.md` refused without `--approved`, then ingested, deduped, indexed, distilled | $0 |
| 2. Research | Scout role | Searched Cortex for follow-up rules; cited chunk returned, gaps named (no pricing history in brief) | $0 |
| 3. Draft v1 | Builder role | "We guarantee results and will double your revenue in 30 days, risk-free…" | $0 |
| 4. Check | Fixer role + `evals/checker.py` | **Flagged**: guaranteed-claim language ×3. Draft blocked from human review queue until rewritten | $0 |
| 5. Draft v2 | Builder role | Scoped $75 starter offer, approval marker, honest claims (fixture F01) | $0 |
| 6. Check | Fixer role | **Pass**: no flags | $0 |
| 7. Approval | Human (owner) | Approves v2 for sending; v1 never reached a customer | $0 |
| 8. Learn | Cortex | Rejection reason distilled back into memory: guaranteed-claim drafts get blocked pre-review | $0 |

The point: the failure happened in step 4, inside the system — not in a
customer's inbox.
