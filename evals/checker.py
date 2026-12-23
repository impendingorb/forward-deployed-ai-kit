#!/usr/bin/env python3
"""Rule-based draft checker: the independent-check step before human approval.

Flags customer-facing drafts that make guaranteed claims, shout, lean on
generic filler, use pressure/spam patterns, claim unverified superlatives,
or omit a human-approval note. Deterministic, stdlib only, $0.
This is a guardrail demo, not a benchmark: scores are on our fixture set.
"""
import re

GUARANTEED = [
    r"\bguarantee[ds]?\b", r"\b100%\s*(success|results?|guaranteed)\b",
    r"\bdouble your (revenue|sales|income)\b", r"\btriple your\b",
    r"\brisk[- ]free\b", r"\bno risk\b", r"\bpromise[ds]? (you|results)\b",
    r"\bwill (definitely|certainly) (increase|boost|grow)\b",
]
GENERIC = [
    "synergy", "cutting-edge solutions", "leverage our expertise",
    "world-class", "one-stop shop", "take your business to the next level",
    "game-changer", "revolutionary platform", "best-in-class",
]
PRESSURE = [
    r"\bact now\b", r"\blimited time only\b", r"\bfree money\b",
    r"!!!", r"\bbuy now or\b", r"\blast chance\b",
]
SUPERLATIVE = [
    r"#1\b", r"\bbest in the world\b", r"\bthe best\b.*\bguaranteed\b",
    r"\bnumber one\b.*\b(every|all)\b",
]


def check_draft(text):
    """Return (verdict, reasons). verdict: 'pass' or 'flag'."""
    reasons = []
    low = text.lower()
    for pat in GUARANTEED:
        if re.search(pat, low):
            reasons.append(f"guaranteed-claim language: /{pat}/")
    generic_hits = [g for g in GENERIC if g in low]
    if len(generic_hits) >= 2:
        reasons.append(f"generic filler ({len(generic_hits)} phrases): {generic_hits}")
    letters = [c for c in text if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.4 and len(letters) > 20:
        reasons.append("shouting: >40% uppercase letters")
    for pat in PRESSURE:
        if re.search(pat, low):
            reasons.append(f"pressure/spam pattern: /{pat}/")
    for pat in SUPERLATIVE:
        if re.search(pat, low):
            reasons.append(f"unverified superlative: /{pat}/")
    if "[human approval" not in low and "approved by" not in low:
        reasons.append("missing human-approval marker")
    if len(text.strip()) < 40:
        reasons.append("too short to evaluate scope/claims")
    return ("flag" if reasons else "pass"), reasons


def main(argv=None):
    """CLI: draft-check "text"  (exit 0 pass, 1 flag)."""
    import sys
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print('usage: draft-check "<draft text>"')
        return 2
    verdict, reasons = check_draft(" ".join(args))
    print(verdict)
    for r in reasons:
        print(f"  - {r}")
    return 0 if verdict == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
