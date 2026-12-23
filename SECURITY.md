# Security policy

## Scope
This is a demo kit. The core path is Python stdlib, $0, and offline except
for explicitly approved public-source fetches and no-key public APIs.

## Guardrails by design
- **Approval gate:** sources enter the registry only with `--approved`.
- **No credential use:** no login, paywall bypass, or rate-limit evasion.
- **No auto-send/post/spend:** drafts wait for human approval.
- **No secrets in repo:** runtime state (`cortex/data/`, `distill/`,
  `*.jsonl`) is gitignored; ingested knowledge never ships publicly.
- **Fictional demo data:** examples are invented and labeled.

## Reporting
Open a GitHub issue for demo-code concerns. Do not include secrets,
personal data, or private business data in issues. If a secret is ever
committed, treat it as compromised and rotate it immediately.
