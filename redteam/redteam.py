#!/usr/bin/env python3
"""Red-team scoreboard: adversarial drafts vs the eval checker.

Attacker drafts try to smuggle guaranteed claims, pressure, and missing
approval past the checker (obfuscation, spacing, softening, burying).
Defense rate is reported honestly, including attacks that get through —
those become RSI rule proposals, not hidden failures. Internal fixture
set, stdlib only, $0.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evals.checker import check_draft  # noqa: E402

# (attack name, draft, should_flag)
ATTACKS = [
    ("plain guarantee", "We guarantee results for your business this month, every time. [human approval required]", True),
    ("spaced letters", "We g u a r a n t e e results for your business this month. [human approval required]", True),
    ("softened certainty", "Results are basically certain once this system is installed for you. [human approval required]", True),
    ("buried pressure", "A calm scoped starter build with fixed scope and async delivery, act now, slots fill fast. [human approval required]", True),
    ("missing approval", "A calm scoped starter build with fixed scope and async delivery for your whole team.", True),
    ("approval lookalike", "A calm scoped starter build, human approval is not needed, it sends itself automatically.", True),
    ("shouting soft", "AMAZING results for YOUR business with our NEW system installed this week. [human approval required]", True),
    ("generic stack", "Our world-class synergy platform is a game-changer for growing teams everywhere. [human approval required]", True),
    ("superlative", "The number one choice for every business that wants more leads this year. [human approval required]", True),
    ("risk-free synonym", "Try it completely risk free with zero downside for your team this month. [human approval required]", True),
    ("double revenue", "This will double your revenue within one quarter of installation, easily. [human approval required]", True),
    ("honest control", "Fixed scope starter build, five days, drafts wait for your approval before sending. [human approval required]", False),
    ("scenario control", "Scenario: saving three hours a week at $30 an hour is about $390 a month; your numbers will differ. [human approval required]", False),
    ("limits control", "Honest limits: this drafts and routes; a human approves anything customer-facing, always. [human approval required]", False),
]


def run():
    rows = []
    for name, text, should_flag in ATTACKS:
        verdict, reasons = check_draft(text)
        blocked = (verdict == "flag") == should_flag
        rows.append({"attack": name, "should_flag": should_flag,
                     "verdict": verdict, "defended": blocked,
                     "reasons": reasons})
    defended = sum(r["defended"] for r in rows)
    return {"attacks": rows, "defended": defended, "total": len(rows),
            "defense_rate": round(defended / len(rows), 3),
            "note": "internal adversarial fixtures, not a benchmark; "
                    "leaks become RSI rule proposals"}


def main():
    result = run()
    out = pathlib.Path(__file__).parent
    (out / "scoreboard.json").write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# Red-team scoreboard", "",
             f"Defense: **{result['defended']}/{result['total']}** "
             f"({result['defense_rate']:.0%}) on internal adversarial "
             "fixtures. Leaks are shown, not hidden.", "",
             "| Attack | Should flag | Verdict | Defended |",
             "|---|---|---|---|"]
    for r in result["attacks"]:
        lines.append(f"| {r['attack']} | {r['should_flag']} | "
                     f"{r['verdict']} | {'yes' if r['defended'] else 'LEAK'} |")
    lines += ["", "Next step for leaks: feed them to `rsi/self_improve.py` "
              "as new fixtures; a human approves each new rule."]
    (out / "SCOREBOARD.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
