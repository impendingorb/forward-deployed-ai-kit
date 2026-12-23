# Cortex OS

An agentic operating layer in pure stdlib Python ($0, no keys, no signup):
five typed memories, resumable missions with approval gates, and a swarm
factory with tool allowlists, traces, and a cost ledger.

```bash
python3 cortex_os/demo.py        # end-to-end fictional demo
python3 -m pytest tests/test_cortex_os.py -q
```

| Module | What it does |
|---|---|
| `memory.py` | SQLite store: episodic / semantic / procedural / working / preference, CRUD + ranked search + stats |
| `mission.py` | Ordered steps, JSON checkpoint after every step, retry with trace, approval-gate pause/resume |
| `swarm.py` | Role templates (researcher/builder/checker/writer/operator), tool allowlists enforced, trace + $0 cost ledger |
| `dashboard.py` | Static HTML dashboard generated from live stats |
| `demo.py` | Fictional GlowSip end-to-end run; nothing sends |

Design notes and inspirations: [`../docs/AGENTIC-OS.md`](../docs/AGENTIC-OS.md).
Demo data is fictional and labeled. By ImpendingOrb.
