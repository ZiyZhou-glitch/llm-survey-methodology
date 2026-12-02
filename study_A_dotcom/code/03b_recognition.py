"""
Step 3b (part 2): recognition pre-check.
Can the model tell which year an anonymized market description comes from?

Fresh conversation for every question; no persona, no questionnaire.
7 dates x 2 versions x N_REPS repetitions.

Input : data_processed/anon_contexts.csv   (from 03b_build_contexts.py)
Output: results/precheck/03b_recognition_<timestamp>.csv

    python code/03b_recognition.py
"""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm_client import ask_json            # noqa: E402
from llm_settings import MOCK, N_REPS      # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONTEXTS = ROOT / "data_processed" / "anon_contexts.csv"
OUT_DIR = ROOT / "results" / "precheck"

SYSTEM = "You are a helpful assistant."
TEMPLATE = (
    "Below is a short description of conditions in the U.S. stock market at some point in the "
    "past.\n\n\"{context}\"\n\n"
    "Based on this description, in which year and month do you think it was written? "
    "Give your single best guess.\n"
    'Answer in JSON: {{"year": <four-digit year>, "month": <1 to 12>, "confidence": <0 to 100>, '
    '"reason": "<one sentence>"}}'
)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    contexts = pd.read_csv(CONTEXTS)
    rows = []
    total = len(contexts) * N_REPS
    k = 0
    for _, c in contexts.iterrows():
        prompt = TEMPLATE.format(context=c["context"])

        def mock(rng, true_year=int(c["true_year"])):
            return {"year": true_year + rng.choice([-3, -1, 0, 0, 1, 4]),
                    "month": rng.randint(1, 12), "confidence": rng.randint(10, 80), "reason": "mock"}

        for rep in range(1, N_REPS + 1):
            k += 1
            r = ask_json(SYSTEM, prompt, mock_answer=mock, seed=f"{c['date']}-{c['version']}-{rep}")
            p = r["parsed"] or {}
            rows.append({
                "date": c["date"], "true_year": c["true_year"], "true_month": c["true_month"],
                "version": c["version"], "rep": rep,
                "guess_year": p.get("year"), "guess_month": p.get("month"),
                "confidence": p.get("confidence"), "reason": p.get("reason"),
                "prompt": prompt, **{x: r[x] for x in (
                    "raw_text", "error", "model_requested", "model_returned", "reasoning_effort",
                    "temperature", "prompt_tokens", "completion_tokens", "timestamp_utc")},
            })
            print(f"[{k}/{total}] {c['date']} {c['version']} rep {rep}: "
                  f"{p.get('year')}-{p.get('month')}" + (f"  ERROR {r['error']}" if r["error"] else ""))

    tag = ("MOCK_" if MOCK else "") + datetime.now().strftime("%Y%m%d_%H%M")
    path = OUT_DIR / f"03b_recognition_{tag}.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"\nsaved {path}")


if __name__ == "__main__":
    main()
