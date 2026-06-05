"""
analyze.py — reads results CSVs and prints a comparison of prompt variants.
Run this after pipeline.py to see which prompt performed better.
"""

import csv
import os
from collections import defaultdict


def load_results(filepath: str) -> list[dict]:
    if not os.path.exists(filepath):
        return []
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def compute_averages(results: list[dict]) -> dict:
    metrics = ["clarity", "completeness", "actionability", "overall"]
    totals = defaultdict(float)
    for row in results:
        for m in metrics:
            try:
                totals[m] += float(row[m])
            except (ValueError, KeyError):
                pass
    n = len(results)
    return {m: totals[m] / n for m in metrics} if n else {}


def render_bar(score: float, max_score: float = 5.0, width: int = 20) -> str:
    filled = int((score / max_score) * width)
    return "█" * filled + "░" * (width - filled)


def print_comparison(variants: list[str]):
    all_avgs = {}
    for variant in variants:
        results = load_results(f"results/results_{variant}.csv")
        if not results:
            print(f"No results found for variant '{variant}'. Run pipeline.py first.")
            continue
        all_avgs[variant] = compute_averages(results)
        print(f"\nVariant: {variant}  ({len(results)} requests)")
        print("-" * 50)
        for metric, avg in all_avgs[variant].items():
            bar = render_bar(avg)
            print(f"  {metric.capitalize():<16} {bar}  {avg:.2f}/5.0")

    # Head-to-head winner
    if len(all_avgs) == 2:
        v1, v2 = variants
        print(f"\n{'='*50}")
        print("Head-to-head: overall score")
        s1 = all_avgs[v1].get("overall", 0)
        s2 = all_avgs[v2].get("overall", 0)
        if s1 > s2:
            print(f"  Winner: {v1}  ({s1:.2f} vs {s2:.2f})")
        elif s2 > s1:
            print(f"  Winner: {v2}  ({s2:.2f} vs {s1:.2f})")
        else:
            print(f"  Tie: {s1:.2f} each")


if __name__ == "__main__":
    print_comparison(["v1", "v2"])
