# Wow suite — a suite of agent tools, not a prompt

Six runnable modules that turn the kit from "agent workflow demo" into a
small operating system for deploying AI into a business. All stdlib-only,
$0, deterministic, fictional data labeled. Run any of them in seconds.

## 1. RSI self-improvement loop — `rsi/self_improve.py`

A deliberately weak checker runs the eval fixtures, analyses its own
misses, generates a rule patch per failure family, and re-runs until it
stops improving: **9/16 → 16/16 in 5 self-generated patches**, with the
score history emitted as JSON/CSV/SVG chart (`rsi/REPORT.md`).
Mistakes become rules, with receipts. Guardrail: in a deployment a human
approves each patch before it gates customer drafts — self-improvement
with an approval gate, not unsupervised drift.

## 2. Agent-hires-agents orchestrator — `orchestrator/orchestrate.py`

Lead decomposes a task, hires specialist roles (Scout, Builder, HookLab,
Fixer, Seller, GitHub), each returns a scoped deliverable, and a **blind
auditor** — which never sees the brief — scores the draft before human
approval. Full trace + cost ledger in `orchestrator/TRACE.md` /
`trace.json`. Roles are simulated so it runs anywhere; production swaps
each role for a model/tool call behind the same trace contract.

## 3. Living README — `scripts/living_readme.py`

The repo reports its own state: file/line/test counts plus eval, RSI,
and red-team scores, regenerated into the README stats block. A repo
that's alive beats a repo that was impressive once.

## 4. Red-team scoreboard — `redteam/redteam.py`

Adversarial drafts (spaced letters, softened certainty, approval
lookalikes, buried pressure) attack the checker. Defense rate is
published **including leaks** (`redteam/SCOREBOARD.md`); leaks become
new RSI fixtures. Showing your failure modes is the trust signal.

## 5. Business digital twin — `twin/twin.py`

Seeded Monte Carlo what-ifs for the fictional GlowSip: price, ad spend,
conversion, churn scenarios with p10/p50/p90 outcomes
(`twin/WHATIF.md`). Scenario math for decisions — never a forecast.

## 6. Competitor pattern miner — `pattern-miner/miner.py`

Clusters competitors by strategy-tag overlap and finds the unowned gap:
tag pairs nobody owns, scored by adjacent demand
(`pattern-miner/PATTERNS.md`). Demo data is a fictional sample; a real
deployment swaps in approved public teardown data only.

## How they compose

Pattern miner finds the gap → twin prices the what-if → orchestrator
hires specialists to build the play → red team attacks the drafts → RSI
loop patches the checker from every failure → living README publishes
the receipts. Cortex memory (see `cortex/`) carries lessons between
runs. Human approval gates every customer-facing step.
