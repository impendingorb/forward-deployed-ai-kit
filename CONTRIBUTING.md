# Contributing

Thanks for looking. This repo is a working demo of a forward-deployed AI
workflow: approved-source ingest, human-approved drafts, eval-checked output.
Contributions that keep that shape are welcome.

## Ground rules

- **Human approval stays.** No change may add auto-send, auto-post, or
  auto-spend behavior. Drafts wait for a person, always.
- **Approved sources only.** Ingest paths must keep the `--approved` gate.
  Public, legitimate sources only; no login or paywall bypass.
- **Honest claims.** Demo data is fictional and labeled. No invented
  clients, results, logos, or guaranteed outcomes in docs or fixtures.
- **$0 core path.** The core demo runs on the Python standard library.
  Optional adapters may activate if installed, but must not become required.
- **No secrets, no personal data.** Never commit keys, tokens, emails, or
  ingested private data. `.gitignore` already excludes runtime state.

## Dev loop

```bash
python3 evals/run_evals.py        # 16/16 fixtures must pass
python3 -m pytest tests/ -q       # unit tests (if pytest installed)
cd cortex && python3 cortex_brain.py route "tiktok ugc hooks"
```

## Pull requests

- One scoped change per PR; describe what it proves.
- New checker rules need a fixture that fails before and passes after.
- Update `CHANGELOG.md` under Unreleased.

## Issues

Use the templates: bug report, feature request, or eval-fixture proposal.
