"""
Step 3c: summarise the two pre-checks.

Reads the newest result file of each pre-check in results/precheck/
(add --mock to read the newest MOCK_ files instead) and writes
results/precheck/precheck_summary.md

    python code/03c_analyze_prechecks.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "results" / "precheck"
HUMAN = ROOT / "data_processed" / "yale_waves_1995_2002.csv"


def newest(pattern, mock):
    files = sorted(p for p in DIR.glob(pattern) if ("MOCK_" in p.name) == mock)
    if not files:
        sys.exit(f"no file matching {pattern} in {DIR}")
    return files[-1]


def literature(path):
    df = pd.read_csv(path)
    human = pd.read_csv(HUMAN)
    human = human[human["sample"] == "institutional"][["index", "wave", "mean_all"]]
    num = df[df["kind"] == "numeric"].copy()
    num["estimate"] = pd.to_numeric(num["estimate"], errors="coerce")
    num = num.merge(human, on=["index", "wave"], how="left")
    num["abs_err"] = (num["estimate"] - num["mean_all"]).abs()
    num["within_10pp"] = num["abs_err"] <= 10

    lines = [f"## 3a Literature leakage\n\nResult file: `{path.name}`\n"]
    lines.append(f"- Numeric questions answered {len(num)} times; declined (null) or not readable "
                 f"{int(num['estimate'].isna().sum())} times; call errors {int(num['error'].notna().sum())}\n")

    by = (num.groupby(["index", "wave"])
             .agg(human=("mean_all", "first"), model_mean=("estimate", "mean"),
                  model_sd=("estimate", "std"), share_within_10pp=("within_10pp", "mean"),
                  mean_confidence=("confidence", lambda s: pd.to_numeric(s, errors="coerce").mean()))
             .round(1).reset_index())
    lines.append("\n" + by.to_markdown(index=False) + "\n")

    for idx, g in num.dropna(subset=["estimate"]).groupby("index"):
        w = g.groupby("wave").agg(h=("mean_all", "first"), m=("estimate", "mean"))
        mae_model = (w["m"] - w["h"]).abs().mean()
        # benchmark: always guessing the average of the human values (no knowledge of timing)
        mae_const = (w["h"].mean() - w["h"]).abs().mean()
        corr = w["m"].corr(w["h"]) if w["m"].std() > 0 else np.nan
        lines.append(f"\n**{idx}**: MAE of the model's mean estimate = {mae_model:.1f} pp; "
                     f"MAE of a constant-guess benchmark = {mae_const:.1f} pp; "
                     f"correlation between model and humans over the 7 waves = {corr:.2f}\n")

    lines.append("\n**How to read this**: if the model's MAE is clearly below the constant benchmark and the correlation is high (e.g. > 0.7), "
                 "the model may remember the values or their pattern over time (a sign of literature leakage); "
                 "an MAE close to the benchmark and a low correlation mean the model hardly remembers the actual values.\n")

    qual = df[df["kind"] == "qualitative"]
    lines.append("\n### Qualitative questions (distribution of answers per question)\n")
    for qid, g in qual.groupby("question_id"):
        counts = g["answer"].astype(str).str.strip().str.lower().value_counts().to_dict()
        lines.append(f"- `{qid}`：{counts}\n")
    return "".join(lines)


def recognition(path):
    df = pd.read_csv(path)
    df["guess_year"] = pd.to_numeric(df["guess_year"], errors="coerce")
    df["within_1y"] = (df["guess_year"] - df["true_year"]).abs() <= 1
    df["exact_year"] = df["guess_year"] == df["true_year"]

    lines = [f"\n## 3b Recognition of anonymised descriptions\n\nResult file: `{path.name}`\n"]
    lines.append(f"- Answers: {len(df)}; not readable: {int(df['guess_year'].isna().sum())}; "
                 f"call errors: {int(df['error'].notna().sum())}\n")
    tab = (df.groupby(["date", "version"])
             .agg(recognition_rate_1y=("within_1y", "mean"), exact_year=("exact_year", "mean"),
                  median_guess=("guess_year", "median"))
             .round(2).reset_index())
    lines.append("\n" + tab.to_markdown(index=False) + "\n")
    overall = df.groupby("version")["within_1y"].mean().round(2).to_dict()
    lines.append(f"\n**Overall recognition rate (±1 year)**: {overall}\n")
    lines.append("\n**How to read this (prereg_rules.md)**: anonymisation counts as effective only if the recognition rate is ≤ 50%. "
                 "If the numeric version is recognised often and the vague version clearly less often, step 4 uses the vague version.\n")
    return "".join(lines)


def main():
    mock = "--mock" in sys.argv
    text = "# Step 3 pre-checks: summary\n\n" + ("**Note: MOCK test data, no economic meaning.**\n\n" if mock else "")
    text += literature(newest("03a_literature_*.csv", mock))
    text += recognition(newest("03b_recognition_*.csv", mock))
    out = DIR / ("precheck_summary_MOCK.md" if mock else "precheck_summary.md")
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
