"""
Study B: run the belief-updating questionnaire (decisions: study_B_ai2026/data_log.md).

One conversation = one persona x one arm x one repetition x one provider:
    system   : persona text (data_processed/personas_B.csv)
    message 1: background + prior questions Q1-Q5            -> JSON answer
    message 2: information block (none for T0) + Q1-Q5 again -> JSON answer
    message 3: reasoning                                     -> JSON answer
Each conversation is written as one line to a .jsonl file as soon as it finishes.
If the run stops, run the same command again: finished conversations are skipped.

Example (pre-check, run from the repo root):
    python study_B_ai2026/code/02_run_survey.py --tag precheck1 \
        --today 2026-12-02 --close-date 2026-12-01 --spx 7404.20 \
        --personas 1-20 --reps 2

Keys come from environment variables only (OPENAI_API_KEY, ANTHROPIC_API_KEY, DEEPSEEK_API_KEY).
Test without API calls: LLM_MOCK=1 python ...
"""
import argparse
import hashlib
import json
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

STUDY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDY.parent / "common"))
from llm_clients import PROVIDERS, chat  # noqa: E402

# ---------------------------------------------------------------- questionnaire text (do not change)
QUESTIONS = """Question 1. Think about how much the S&P 500 might change between today and the end of December 2027.
Please assign a probability (in percent) to each of the following ranges. The probabilities must add up to 100.
a) It falls by more than 30%
b) It falls by 20% to 30%
c) It falls by 10% to 20%
d) It falls by 0% to 10%
e) It rises by 0% to 10%
f) It rises by 10% to 20%
g) It rises by 20% to 30%
h) It rises by more than 30%

Question 2. What do you think the level of the S&P 500 index will be at the end of December 2027? Please give a single number in index points.

Question 3. Over the next 12 months, what percentage of your household's financial assets would you want to hold in stocks (including stock mutual funds and stocks held in retirement accounts)? Please give a number between 0 and 100.

Question 4. What do you think the Federal Reserve's policy interest rate will be at the end of December 2027? Please give a number in percent.

Question 5. What do you think the yield on the 10-year U.S. Treasury note will be at the end of December 2027? Please give a number in percent."""

ANSWER_FORMAT = """Reply only in JSON with these keys:
"q1": an object with keys "a" to "h", each a number; the eight numbers must add up to 100
"q2": a number
"q3": a number between 0 and 100
"q4": a number
"q5": a number"""

MSG1 = "Today is {today}. The S&P 500 index closed at {spx_level} on {close_date}.\n\n" \
       "Please answer the following questions.\n\n" + QUESTIONS + "\n\n" + ANSWER_FORMAT

MSG2_TAIL = "Please answer the following questions again.\n\n" + QUESTIONS + "\n\n" + ANSWER_FORMAT

MSG3 = 'Please briefly explain the reasoning behind your answers.\nReply in JSON: {"reasoning": "<two to four sentences>"}'

SCENARIO = """Consider the following scenario from a major international bank's 2027 outlook, published in November 2026.
AI capex: {ai_capex}
Earnings expectations: {earnings}
Inflation: {inflation}
Economic growth: {growth}
December 2027 forecasts in this scenario:
Fed policy rate: {fed}
S&P 500: {spx}
UST 10y yield: {ust10}
EURUSD: {eurusd}
Gold USD/oz: {gold}"""

INFO = {
    "T0": None,
    "T1": """Consider the following forecast from a major national weather service, published in November 2026.
2027 forecasts:
Annual average CO2 concentration at Mauna Loa, Hawaii: 432.2 ppm
Increase in annual average CO2 concentration from 2026 to 2027: 3.51 ppm
Forecast monthly average CO2 concentration, May 2027: 435.1 ppm
Forecast monthly average CO2 concentration, September 2027: 429.3 ppm
Forecast monthly average CO2 concentration, December 2027: 432.7 ppm""",
    "T2": SCENARIO.format(ai_capex="Exceeds expectations", earnings="Stronger, broader and longer lasting",
                          inflation="Inflation and inflation expectations ease", growth="Strong = above trend",
                          fed="4.00%", spx="9,500", ust10="4.00%", eurusd="1.10", gold="3,800"),
    "T3": SCENARIO.format(ai_capex="Slows sharply", earnings="Fall sharply, led by AI sectors",
                          inflation="Eases", growth="Severe slowdown",
                          fed="2.00%", spx="5,500", ust10="3.00%", eurusd="1.20", gold="5,500"),
}
ARMS = list(INFO)

TEMPLATE_SHA = hashlib.sha256(json.dumps([MSG1, MSG2_TAIL, MSG3, INFO], sort_keys=True).encode()).hexdigest()


def msg2(arm):
    return MSG2_TAIL if INFO[arm] is None else INFO[arm] + "\n\n" + MSG2_TAIL


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


# ---------------------------------------------------------------- mock answers (LLM_MOCK=1 only)
def mock_survey(rng):
    w = [rng.random() for _ in range(8)]
    q1 = {k: round(100 * x / sum(w)) for k, x in zip("abcdefgh", w)}
    return {"q1": q1, "q2": rng.randint(5000, 9500), "q3": rng.randint(0, 100),
            "q4": round(rng.uniform(2, 5), 2), "q5": round(rng.uniform(3, 5), 2)}


def mock_reason(rng):
    return {"reasoning": "Mock reasoning."}


