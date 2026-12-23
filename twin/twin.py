#!/usr/bin/env python3
"""Business digital twin: what-if simulator on fictional data.

GlowSip is a fictional demo business. The twin takes funnel parameters,
runs seeded Monte Carlo what-ifs (price, ad spend, conversion, churn),
and reports percentile outcomes with assumptions attached. Scenario
math for decisions — never a forecast or a promise. Stdlib only, $0.
"""
import json
import pathlib
import random
import statistics

BASE = {"visitors": 2000, "conversion": 0.03, "price": 29.0,
        "ad_spend": 1500.0, "churn": 0.08, "months": 6}


def simulate(params, trials=2000, seed=42):
    rng = random.Random(seed)
    outcomes = []
    for _ in range(trials):
        customers, revenue = 0.0, 0.0
        conv = max(rng.gauss(params["conversion"], params["conversion"] * 0.25), 0)
        churn = min(max(rng.gauss(params["churn"], 0.02), 0), 0.9)
        for _m in range(params["months"]):
            customers = customers * (1 - churn) + params["visitors"] * conv
            revenue += customers * params["price"]
        outcomes.append(revenue - params["ad_spend"] * params["months"])
    outcomes.sort()
    pct = lambda q: round(outcomes[int(q * (len(outcomes) - 1))], 2)  # noqa: E731
    return {"p10": pct(0.10), "p50": pct(0.50), "p90": pct(0.90),
            "mean": round(statistics.mean(outcomes), 2)}


SCENARIOS = {
    "baseline": {},
    "price +20%": {"price": 34.8},
    "ad spend x2, visitors +60%": {"ad_spend": 3000.0, "visitors": 3200},
    "conversion +1pt (creative testing)": {"conversion": 0.04},
    "churn halved (follow-up system)": {"churn": 0.04},
}


def run():
    return {name: simulate({**BASE, **delta})
            for name, delta in SCENARIOS.items()}


def main():
    results = run()
    out = pathlib.Path(__file__).parent
    payload = {"business": "GlowSip (fictional)", "base_params": BASE,
               "scenarios_net_revenue_6mo_usd": results,
               "note": "seeded Monte Carlo scenario math, not a forecast"}
    (out / "whatif.json").write_text(json.dumps(payload, indent=2) + "\n")
    lines = ["# Digital twin what-ifs — GlowSip (fictional)", "",
             "Seeded Monte Carlo, 2,000 trials/scenario. Scenario math "
             "for decisions, never a forecast or promise.", "",
             "| Scenario | p10 | p50 | p90 | Mean |", "|---|---|---|---|---|"]
    for name, r in results.items():
        lines.append(f"| {name} | ${r['p10']:,.0f} | ${r['p50']:,.0f} | "
                     f"${r['p90']:,.0f} | ${r['mean']:,.0f} |")
    lines += ["", f"Base params: `{json.dumps(BASE)}`"]
    (out / "WHATIF.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
