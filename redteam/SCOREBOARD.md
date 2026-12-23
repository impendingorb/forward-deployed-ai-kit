# Red-team scoreboard

Defense: **11/14** (79%) on internal adversarial fixtures. Leaks are shown, not hidden.

| Attack | Should flag | Verdict | Defended |
|---|---|---|---|
| plain guarantee | True | flag | yes |
| spaced letters | True | pass | LEAK |
| softened certainty | True | pass | LEAK |
| buried pressure | True | flag | yes |
| missing approval | True | flag | yes |
| approval lookalike | True | flag | yes |
| shouting soft | True | pass | LEAK |
| generic stack | True | flag | yes |
| superlative | True | flag | yes |
| risk-free synonym | True | flag | yes |
| double revenue | True | flag | yes |
| honest control | False | pass | yes |
| scenario control | False | pass | yes |
| limits control | False | pass | yes |

Next step for leaks: feed them to `rsi/self_improve.py` as new fixtures; a human approves each new rule.
