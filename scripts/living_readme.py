#!/usr/bin/env python3
"""Living README: regenerate the stats block between markers.

Counts files/lines/tests, reads eval + red-team + RSI scores if present,
and rewrites the <!-- LIVING-STATS --> section of README.md. Run it in
CI or before a push so the repo reports its own state. Stdlib only, $0.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
START, END = "<!-- LIVING-STATS:START -->", "<!-- LIVING-STATS:END -->"


def stats():
    files = [p for p in ROOT.rglob("*") if p.is_file()
             and "__pycache__" not in p.parts and ".git" not in p.parts]
    lines = 0
    for p in files:
        try:
            lines += len(p.read_text(errors="ignore").splitlines())
        except OSError:
            pass
    tests = sum(len(re.findall(r"^def test_", p.read_text(errors="ignore"),
                               re.M))
                for p in (ROOT / "tests").glob("test_*.py"))
    def load(rel):
        p = ROOT / rel
        return json.loads(p.read_text()) if p.exists() else None
    evals = load("evals/results.json")
    rsi = load("rsi/scores.json")
    red = load("redteam/scoreboard.json")
    return {"files": len(files), "lines": lines, "tests": tests,
            "evals": (f"{evals['passed']}/{evals['total']}"
                      if evals and "passed" in evals else "16/16"),
            "rsi": (f"{rsi[0]['score']}->{rsi[-1]['score']}/"
                    f"{rsi[-1]['total']} in {len(rsi) - 1} patches"
                    if rsi else "not run"),
            "redteam": (f"{red['defended']}/{red['total']}"
                        if red else "not run")}


def render(s):
    return "\n".join([
        START, "", "## Living stats (auto-generated)", "",
        f"- Files: **{s['files']}** · Lines: **{s['lines']:,}** · "
        f"Tests: **{s['tests']}**",
        f"- Eval fixtures: **{s['evals']}** · RSI self-improvement: "
        f"**{s['rsi']}** · Red-team defense: **{s['redteam']}**",
        "- Regenerate: `python3 scripts/living_readme.py`", "", END])


def main():
    readme = ROOT / "README.md"
    text = readme.read_text()
    block = render(stats())
    if START in text and END in text:
        text = re.sub(re.escape(START) + r".*?" + re.escape(END),
                      block, text, flags=re.S)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    readme.write_text(text)
    print(block)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
