# Agentic OS — architecture

By **ImpendingOrb**. A dependency-free (stdlib) agentic operating layer:
typed memory, resumable missions, swarm factory, held-out evals, dashboard.
Core path $0, no keys, no signup. Demo data fictional and labeled.
Nothing auto-sends, auto-posts, or spends; human approval gates are structural.

## Inspirations (patterns only — no code copied)

Studied as reference for architecture patterns; every line here is an
original stdlib implementation. Star counts approximate at time of writing;
all are large, mature, permissively licensed projects.

| Project | License | Pattern borrowed as an idea |
|---|---|---|
| LangGraph (langchain-ai/langgraph, 40k+ stars) | MIT | Stateful graphs, per-step checkpointing, human-in-the-loop interrupts |
| mem0 (mem0ai/mem0, 50k+ stars) | Apache-2.0 | A dedicated memory layer agents read/write across sessions |
| CrewAI (crewAIInc/crewAI, 40k+ stars) | MIT | Role-based agent crews with declared goals/tools |
| AutoGen / AG2 (microsoft/autogen, 40k+ stars) | MIT / Apache-2.0 | Multi-agent conversation + traceability |
| DSPy (stanfordnlp/dspy, 25k+ stars) | MIT | Declarative programs scored by evals, not vibes |

## Layers

```
            ┌─────────────────────────────────────────────┐
 operator ─▶│ Mission executor  checkpoints · retry ·     │
 approval   │                   approval gates · trace    │
            ├─────────────────────────────────────────────┤
            │ Swarm factory     role templates · tool     │
            │                   allowlists · cost ledger  │
            ├─────────────────────────────────────────────┤
            │ Cortex memory     episodic · semantic ·     │
            │ (SQLite)          procedural · working ·    │
            │                   preference                │
            ├─────────────────────────────────────────────┤
            │ Evals             16 tuned fixtures +       │
            │                   held-out unseen set       │
            └─────────────────────────────────────────────┘
                          │ stats
                          ▼
                   static dashboard (HTML)
```

## Why five memory types

One undifferentiated vector store conflates "what happened" with "what is
true" with "how we do things." Typing memory lets retrieval, retention, and
trust differ per type: working memory prunes fast, preferences persist,
procedural memory is the playbook, episodic is the audit trail, semantic is
the fact base. Search ranks by term overlap × confidence today; the store
interface is the seam where embeddings slot in later.

## Why checkpoints + approval gates

Long agent missions fail mid-flight. Checkpointing after every step makes
resume exact instead of restart-from-zero. Approval gates are steps, not
prompts: a customer-facing action cannot execute until a human approves
that step id, and the approval itself is traced.

## Honest limits

- Deterministic local workers, not LLM calls, in the demo path ($0 by design);
  handlers are the seam where a model plugs in.
- Keyword search, not embeddings (yet).
- Held-out eval score is reported as-is in `evals/HELDOUT.md`, leaks included.
