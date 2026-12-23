# Week-one deployment playbook

How a forward-deployed install runs, day by day. Written scope first;
nothing customer-facing sends without human approval at any step.

## Day 0 — Scope (async, text)
- One workflow only. Written scope, fixed price, success measure agreed.
- Operator approves the exact knowledge sources to ingest.

## Day 1 — Ingest
- Approved public docs/links enter Cortex: dedupe by hash, distill into
  claim / evidence / confidence / behavior notes.
- Gaps are named, not guessed over.

## Day 2 — Draft workflow
- Research -> draft -> independent check pipeline wired for the one workflow.
- Eval fixtures written from the business's own rules (claims, tone, scope).

## Day 3 — Evals + dry run
- Harness runs on sample inputs (fictional until real data is approved).
- Checker failures become new fixtures, not silent fixes.

## Day 4 — Human approval loop
- Owner reviews drafts in one queue; approve / edit / reject.
- Corrections feed back into Cortex distill notes.

## Day 5 — Handover
- Eval report, runbook, and ROI scenario recomputed with real hours.
- Expand only if the measured hours are real.

## Guardrails (every day)
- No auto-send, auto-post, or auto-spend. Ever.
- Public, legitimate sources only; no login/paywall bypass.
- $0 core path; any paid tool is the owner's explicit choice.
