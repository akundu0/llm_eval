"""
pipeline.py — orchestrates the full evaluation loop.
Loads sample requests, generates task plans via LLM, evaluates them, and saves results.
"""

import json
import csv
from datetime import datetime
from groq import Groq
from evaluator import evaluate_task_plan
from prompts import DELEGATION_PROMPTS
import os

client = Groq()  # reads GROQ_API_KEY from environment


def generate_task_plan(request: str, prompt_variant: str = "v1") -> str:
    """Send a client request to the LLM and get back a task breakdown."""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": DELEGATION_PROMPTS[prompt_variant]},
            {"role": "user", "content": request},
        ],
    )
    return response.choices[0].message.content


def run_pipeline(
    requests: list[str],
    prompt_variant: str = "v1",
    output_file: str = "results/results.csv",
) -> list[dict]:
    """Run the full generation + evaluation pipeline on a list of requests."""
    results = []

    for i, request in enumerate(requests, 1):
        print(f"[{i}/{len(requests)}] Processing: {request[:60]}...")

        task_plan = generate_task_plan(request, prompt_variant)
        scores = evaluate_task_plan(request, task_plan)

        results.append(
            {
                "timestamp": datetime.now().isoformat(),
                "prompt_variant": prompt_variant,
                "request": request,
                "task_plan": task_plan,
                **scores,
            }
        )

    save_results(results, output_file)
    print_summary(results, prompt_variant)
    return results


def save_results(results: list[dict], output_file: str):
    if not results:
        return
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"\nResults saved → {output_file}")


def print_summary(results: list[dict], variant: str):
    metrics = ["clarity", "completeness", "actionability", "overall"]
    print(f"\n--- Summary: prompt variant '{variant}' ({len(results)} requests) ---")
    for metric in metrics:
        scores = [r[metric] for r in results if isinstance(r.get(metric), (int, float))]
        avg = sum(scores) / len(scores) if scores else 0
        bar = "█" * int(avg) + "░" * (5 - int(avg))
        print(f"  {metric.capitalize():<16} {bar}  {avg:.2f}/5.0")


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    with open("data/sample_requests.json") as f:
        requests = json.load(f)["requests"]

    for variant in ["v1", "v2"]:
        print(f"\n{'='*50}")
        print(f"Running pipeline with prompt variant: {variant}")
        print("=" * 50)
        run_pipeline(
            requests=requests,
            prompt_variant=variant,
            output_file=f"results/results_{variant}.csv",
        )

    print("\nDone! Check the results/ folder for CSVs.")
    print("Run analyze.py to compare variants visually.")
