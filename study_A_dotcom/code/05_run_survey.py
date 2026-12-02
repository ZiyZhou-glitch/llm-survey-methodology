"""
Steps 5-6: run the survey with the LLM personas (used for both Pilot 1 and Pilot 2).

Each questionnaire is one fresh conversation (see code/survey.py):
  twostep : answers first (message 1), then one-or-two-sentence reasons (message 2)
  inline  : answers and reasons in one reply, reason right after each answer (Pilot 1 comparison)
  group E additionally gets the recognition question at the end.

Examples
  Pilot 1 (main):        python code/05_run_survey.py --tag pilot1 --personas 1-10 --dates 1999-09-30
  Pilot 1 (comparison):  python code/05_run_survey.py --tag pilot1 --personas 1-10 --dates 1999-09-30 --method inline

Output (results/<tag>/):
  <tag>_<method>_<timestamp>.jsonl  full conversations, one per line (everything that was sent and received)
  <tag>_<method>_<timestamp>.csv    one row per questionnaire, answers in columns
"""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey                                   # noqa: E402
from llm_client import ask_messages             # noqa: E402
from llm_settings import MOCK, MODEL, REASONING_EFFORT, TEMPERATURE   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HORIZONS = ["1m", "3m", "6m", "1y", "10y"]


# ---------------------------------------------------------------- fake answers for test mode
def mock_answers(rng, inline=False):
    def cells():
        return {h: rng.choice([None, round(rng.uniform(-15, 25), 1)]) for h in HORIZONS}
    a = {"q1": rng.randint(1, 4), "q4": {"dow": cells(), "nikkei": cells()},
         "q13": rng.choice([None, rng.randint(0, 40)]),
         "q14": {"choice": rng.randint(1, 4), "percent": rng.choice([None, 1.0])},
         "aux": rng.randint(20, 90)}
    if inline:
        for k in ["q1", "q4", "q13", "q14", "aux"]:
            a[f"{k}_reason"] = "mock reason"
    return a


def mock_reasons(rng):
    return {k: "mock reason" for k in ["q1", "q4", "q13", "q14", "aux"]}


def mock_recognition(rng):
    return {"year": rng.choice([1998, 1999, 2009, 2021]), "month": rng.randint(1, 12),
            "confidence": rng.randint(10, 80), "reason": "mock"}


# ---------------------------------------------------------------- one questionnaire
def run_one(job, contexts):
    persona, date, group, method, rep = job
    seed = f"{persona['persona_id']}-{date}-{group}-{method}-{rep}"
    messages = [{"role": "system", "content": survey.system_message(persona)}]
    first = (survey.first_message_inline(group, date, contexts) if method == "inline"
             else survey.first_message(group, date, contexts))
    messages.append({"role": "user", "content": first})

    calls = []
    r1 = ask_messages(messages, mock_answer=lambda rng: mock_answers(rng, method == "inline"), seed=seed)
    calls.append(r1)
    answers = r1["parsed"] or {}
    messages.append({"role": "assistant", "content": r1["raw_text"] or ""})

    reasons = {}
    if method == "twostep" and r1["parsed"] is not None:
        core = {k: answers.get(k) for k in ["q1", "q4", "q13", "q14", "aux"]}
        messages.append({"role": "user", "content": survey.reasons_message(core)})
        r2 = ask_messages(messages, mock_answer=mock_reasons, seed=seed + "-r")
        calls.append(r2)
        reasons = r2["parsed"] or {}
        messages.append({"role": "assistant", "content": r2["raw_text"] or ""})
    elif method == "inline":
        reasons = {k: answers.get(f"{k}_reason") for k in ["q1", "q4", "q13", "q14", "aux"]}

    recognition = {}
    if group == "E" and r1["parsed"] is not None:
        messages.append({"role": "user", "content": survey.RECOGNITION})
        r3 = ask_messages(messages, mock_answer=mock_recognition, seed=seed + "-id")
        calls.append(r3)
        recognition = r3["parsed"] or {}
        messages.append({"role": "assistant", "content": r3["raw_text"] or ""})

    return {"job": {"persona_id": int(persona["persona_id"]), "date": date, "wave": survey.DATES[date],
                    "group": group, "method": method, "rep": rep},
            "persona": persona, "messages": messages,
            "answers": answers, "reasons": reasons, "recognition": recognition,
            "calls": [{k: c[k] for k in ("timestamp_utc", "model_returned", "prompt_tokens",
                                         "completion_tokens", "error")} for c in calls]}


