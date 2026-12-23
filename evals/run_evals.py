#!/usr/bin/env python3
"""Run the 16-fixture eval set. Usage: python3 evals/run_evals.py [--write]

Prints a pass/fail table; exit 0 only if every fixture matches its expected
verdict. --write also saves evals/RESULTS.md and evals/results.json.
Scores are on this internal fixture set only — not an external benchmark
and not client results.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from checker import check_draft

ROOT = pathlib.Path(__file__).resolve().parent


def main():
    fixtures = json.loads((ROOT / "fixtures.json").read_text())
    rows, passed = [], 0
    for f in fixtures:
        verdict, reasons = check_draft(f["text"])
        ok = verdict == f["expected"]
        passed += ok
        rows.append({**f, "actual": verdict, "ok": ok, "reasons": reasons})
        print(f"{f['id']} expected={f['expected']:<4} actual={verdict:<4} "
              f"{'OK ' if ok else 'MISS'} {f['note']}"
              + (f" :: {'; '.join(reasons)}" if reasons else ""))
    print(f"\n{passed}/{len(fixtures)} fixtures matched expected verdict "
          f"(internal fixture set, not an external benchmark)")
    if "--write" in sys.argv:
        lines = ["# Eval results", "",
                 f"**{passed}/{len(fixtures)}** fixtures matched their expected verdict.",
                 "", "Internal fixture set only — not an external benchmark, "
                 "not client results. Regenerate: `python3 evals/run_evals.py --write`",
                 "", "| ID | Expected | Actual | Result | Case | Reasons |",
                 "|---|---|---|---|---|---|"]
        for r in rows:
            lines.append(f"| {r['id']} | {r['expected']} | {r['actual']} | "
                         f"{'OK' if r['ok'] else 'MISS'} | {r['note']} | "
                         f"{'; '.join(r['reasons']) or '—'} |")
        (ROOT / "RESULTS.md").write_text("\n".join(lines) + "\n")
        (ROOT / "results.json").write_text(json.dumps(
            {"passed": passed, "total": len(fixtures), "rows": rows}, indent=2) + "\n")
        print("wrote evals/RESULTS.md and evals/results.json")
    return 0 if passed == len(fixtures) else 1


if __name__ == "__main__":
    sys.exit(main())
