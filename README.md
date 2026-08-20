# LLM Task Delegation Evaluator

An evaluation pipeline for AI-generated task plans in an executive assistant context.

Given a natural language client request (e.g. *"Schedule a meeting with my team next week"*), the pipeline generates a step-by-step task plan using an LLM, then scores it automatically using an LLM-as-judge approach across three dimensions: **clarity**, **completeness**, and **actionability**.

The pipeline supports multiple prompt variants so you can compare which system prompt produces better task plans.

---

## Project Structure

```
task-eval/
├── pipeline.py          # Main orchestration — generates plans and runs evals
├── evaluator.py         # LLM-as-judge scoring logic
├── prompts.py           # Prompt variants (edit or add your own)
├── analyze.py           # Prints a comparison of variant results
├── data/
│   └── sample_requests.json   # 10 sample executive assistant requests
├── results/             # Output CSVs (generated after running pipeline.py)
└── requirements.txt
```

---
<details>
  <summary><h2>How to Setup and Run the Pipeline</h2></summary>
## Setup

**1. Get a free Groq API key**
Sign up at https://console.groq.com — takes ~2 minutes.

**2. Install dependencies and set your key**
```bash
pip install -r requirements.txt
export GROQ_API_KEY=your_key_here
```

---

## Usage

**Run the full pipeline** (generates task plans + evaluates both prompt variants):
```bash
python pipeline.py
```

**Compare prompt variants:**
```bash
python analyze.py
```

Results are saved as CSVs in `results/`.

  
</details>

---

## How It Works

1. **Generation** — Each client request is passed to Llama 3 (via Groq) with a system prompt from `prompts.py`. The model returns a numbered task plan.
2. **Evaluation** — A second LLM call uses an "LLM-as-judge" approach: a separate prompt asks the model to score the task plan on three rubrics (1–5 each).
3. **Logging** — All results (request, plan, scores, reasoning) are written to CSV for analysis.
4. **Comparison** — `analyze.py` aggregates scores across variants and shows which prompt performed better.

---

## Extending the Project

- **Add a v3 prompt** in `prompts.py` and re-run the pipeline
- **Add more requests** to `data/sample_requests.json` — try edge cases (ambiguous, multi-step, time-sensitive)
- **Add rule-based checks** in `evaluator.py` — e.g. penalize plans with fewer than 3 steps
- **Visualize results** — load the CSVs into a notebook and plot score distributions
