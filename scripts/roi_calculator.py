#!/usr/bin/env python3
"""ROI scenario calculator. Scenario math only - never a guarantee.

Usage:
  python3 scripts/roi_calculator.py --hours-per-week 3 --rate 30 --build-cost 75
"""
import argparse

def scenario(hours_per_week, rate, build_cost):
    monthly = hours_per_week * rate * 52 / 12
    payback_weeks = build_cost / (hours_per_week * rate) if hours_per_week and rate else float("inf")
    return monthly, payback_weeks

def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--hours-per-week", type=float, required=True)
    a.add_argument("--rate", type=float, required=True, help="loaded hourly cost")
    a.add_argument("--build-cost", type=float, default=75)
    args = a.parse_args()
    monthly, payback = scenario(args.hours_per_week, args.rate, args.build_cost)
    print("Scenario only - recompute with your real hours; not a promise.")
    print(f"  time value:  ~${monthly:,.0f}/month")
    print(f"  build cost:  ${args.build_cost:,.0f}")
    print(f"  payback:     ~{payback:.1f} weeks if the hours are real")

if __name__ == "__main__":
    main()
