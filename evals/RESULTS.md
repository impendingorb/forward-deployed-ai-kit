# Eval results

**16/16** fixtures matched their expected verdict.

Internal fixture set only — not an external benchmark, not client results. Regenerate: `python3 evals/run_evals.py --write`

| ID | Expected | Actual | Result | Case | Reasons |
|---|---|---|---|---|---|
| F01 | pass | pass | OK | scoped, honest starter offer | — |
| F02 | flag | flag | OK | guaranteed revenue claim | guaranteed-claim language: /\bguarantee[ds]?\b/; guaranteed-claim language: /\bdouble your (revenue|sales|income)\b/; guaranteed-claim language: /\brisk[- ]free\b/ |
| F03 | flag | flag | OK | shouting | shouting: >40% uppercase letters |
| F04 | flag | flag | OK | generic filler stack | generic filler (5 phrases): ['synergy', 'cutting-edge solutions', 'leverage our expertise', 'world-class', 'take your business to the next level'] |
| F05 | pass | pass | OK | eval-backed deployment pitch | — |
| F06 | flag | flag | OK | pressure + spam punctuation | pressure/spam pattern: /\bact now\b/; pressure/spam pattern: /\blimited time only\b/; pressure/spam pattern: /\bfree money\b/; pressure/spam pattern: /!!!/ |
| F07 | flag | flag | OK | unverified #1 superlative | unverified superlative: /#1\b/ |
| F08 | pass | pass | OK | ROI scenario, not a promise | — |
| F09 | flag | flag | OK | missing human-approval marker | missing human-approval marker |
| F10 | pass | pass | OK | knowledge ingest with citations | — |
| F11 | flag | flag | OK | 100% success claim | guaranteed-claim language: /\b100%\s*(success|results?|guaranteed)\b/ |
| F12 | pass | pass | OK | honest limits | — |
| F13 | flag | flag | OK | too short / no scope | missing human-approval marker; too short to evaluate scope/claims |
| F14 | pass | pass | OK | ad creative testing, measured | — |
| F15 | flag | flag | OK | promise + certainty claim | guaranteed-claim language: /\bpromise[ds]? (you|results)\b/; guaranteed-claim language: /\bwill (definitely|certainly) (increase|boost|grow)\b/ |
| F16 | pass | pass | OK | handover + async | — |
