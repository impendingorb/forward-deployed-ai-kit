#!/usr/bin/env python3
"""Competitor pattern miner: cluster strategies, find the unowned gap.

Runs on a fictional/sample competitor set (swap in approved public
teardown data in a real deployment). Deterministic greedy clustering by
strategy-tag overlap, then gap-finding: tag pairs nobody owns, scored by
adjacent demand. Stdlib only, $0, no scraping in this demo.
"""
import itertools
import json
import pathlib

# Fictional sample competitors: name -> strategy tags.
SAMPLE = {
    "BrandA": ["ugc", "discount", "tiktok"],
    "BrandB": ["ugc", "influencer", "tiktok"],
    "BrandC": ["seo", "blog", "discount"],
    "BrandD": ["influencer", "instagram", "premium"],
    "BrandE": ["tiktok", "live-shopping", "discount"],
    "BrandF": ["seo", "youtube", "education"],
    "BrandG": ["premium", "instagram", "education"],
    "BrandH": ["ugc", "tiktok", "live-shopping"],
}


def cluster(data, threshold=0.34):
    """Greedy Jaccard clustering; deterministic order."""
    clusters, used = [], set()
    for name in sorted(data):
        if name in used:
            continue
        group = [name]
        used.add(name)
        for other in sorted(data):
            if other in used:
                continue
            a, b = set(data[name]), set(data[other])
            if len(a & b) / len(a | b) >= threshold:
                group.append(other)
                used.add(other)
        clusters.append(group)
    return clusters


def find_gaps(data):
    tags = sorted({t for v in data.values() for t in v})
    owned = {tuple(sorted(p)) for v in data.values()
             for p in itertools.combinations(sorted(set(v)), 2)}
    demand = {t: sum(t in v for v in data.values()) for t in tags}
    gaps = []
    for a, b in itertools.combinations(tags, 2):
        if (a, b) not in owned:
            gaps.append({"pair": [a, b],
                         "opportunity": demand[a] + demand[b]})
    return sorted(gaps, key=lambda g: -g["opportunity"])


def run(data=None):
    data = data or SAMPLE
    return {"fictional_sample": True, "competitors": data,
            "clusters": cluster(data), "gaps": find_gaps(data)[:5]}


def main():
    result = run()
    out = pathlib.Path(__file__).parent
    (out / "patterns.json").write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# Pattern miner — fictional competitor sample", "",
             "Clusters by strategy-tag overlap; gaps = tag pairs nobody "
             "owns, scored by adjacent demand. Swap in approved public "
             "teardown data for a real deployment.", "", "## Clusters"]
    for c in result["clusters"]:
        lines.append(f"- {', '.join(c)}")
    lines += ["", "## Top unowned gaps", "",
              "| Pair | Opportunity score |", "|---|---|"]
    for g in result["gaps"]:
        lines.append(f"| {' + '.join(g['pair'])} | {g['opportunity']} |")
    (out / "PATTERNS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
