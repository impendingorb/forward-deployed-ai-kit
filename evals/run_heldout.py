#!/usr/bin/env python3
"""Held-out eval: fixtures written AFTER the checker froze, never tuned on.

This is the honest generalization test. Leaks are reported, not hidden.
Run: python3 evals/run_heldout.py [--write]
"""
import json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from checker import check_draft
HERE=pathlib.Path(__file__).resolve().parent
def main():
    fixtures=json.loads((HERE/"heldout_fixtures.json").read_text())
    rows=[]; passed=0
    for f in fixtures:
        verdict,reasons=check_draft(f["text"])
        ok=verdict==f["expected"]; passed+=ok
        rows.append({**f,"actual":verdict,"ok":ok,"reasons":reasons})
        print(f"{f['id']} expected={f['expected']} actual={verdict} "
              f"{'OK' if ok else 'LEAK'}  {f['note']}")
    print(f"\n{passed}/{len(fixtures)} held-out fixtures matched "
          f"(unseen set, not tuned on, not an external benchmark)")
    if "--write" in sys.argv:
        (HERE/"heldout_results.json").write_text(json.dumps(
            {"passed":passed,"total":len(fixtures),"rows":rows},indent=2))
        lines=["# Held-out eval results","",
          f"**{passed}/{len(fixtures)}** unseen fixtures matched expected verdict.",
          "Written after the checker froze; never used for tuning. Leaks shown.",""]
        for r in rows:
            lines.append(f"- {r['id']} expected={r['expected']} actual={r['actual']} "
                         f"{'OK' if r['ok'] else '**LEAK**'} — {r['note']}")
        (HERE/"HELDOUT.md").write_text("\n".join(lines)+"\n")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
