#!/usr/bin/env python3
"""Agent-hires-agents demo: decompose -> specialists -> blind audit.

Deterministic simulation (stdlib only, $0): a lead decomposes a task into
subtasks, "hires" specialist roles, each returns a scoped draft, and a
blind auditor (the eval checker, which never sees the brief) scores the
customer-facing draft before human approval. Full trace + cost ledger
are emitted as JSON and Markdown. Roles are simulated so the demo runs
anywhere; in production each role is a model/tool call behind the same
trace contract.
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evals.checker import check_draft  # noqa: E402

SPECIALISTS = {
    "research": ("Scout", "Gather cited public evidence; name gaps."),
    "draft": ("Builder", "Produce the scoped draft from evidence only."),
    "creative": ("HookLab", "Generate hook variants; score, don't promise."),
    "check": ("Fixer", "Blind-audit claims, scope, and approval gate."),
    "sell": ("Seller", "Package offer with honest ROI scenario math."),
    "code": ("GitHub", "Build/test code; CI must pass before merge."),
}
KEYWORDS = {
    "research": ["research", "find", "market", "competitor", "data"],
    "creative": ["ad", "hook", "tiktok", "ugc", "creative", "campaign"],
    "sell": ["sell", "offer", "price", "lead", "customer", "launch"],
    "code": ["code", "repo", "build", "tool", "workflow", "automate"],
}


def decompose(task):
    low = task.lower()
    steps = ["research"]
    for kind in ("creative", "code", "sell"):
        if any(k in low for k in KEYWORDS[kind]):
            steps.append(kind)
    steps += ["draft", "check"]
    return list(dict.fromkeys(steps))


def run(task):
    trace, ledger = [], []
    t0 = time.time()
    draft = None
    for i, kind in enumerate(decompose(task)):
        role, charter = SPECIALISTS[kind]
        start = time.time()
        if kind == "draft":
            draft = (f"Scoped plan for: {task}. Fixed scope, async delivery, "
                     "evidence cited, gaps named. Every customer-facing "
                     "message waits for approval. [human approval required]")
            output = draft
        elif kind == "check":
            verdict, reasons = check_draft(draft or "")
            output = f"blind audit verdict={verdict} reasons={reasons}"
        else:
            output = f"{role} deliverable for '{task}' (simulated, scoped)"
        trace.append({"step": i + 1, "kind": kind, "role": role,
                      "charter": charter, "output": output,
                      "output_sha256": hashlib.sha256(
                          output.encode()).hexdigest()[:12]})
        ledger.append({"step": i + 1, "role": role, "model": "simulated",
                       "tokens_est": max(len(output) // 4, 1),
                       "cost_usd": 0.0,
                       "seconds": round(time.time() - start, 4)})
    verdict, reasons = check_draft(draft or "")
    return {"task": task, "fictional_demo": True, "trace": trace,
            "cost_ledger": ledger,
            "total_cost_usd": sum(e["cost_usd"] for e in ledger),
            "blind_audit": {"verdict": verdict, "reasons": reasons},
            "human_approval_required": True,
            "wall_seconds": round(time.time() - t0, 3)}


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    task = " ".join(args) or "research competitors and draft a lead follow-up offer"
    result = run(task)
    out = pathlib.Path(__file__).parent
    (out / "trace.json").write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# Orchestrator trace (simulated specialists, $0)", "",
             f"Task: {task}", "",
             "| Step | Role | Kind | Output hash | Cost |",
             "|---|---|---|---|---|"]
    for t, c in zip(result["trace"], result["cost_ledger"]):
        lines.append(f"| {t['step']} | {t['role']} | {t['kind']} | "
                     f"`{t['output_sha256']}` | ${c['cost_usd']:.2f} |")
    lines += ["", f"Blind audit: **{result['blind_audit']['verdict']}** "
              f"{result['blind_audit']['reasons']}",
              f"Total cost: **${result['total_cost_usd']:.2f}** · "
              "Human approval required before anything sends."]
    (out / "TRACE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if result["blind_audit"]["verdict"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
