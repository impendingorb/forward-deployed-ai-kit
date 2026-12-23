# Case study — GlowSip (fictional demo)

> **GlowSip is a fictional business invented for this demo.** It is not a
> client, and nothing below is a client result. The point is to show the
> deployment shape end to end with runnable code.

## Problem

GlowSip (fictional sparkling-water brand) gets leads from ads and a contact
form, but follow-up is manual and inconsistent. The owner wants AI help
without AI sending anything unsupervised, and without a monthly SaaS bill
before revenue justifies one.

## Build (one scoped workflow)

1. **Ingest** — GlowSip's brief (`demo/glowsip-brief.md`) enters Cortex
   only after explicit approval. The registry refuses it without
   `--approved`; try it.
2. **Index + distill** — content is chunked, hash-deduped, and distilled
   into claim / evidence / confidence / behavior-change notes, routed to
   the role that acts on it.
3. **Draft** — follow-up drafts are generated from the brief's rules:
   fixed scope, honest claims, approval marker on every draft.
4. **Independent check** — `evals/checker.py` scores each draft. In the
   traced run (`demo/traced-run.md`) it flags a guaranteed-claim draft,
   which gets rewritten before a human ever sees it.
5. **Human approval** — the owner approves, edits, or rejects. Nothing
   sends on its own.

## Eval results

16/16 fixtures matched their expected verdict on our internal fixture set
(`evals/RESULTS.md`): guaranteed claims, shouting, generic filler,
pressure patterns, unverified superlatives, and missing approval markers
are flagged; scoped, honest, scenario-labeled drafts pass. Internal
fixtures only — not an external benchmark.

## ROI scenario

If follow-up drafting saves 3 hours/week at $30/hr, that is ~$390/month
of time against a $75 starter build — payback inside a week *if the hours
are real*. We measure the baseline first; if the math doesn't hold, we
don't expand scope. Scenario, not a guarantee.

## What I'd do at a real customer in week one

- Day 1: pick one workflow with a measurable baseline; agree written scope.
- Day 2: ingest approved docs/links; distill; show cited search working.
- Day 3: wire draft → check → approval; run the eval set on their drafts.
- Day 4: owner reviews real drafts; tune claims/scope from rejections.
- Day 5: handover note + eval report; decide expand, hold, or kill —
  based on measured hours, not vibes.

## Honest limits

TF-IDF recall, rule-based checker, JS-heavy pages may capture thin,
scheduler disabled until approved. Human approval is mandatory throughout.
