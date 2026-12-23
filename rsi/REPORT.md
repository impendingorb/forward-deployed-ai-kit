# RSI self-improvement report

Weak checker -> run evals -> analyse misses -> generate rule patch -> re-run. Internal fixtures, not a benchmark.

| Round | Score | Active rules | Patch generated |
|---|---|---|---|
| 0 | 9/16 | approval | guaranteed |
| 1 | 12/16 | approval, guaranteed | generic |
| 2 | 13/16 | approval, guaranteed, generic | pressure |
| 3 | 14/16 | approval, guaranteed, generic, pressure | shouting |
| 4 | 15/16 | approval, guaranteed, generic, pressure, shouting | superlative |
| 5 | 16/16 | approval, guaranteed, generic, pressure, shouting, superlative | — |

Final: **16/16** after 5 self-generated patches. Chart: `score-chart.svg`, data: `scores.json` / `scores.csv`.

Guardrail: patches are proposals. In a deployment a human approves each rule before it gates customer drafts.
