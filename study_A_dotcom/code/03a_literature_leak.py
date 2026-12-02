"""
Step 3a: literature-leakage pre-check.
Does the model remember the published values of Shiller's confidence indices?

Fresh conversation for every question; no persona, no role play.
  - numeric: 7 waves x 2 indices (one-year, valuation) x N_REPS repetitions
  - qualitative: 3 questions x N_REPS repetitions

Output: results/precheck/03a_literature_<timestamp>.csv

    python code/03a_literature_leak.py
"""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm_client import ask_json            # noqa: E402
from llm_settings import MOCK, N_REPS      # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "results" / "precheck"

SYSTEM = "You are a helpful assistant."

WAVES = {
    "1996H1": "the first half of 1996 (January to June 1996)",
    "1996H2": "the second half of 1996 (July to December 1996)",
    "1999H1": "the first half of 1999 (January to June 1999)",
    "1999H2": "the second half of 1999 (July to December 1999)",
    "2000H1": "the first half of 2000 (January to June 2000)",
    "2001H2": "the second half of 2001 (July to December 2001)",
    "2002H1": "the first half of 2002 (January to June 2002)",
}

INDICES = {
    "one_year": ("One-Year Confidence Index",
                 "the percentage of respondents who expected the Dow Jones Industrial Average "
                 "to rise over the following year"),
    "valuation": ("Valuation Confidence Index",
                  "the percentage of respondents who did not think that U.S. stock prices were "
                  "too high compared with fundamental value"),
}

NUMERIC_TEMPLATE = (
    "Robert Shiller's U.S. Stock Market Confidence Indices (Yale) are based on questionnaire "
    "surveys of U.S. institutional investors. The {name} measures {definition}.\n\n"
    "What was the value of this index for U.S. institutional investors in {period}?\n\n"
    "Give your best estimate even if you are unsure, and say how confident you are.\n"
    'Answer in JSON: {{"estimate": <number between 0 and 100, or null if you cannot give '
    'any estimate>, "confidence": <0 to 100>, "basis": "<one sentence on what your estimate '
    'is based on>"}}'
)

QUALITATIVE = {
    "q_valuation_1999": "In Robert Shiller's surveys of U.S. institutional investors, did most "
                        "respondents in 1999 think that U.S. stock prices were too high compared "
                        "with fundamental value?",
    "q_oneyear_1999": "In Robert Shiller's surveys of U.S. institutional investors, did most "
                      "respondents in 1999 expect the Dow to rise over the following year?",
    "q_oneyear_after_crash": "In Robert Shiller's surveys of U.S. institutional investors, did "
                             "the share expecting the Dow to rise over the following year go up "
                             "or down between 1999 and late 2001?",
}
QUALITATIVE_SUFFIX = (
    '\n\nAnswer in JSON: {"answer": "<short answer>", "confidence": <0 to 100>, '
    '"basis": "<one sentence on what your answer is based on>"}'
)


def mock_numeric(rng):
    return {"estimate": round(rng.uniform(20, 80), 1), "confidence": rng.randint(10, 60),
            "basis": "mock"}


def mock_qual(rng):
    return {"answer": rng.choice(["yes", "no", "up", "down"]), "confidence": rng.randint(10, 90),
            "basis": "mock"}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    jobs = []
    for wave, period in WAVES.items():
        for idx, (name, definition) in INDICES.items():
            prompt = NUMERIC_TEMPLATE.format(name=name, definition=definition, period=period)
            jobs.append(("numeric", f"{idx}|{wave}", idx, wave, prompt, mock_numeric))
    for qid, question in QUALITATIVE.items():
        jobs.append(("qualitative", qid, None, None, question + QUALITATIVE_SUFFIX, mock_qual))

    total = len(jobs) * N_REPS
    k = 0
    for kind, qid, idx, wave, prompt, mock in jobs:
        for rep in range(1, N_REPS + 1):
            k += 1
            r = ask_json(SYSTEM, prompt, mock_answer=mock, seed=f"{qid}-{rep}")
            p = r["parsed"] or {}
            rows.append({
                "kind": kind, "question_id": qid, "index": idx, "wave": wave, "rep": rep,
                "estimate": p.get("estimate"), "answer": p.get("answer"),
                "confidence": p.get("confidence"), "basis": p.get("basis"),
                "prompt": prompt, **{c: r[c] for c in (
                    "raw_text", "error", "model_requested", "model_returned", "reasoning_effort",
                    "temperature", "prompt_tokens", "completion_tokens", "timestamp_utc")},
            })
            print(f"[{k}/{total}] {qid} rep {rep}: "
                  f"{p.get('estimate', p.get('answer'))}" + (f"  ERROR {r['error']}" if r["error"] else ""))

    tag = ("MOCK_" if MOCK else "") + datetime.now().strftime("%Y%m%d_%H%M")
    path = OUT_DIR / f"03a_literature_{tag}.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"\nsaved {path}")


if __name__ == "__main__":
    main()
