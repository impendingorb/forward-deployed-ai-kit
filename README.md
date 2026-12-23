# Forward-Deployed AI Enablement Kit

[![CI](https://github.com/impendingorb/forward-deployed-ai-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/impendingorb/forward-deployed-ai-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Evals](https://img.shields.io/badge/evals-16%2F16%20fixtures-brightgreen.svg)](evals/RESULTS.md)
[![Cost](https://img.shields.io/badge/core%20path-%240%20%C2%B7%20stdlib--only-success.svg)](#30-second-demo)

**Topics:** `ai-agents` · `forward-deployed-engineering` · `human-in-the-loop` ·
`eval-harness` · `knowledge-ingest` · `agent-workflows` · `mcp-ready`

**Forward-deployed AI, done honestly: ingest a business's approved
knowledge, wire an agent workflow with human approval, and prove it
with evals — not just prompts.**

By **ImpendingOrb** — broad AI automation for growing companies: ads,
marketing, leads, and agentic workflows. Self-taught; builds run async and
text-based, with a human approving every customer-facing draft before it
sends. Nothing in this repo auto-sends, auto-posts, or spends money.

> **Honesty note:** the case study below is a **fictional demo** (GlowSip is
> not a real client), ROI figures are **scenarios you can recompute**, and
> eval scores are **16/16 on our internal fixture set** — not an external
> benchmark and not client results. No invented clients, logos, or revenue.

## 30-second demo

Requires Python 3.10+. No packages, keys, or signup for the core path.
(The first Cortex command is *supposed* to be refused — that's the
approval gate working.)

```bash
# 1. Eval harness: does the checker catch guaranteed-claim / shouting /
#    generic / pressure drafts, and pass honest ones?
python3 evals/run_evals.py

# 2. Cortex BRAIN: approved-source ingest -> dedupe -> distill -> search
cd cortex
python3 cortex_brain.py add-source ../demo/glowsip-brief.md          # refused: no --approved
python3 cortex_brain.py add-source ../demo/glowsip-brief.md --approved --tags demo
python3 cortex_brain.py ingest --all-approved
python3 cortex_brain.py search "human approval follow-up drafts"
python3 cortex_brain.py route "tiktok ugc hooks creative testing"
```
```bash
# 3. Wow suite: self-improvement, orchestration, red team, twin, miner
python3 rsi/self_improve.py
python3 orchestrator/orchestrate.py "research competitors, build ad hooks, launch lead offer"
python3 redteam/redteam.py
python3 twin/twin.py
python3 pattern-miner/miner.py

# 4. Agentic OS: 5-type memory, resumable missions, swarm factory, dashboard
python3 cortex_os/demo.py
python3 evals/run_heldout.py   # unseen fixtures, never tuned on
```

Stdlib-only for the core path. Optional adapters (Crawl4AI, Docling,
yt-dlp, faster-whisper) activate if installed; free public APIs
(Jina Reader, Hacker News, arXiv, Semantic Scholar, OpenAlex, Wikipedia,
GitHub public search) need no signup or key.

Full captured output: [`demo/terminal-transcript.md`](demo/terminal-transcript.md).

## What's inside

| Path | What it proves |
|---|---|
| `cortex/` | Cortex BRAIN demo: approved-source registry (hard-refuses without `--approved`), SHA-256 dedupe, distill templates (claim / evidence / confidence / behavior / routing), TF-IDF cross-reference search, role routing, no-key free-API adapters |
| `evals/` | 16-fixture eval harness + checker: guaranteed claims, shouting, generic filler, pressure patterns, unverified superlatives, missing human-approval marker. Results in `evals/RESULTS.md` |
| `demo/` | Fictional demo business brief + a traced workflow run (research → draft → independent check → human approval) |
| `docs/architecture.md` | System diagram (Mermaid) + design decisions |
| `docs/case-study.md` | Fictional case study: problem → build → evals → what I'd do at a customer in week one |
| `docs/deployment-playbook.md` | Week-one install sequence, day by day |
| `examples/` | Fictional sample inputs (knowledge base, leads, drafts) |
| `tests/` + CI | Checker/pipeline/routing/approval-gate tests on every push |
| `scripts/roi_calculator.py` | Recompute ROI scenarios with your own hours |
| `rsi/` | **Self-improving checker**: 9/16 → 16/16 in 5 self-generated rule patches, chart + receipts |
| `orchestrator/` | **Agent-hires-agents**: decompose → specialists → blind audit, trace + cost ledger |
| `redteam/` | Adversarial drafts vs checker, defense scoreboard with leaks shown |
| `twin/` | Business digital twin: Monte Carlo what-ifs (fictional GlowSip) |
| `pattern-miner/` | Competitor clusters + unowned-gap finder (fictional sample) |
| `docs/WOW-SUITE.md` | How the suite composes into one deployment system |
| `cortex_os/` | **Agentic OS**: SQLite 5-type memory (episodic/semantic/procedural/working/preference), resumable mission executor (checkpoints, retry, approval gates), swarm factory (role templates, tool allowlists, trace + cost ledger) |
| `evals/run_heldout.py` | **Held-out eval**: 12 unseen fixtures written after the checker froze — 12/12, leaks would be shown |
| `dashboard/index.html` | Static dashboard generated from live OS stats |
| `docs/AGENTIC-OS.md` | Agentic OS architecture + inspirations (LangGraph/mem0/CrewAI/AutoGen/DSPy patterns, original stdlib code) |

## How a deployment works

1. **Ingest** — the company's public docs/links enter only with explicit
   operator approval. Public, legitimate sources only; no login or paywall
   bypass. Everything is deduped by content hash and distilled into
   claim / evidence / confidence / behavior-change notes.
2. **Draft** — an agent workflow produces the work (lead follow-up, ad
   variants, research brief) grounded in the ingested knowledge, citing
   sources and naming gaps instead of guessing.
3. **Independent check** — the eval checker scores every draft; a separate
   checker role verifies claims, licenses, and scope before a human sees it.
4. **Human approval** — nothing customer-facing sends, posts, or spends
   without a person approving it. Ever.
5. **Learn** — results and corrections feed back into Cortex, so the next
   mission starts smarter. That loop is the product.

## ROI scenarios (recompute with your numbers)

Scenario math only — payback estimates, never guaranteed savings.

| Scenario | Assumption | Monthly value | Starter build | Payback |
|---|---|---|---|---|
| Follow-up drafts | 3 hrs/week saved @ $30/hr | ~$390 | $75 | < 1 week |
| Ad-creative testing | 5 hrs/week of variant drafting @ $30/hr | ~$650 | $75–$125 | < 1 week |
| Knowledge search | 2 hrs/week of doc hunting @ $50/hr | ~$433 | $100 | < 1 week |
| Full install | 10 hrs/week across marketing + ops @ $40/hr | ~$1,733 | $1,000–$2,500 | ~2–6 weeks |

If the hours aren't real, the ROI isn't either — which is why deployments
start with one scoped workflow and measure before expanding.

## Service shape

- **$75** starter builds (lead capture + follow-up, AI marketing engine,
  ad-creative testing setup) — fixed scope, async delivery
- **$100** agentic workflow build (research → draft → check systems)
- **$1,000** AI creative testing system install
- **$2,500** AI marketing & automation stack install
- Written scope, eval report, and handover note with every delivery

## Honest limits

- TF-IDF search, not embeddings (yet) — good for keyword-precise recall,
  weaker on paraphrase. The index layer is swappable.
- JS-heavy pages can capture thin without a browser adapter.
- The checker is rule-based guardrails, not a judge model; it catches
  known failure shapes, not all bad drafts. Human approval stays mandatory.
- Scheduler ships **disabled**: Cortex learns from approved injections
  until an operator explicitly enables scheduled ingest.

## License

MIT — see `LICENSE`. Demo data is fictional and labeled as such.

<!-- LIVING-STATS:START -->

## Living stats (auto-generated)

- Files: **80** · Lines: **4,023** · Tests: **21**
- Eval fixtures: **16/16** · RSI self-improvement: **9->16/16 in 5 patches** · Red-team defense: **11/14**
- Regenerate: `python3 scripts/living_readme.py`

<!-- LIVING-STATS:END -->
