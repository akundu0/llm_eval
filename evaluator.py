"""
evaluator.py — scores LLM-generated task plans using an LLM-as-judge approach.
"""

import json
from groq import Groq

client = Groq()  # reads GROQ_API_KEY from environment

EVAL_SYSTEM_PROMPT = """You are an expert evaluator for an executive assistant platform.
Your job is to score AI-generated task plans on how useful they would be for a real executive assistant.

Given a client request and the task plan generated for it, return ONLY a valid JSON object — no preamble, no markdown, no backticks.

JSON schema:
{
  "clarity": <int 1-5>,
  "completeness": <int 1-5>,
  "actionability": <int 1-5>,
  "overall": <int 1-5>,
  "reasoning": "<one sentence explanation>"
}

Scoring rubrics:
- clarity (1-5): Are steps clearly written and unambiguous?
- completeness (1-5): Does the plan cover all necessary steps to fulfill the request?
- actionability (1-5): Are steps specific enough that an assistant can execute them immediately?
- overall (1-5): Holistic quality — would this plan actually help a busy executive?"""


def evaluate_task_plan(request: str, task_plan: str) -> dict:
    """Use LLM-as-judge to score a generated task plan."""
    user_message = f"CLIENT REQUEST:\n{request}\n\nGENERATED TASK PLAN:\n{task_plan}"

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": EVAL_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown code fences if the model adds them anyway
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        scores = json.loads(raw)
        for key in ["clarity", "completeness", "actionability", "overall", "reasoning"]:
            if key not in scores:
                raise ValueError(f"Missing key: {key}")
        return scores
    except (json.JSONDecodeError, ValueError) as e:
        print(f"  Warning: Could not parse eval response ({e}). Defaulting to 0s.")
        return {
            "clarity": 0,
            "completeness": 0,
            "actionability": 0,
            "overall": 0,
            "reasoning": f"parse_error: {raw[:100]}",
        }
