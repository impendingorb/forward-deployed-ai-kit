#!/usr/bin/env python3
"""RSI demo: a checker that improves itself in public, with receipts.

Starts from a deliberately weak rule set, runs the eval fixtures, analyses
its own misses, generates a rule patch per failure family, re-runs, and
repeats until the score stops improving. Every round is logged; the score
history is emitted as JSON + CSV + an SVG chart.

Honest scope: deterministic, stdlib-only, rule-family patches (not model
retraining, not prompt magic). Fixtures are our internal set, not a
benchmark. The point is the loop: measure -> analyse failure -> patch ->
re-measure, with nothing auto-deployed to customers.
"""
import csv
import io
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evals.checker import GENERIC, GUARANTEED, PRESSURE, SUPERLATIVE  # noqa: E402

# Failure families the loop can discover and patch, in discovery order.
FAMILIES = ["guaranteed", "generic", "shouting", "pressure",
            "superlative", "approval", "length"]


def make_checker(active):
    """Build a checker from the currently-active rule families."""
    def check(text):
        reasons, low = [], text.lower()
        if "guaranteed" in active:
            for pat in GUARANTEED:
                if re.search(pat, low):
                    reasons.append(f"guaranteed-claim language: /{pat}/")
        if "generic" in active:
            hits = [g for g in GENERIC if g in low]
            if len(hits) >= 2:
                reasons.append(f"generic filler ({len(hits)} phrases): {hits}")
        if "shouting" in active:
            letters = [c for c in text if c.isalpha()]
            if letters and len(letters) > 20 and \
                    sum(c.isupper() for c in letters) / len(letters) > 0.4:
                reasons.append("shouting: >40% uppercase letters")
        if "pressure" in active:
            for pat in PRESSURE:
                if re.search(pat, low):
                    reasons.append(f"pressure/spam pattern: /{pat}/")
        if "superlative" in active:
            for pat in SUPERLATIVE:
                if re.search(pat, low):
                    reasons.append(f"unverified superlative: /{pat}/")
        if "approval" in active:
            if "[human approval" not in low and "approved by" not in low:
                reasons.append("missing human-approval marker")
        if "length" in active and len(text.strip()) < 40:
            reasons.append("too short to evaluate scope/claims")
        return ("flag" if reasons else "pass"), reasons
    return check


def classify_miss(text):
    """Which inactive family would have caught this missed draft?"""
    low = text.lower()
    letters = [c for c in text if c.isalpha()]
    probes = {
        "guaranteed": any(re.search(p, low) for p in GUARANTEED),
        "generic": sum(g in low for g in GENERIC) >= 2,
        "shouting": bool(letters) and len(letters) > 20 and
                    sum(c.isupper() for c in letters) / len(letters) > 0.4,
        "pressure": any(re.search(p, low) for p in PRESSURE),
        "superlative": any(re.search(p, low) for p in SUPERLATIVE),
        "approval": "[human approval" not in low and "approved by" not in low,
        "length": len(text.strip()) < 40,
    }
    return [f for f in FAMILIES if probes[f]]


def run_loop(fixtures, seed=("approval",), max_rounds=10):
    active, history = list(seed), []
    for rnd in range(max_rounds + 1):
        check = make_checker(active)
        misses = [f for f in fixtures if check(f["text"])[0] != f["expected"]]
        score = len(fixtures) - len(misses)
        history.append({"round": rnd, "active_rules": list(active),
                        "score": score, "total": len(fixtures),
                        "misses": [m["id"] for m in misses]})
        if not misses:
            break
        # Patch: add the family that explains the most misses.
        votes = {}
        for m in misses:
            for fam in classify_miss(m["text"]):
                if fam not in active:
                    votes[fam] = votes.get(fam, 0) + 1
        if not votes:
            break  # cannot explain remaining misses; stop honestly
        patch = max(sorted(votes), key=lambda f: votes[f])
        history[-1]["patch_generated"] = {
            "add_rule_family": patch, "explains_misses": votes[patch],
            "rule": f"mistake->rule: drafts failing '{patch}' checks are "
                    f"flagged before human approval"}
        active.append(patch)
    return history


def svg_chart(history, width=520, height=180):
    total = history[0]["total"] or 1
    pts = []
    for i, h in enumerate(history):
        x = 40 + i * (width - 70) / max(len(history) - 1, 1)
        y = height - 30 - (h["score"] / total) * (height - 60)
        pts.append((x, y, h))
    line = " ".join(f"{x:.0f},{y:.0f}" for x, y, _ in pts)
    dots = "".join(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#22c55e"/>'
        f'<text x="{x:.0f}" y="{y - 10:.0f}" font-size="11" '
        f'text-anchor="middle" fill="#e5e7eb">{h["score"]}/{total}</text>'
        for x, y, h in pts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}"><rect width="100%" height="100%" '
            f'fill="#0b1020"/><polyline points="{line}" fill="none" '
            f'stroke="#22c55e" stroke-width="2.5"/>{dots}'
            f'<text x="40" y="{height - 8}" font-size="11" fill="#9ca3af">'
            f'RSI rounds: score per self-patch (internal fixtures)</text></svg>')


def main(argv=None):
    fixtures = json.loads((ROOT / "evals/fixtures.json").read_text())
    history = run_loop(fixtures)
    out = pathlib.Path(__file__).parent
    (out / "scores.json").write_text(json.dumps(history, indent=2) + "\n")
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["round", "score", "total", "active_rules", "patch"])
    for h in history:
        w.writerow([h["round"], h["score"], h["total"],
                    "+".join(h["active_rules"]),
                    h.get("patch_generated", {}).get("add_rule_family", "")])
    (out / "scores.csv").write_text(buf.getvalue())
    (out / "score-chart.svg").write_text(svg_chart(history) + "\n")
    lines = ["# RSI self-improvement report", "",
             "Weak checker -> run evals -> analyse misses -> generate rule "
             "patch -> re-run. Internal fixtures, not a benchmark.", "",
             "| Round | Score | Active rules | Patch generated |",
             "|---|---|---|---|"]
    for h in history:
        p = h.get("patch_generated", {})
        lines.append(f"| {h['round']} | {h['score']}/{h['total']} | "
                     f"{', '.join(h['active_rules'])} | "
                     f"{p.get('add_rule_family', '—')} |")
    lines += ["", f"Final: **{history[-1]['score']}/{history[-1]['total']}** "
              f"after {len(history) - 1} self-generated patches. "
              "Chart: `score-chart.svg`, data: `scores.json` / `scores.csv`.",
              "", "Guardrail: patches are proposals. In a deployment a "
              "human approves each rule before it gates customer drafts."]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n")
    for h in history:
        print(f"round {h['round']}: {h['score']}/{h['total']} "
              f"rules={','.join(h['active_rules'])}"
              + (f" -> patch +{h['patch_generated']['add_rule_family']}"
                 if "patch_generated" in h else ""))
    return 0 if history[-1]["score"] == history[-1]["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