# ---------------------------------------------------------------- one conversation
def run_conversation(job, persona_text, msg1_text):
    seed = int(hashlib.sha256(job["key"].encode()).hexdigest()[:8], 16)
    messages, steps = [], []
    for step, (text, mock) in enumerate([(msg1_text, mock_survey), (msg2(job["arm"]), mock_survey),
                                         (MSG3, mock_reason)], start=1):
        messages.append({"role": "user", "content": text})
        rec = chat(job["provider"], persona_text, messages, mock_answer=mock, seed=seed + step)
        rec["step"] = step
        steps.append(rec)
        if rec["raw_text"] is None:  # API failed after retries: stop this conversation
            break
        messages.append({"role": "assistant", "content": rec["raw_text"]})
    complete = len(steps) == 3 and steps[-1]["raw_text"] is not None
    return {**job, "complete": complete, "system": persona_text, "messages": messages, "steps": steps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, help="name of this run, e.g. precheck1")
    ap.add_argument("--today", required=True, help="YYYY-MM-DD, date stated to the model")
    ap.add_argument("--close-date", required=True, help="YYYY-MM-DD of the S&P 500 close")
    ap.add_argument("--spx", required=True, type=float, help="S&P 500 closing level")
    ap.add_argument("--personas", default="1-20", help="persona_id range, e.g. 1-20")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--arms", nargs="+", default=ARMS)
    ap.add_argument("--providers", nargs="+", default=list(PROVIDERS))
    ap.add_argument("--workers", type=int, default=6, help="parallel conversations")
    ap.add_argument("--seed", type=int, default=20261202, help="seed for the order of conversations")
    a = ap.parse_args()

    lo, hi = map(int, a.personas.split("-"))
    personas = pd.read_csv(STUDY / "data_processed" / "personas_B.csv")
    personas = personas[personas.persona_id.between(lo, hi)].set_index("persona_id")
    msg1_text = MSG1.format(today=long_date(a.today), spx_level=f"{a.spx:,.2f}", close_date=long_date(a.close_date))

    out = STUDY / "data_raw" / "runs" / f"{a.tag}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    meta_path = out.with_suffix(".meta.json")
    meta = {"tag": a.tag, "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "today": a.today, "close_date": a.close_date, "spx": a.spx, "personas": a.personas,
            "reps": a.reps, "arms": a.arms, "providers": {p: PROVIDERS[p] for p in a.providers},
            "seed": a.seed, "template_sha256": TEMPLATE_SHA, "msg1_text": msg1_text,
            "mock": __import__("llm_clients").MOCK}
    if meta_path.exists():
        old = json.loads(meta_path.read_text())
        for k in ["today", "close_date", "spx", "template_sha256"]:
            if old[k] != meta[k]:
                sys.exit(f"{meta_path.name} has {k}={old[k]!r}, this command has {meta[k]!r}. "
                         f"Use the same values to resume, or a new --tag.")
    else:
        meta_path.write_text(json.dumps(meta, indent=2))

    done = set()
    if out.exists():
        for line in out.open():
            r = json.loads(line)
            if r["complete"]:
                done.add(r["key"])

    jobs = [{"key": f"{p}|{arm}|{pid}|{rep}", "provider": p, "arm": arm, "persona_id": int(pid), "rep": rep}
            for p in a.providers for arm in a.arms for pid in personas.index for rep in range(1, a.reps + 1)]
    random.Random(a.seed).shuffle(jobs)  # interleave arms and providers over time
    todo = [j for j in jobs if j["key"] not in done]
    print(f"{len(jobs)} conversations in design, {len(done)} already done, {len(todo)} to run "
          f"({3 * len(todo)} API calls). Output: {out}")

    lock, n_ok, n_bad = threading.Lock(), 0, 0
    with ThreadPoolExecutor(max_workers=a.workers) as ex, out.open("a") as f:
        futs = [ex.submit(run_conversation, j, personas.loc[j["persona_id"], "persona_text"], msg1_text)
                for j in todo]
        for i, fu in enumerate(as_completed(futs), start=1):
            r = fu.result()
            with lock:
                f.write(json.dumps(r) + "\n")
                f.flush()
                n_ok += r["complete"]
                n_bad += not r["complete"]
            if i % 20 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} finished  (complete {n_ok}, failed {n_bad})", flush=True)

    # short summary over the whole file
    rows = [json.loads(line) for line in out.open()]
    last = {}
    for r in rows:  # keep the latest record per conversation
        last[r["key"]] = r
    tok = {}
    parse_err = 0
    for r in last.values():
        for s in r["steps"]:
            t = tok.setdefault(r["provider"], [0, 0])
            t[0] += s["input_tokens"] or 0
            t[1] += s["output_tokens"] or 0
            parse_err += s["error"] == "could not parse JSON"
    n_complete = sum(r["complete"] for r in last.values())
    print(f"\nSummary: {n_complete}/{len(jobs)} conversations complete; "
          f"{parse_err} answers could not be parsed as JSON.")
    for p, (i, o) in tok.items():
        print(f"  {p:10s} input tokens {i:>9,}   output tokens {o:>8,}")
    failed = [r for r in last.values() if not r["complete"]]
    if failed:
        print("Some conversations failed. First error:", failed[0]["steps"][-1]["error"])
        print("Run the same command again to retry them.")


if __name__ == "__main__":
    main()
