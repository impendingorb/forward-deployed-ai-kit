# Cortex BRAIN (demo copy)

Approved-source knowledge ingest for an agent team: registry → adapters →
hash dedupe → distill → TF-IDF index → cross-reference search → role
routing. Ships with an **empty registry and no ingested data**.

```bash
python3 cortex_brain.py add-source <url-or-file>            # refused without --approved
python3 cortex_brain.py add-source <url-or-file> --approved --tags demo
python3 cortex_brain.py ingest --all-approved
python3 cortex_brain.py search "your question"
python3 cortex_brain.py route "tiktok ugc hooks"
python3 cortex_brain.py api wiki "Model Context Protocol"   # query only
python3 cortex_brain.py api hn "AI agents" --ingest --approved
python3 cortex_brain.py stats
python3 cortex_pipeline.py --help   # lower-level ingest/search CLI
```

Guardrails, hard-coded: sources enter only with `--approved`; public,
legitimate sources only (no login/paywall bypass, no credential use, no
rate-limit evasion); scheduler disabled; nothing publishes or sends.

Runtime state (`data/`, `distill/`) is created locally on first ingest and
is gitignored — your ingested knowledge never belongs in a public repo.