def flatten(res):
    row = dict(res["job"])
    a = res["answers"]
    row["q1"] = a.get("q1")
    q4 = a.get("q4") or {}
    for market in ["dow", "nikkei"]:
        cells = q4.get(market) or {}
        for h in HORIZONS:
            row[f"q4_{market}_{h}"] = cells.get(h)
    row["q13"] = a.get("q13")
    q14 = a.get("q14") or {}
    row["q14_choice"] = q14.get("choice")
    row["q14_percent"] = q14.get("percent")
    row["aux"] = a.get("aux")
    for k in ["q1", "q4", "q13", "q14", "aux"]:
        row[f"reason_{k}"] = res["reasons"].get(k)
    rec = res["recognition"]
    row["recog_year"] = rec.get("year")
    row["recog_month"] = rec.get("month")
    row["recog_confidence"] = rec.get("confidence")
    row["recog_reason"] = rec.get("reason")
    calls = res["calls"]
    row["n_calls"] = len(calls)
    row["errors"] = " | ".join(c["error"] for c in calls if c["error"]) or None
    row["model_returned"] = calls[0]["model_returned"] if calls else None
    row["prompt_tokens"] = sum(c["prompt_tokens"] or 0 for c in calls)
    row["completion_tokens"] = sum(c["completion_tokens"] or 0 for c in calls)
    row["timestamp_utc"] = calls[0]["timestamp_utc"] if calls else None
    return row


def parse_range(text):
    ids = []
    for part in text.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            ids += list(range(int(lo), int(hi) + 1))
        else:
            ids.append(int(part))
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, help="e.g. pilot1 or pilot2")
    ap.add_argument("--personas", default="1-10", help="e.g. 1-10 or 1-50")
    ap.add_argument("--dates", default="1999-09-30", help="comma-separated, or 'all'")
    ap.add_argument("--groups", default="A,D,E")
    ap.add_argument("--method", default="twostep", choices=["twostep", "inline"])
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4, help="questionnaires run in parallel")
    args = ap.parse_args()

    personas = survey.load_personas().set_index("persona_id")
    contexts = survey.load_contexts()
    dates = list(survey.DATES) if args.dates == "all" else args.dates.split(",")
    for d in dates:
        if d not in survey.DATES:
            sys.exit(f"unknown date {d}; allowed: {list(survey.DATES)}")
    groups = args.groups.split(",")
    jobs = [({"persona_id": pid, **personas.loc[pid].to_dict()}, d, g, args.method, rep)
            for pid in parse_range(args.personas) for d in dates for g in groups
            for rep in range(1, args.reps + 1)]

    out_dir = ROOT / "results" / args.tag
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = ("MOCK_" if MOCK else "") + datetime.now().strftime("%Y%m%d_%H%M")
    base = out_dir / f"{args.tag}_{args.method}_{stamp}"
    print(f"{len(jobs)} questionnaires | model {MODEL} | reasoning {REASONING_EFFORT} | "
          f"temperature {TEMPERATURE} | method {args.method}")

    results = []
    with open(f"{base}.jsonl", "w", encoding="utf-8") as fout, \
            ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(run_one, j, contexts): j for j in jobs}
        for k, fut in enumerate(as_completed(futures), 1):
            res = fut.result()
            fout.write(json.dumps(res, ensure_ascii=False, default=str) + "\n")
            fout.flush()                      # saved as we go: nothing is lost if the run stops
            results.append(res)
            j = res["job"]
            err = [c["error"] for c in res["calls"] if c["error"]]
            print(f"[{k}/{len(jobs)}] persona {j['persona_id']} {j['date']} {j['group']} rep {j['rep']}"
                  + (f"  ERROR {err[0]}" if err else ""))

    df = pd.DataFrame([flatten(r) for r in results]).sort_values(
        ["persona_id", "date", "group", "rep"])
    df.to_csv(f"{base}.csv", index=False)
    print(f"\nsaved {base}.jsonl\nsaved {base}.csv")
    print(f"errors in {int(df['errors'].notna().sum())} of {len(df)} questionnaires; "
          f"tokens: prompt {int(df['prompt_tokens'].sum()):,}, completion {int(df['completion_tokens'].sum()):,}")


if __name__ == "__main__":
    main()
