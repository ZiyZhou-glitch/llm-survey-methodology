"""
Step 1.3: reshape Yale/Shiller confidence indices and merge them into half-year waves.

Input : data_raw/yale_confidence_indices.xlsx   (raw monthly values, never modified)
Output: data_processed/yale_monthly_long_1995_2002.csv
        data_processed/yale_waves_1995_2002.csv

Decisions (2026-11-30, see data_log.md):
  - Waves = fixed half-years: H1 = Jan-Jun, H2 = Jul-Dec
  - No sample sizes available, so months are averaged with equal weight
  - Main version: average over all months with data
  - Robustness version: drop months whose value is exactly 0 or 100
    (these months most likely contain only one or two questionnaires)

Run from the project folder:  python code/01_prepare_yale.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw" / "yale_confidence_indices.xlsx"
OUT = ROOT / "data_processed"
START, END = "1995-01-01", "2002-12-31"

INDEX_NAMES = {
    "1-Year Confidence": "one_year",
    "Crash Confidence": "crash",
    "Buy-On-Dips Confidence": "buy_on_dips",
    "Valuation Confidence": "valuation",
}
SAMPLE_NAMES = {"Corporate": "institutional", "Individual": "individual"}


def read_raw(path):
    """Read the sheet: row 1 = index names (merged cells), row 2 = sample, data from row 4."""
    header = pd.read_excel(path, header=None, nrows=2)
    data = pd.read_excel(path, header=None, skiprows=3)

    # index names appear only above the first of each pair of columns: fill to the right
    index_row = header.iloc[0].ffill()
    sample_row = header.iloc[1]

    columns = ["date"]
    for j in range(1, data.shape[1]):
        columns.append((INDEX_NAMES[index_row[j]], SAMPLE_NAMES[sample_row[j]]))
    data.columns = columns
    data["date"] = pd.to_datetime(data["date"])
    return data


def to_long(data):
    long = data.melt(id_vars="date", var_name="key", value_name="value")
    long["index"] = long["key"].str[0]
    long["sample"] = long["key"].str[1]
    long = long.drop(columns="key").dropna(subset=["value"])

    long = long[(long["date"] >= START) & (long["date"] <= END)].copy()
    long["year"] = long["date"].dt.year
    long["month"] = long["date"].dt.month
    long["half"] = long["month"].apply(lambda m: "H1" if m <= 6 else "H2")
    long["wave"] = long["year"].astype(str) + long["half"]
    long["extreme"] = long["value"].isin([0, 100])

    cols = ["date", "year", "month", "half", "wave", "sample", "index", "value", "extreme"]
    return long[cols].sort_values(["sample", "index", "date"]).reset_index(drop=True)


def to_waves(long):
    def summarise(g):
        kept = g[~g["extreme"]]
        return pd.Series({
            "mean_all": g["value"].mean(),
            "n_months_all": len(g),
            "mean_excl_extreme": kept["value"].mean() if len(kept) else float("nan"),
            "n_months_excl_extreme": len(kept),
            "n_extreme_months": int(g["extreme"].sum()),
            "months_used": " ".join(f"{m:02d}" for m in g["month"]),
        })

    waves = (long.groupby(["sample", "index", "wave"], sort=True)
                 .apply(summarise, include_groups=False)
                 .reset_index())
    waves["diff_all_minus_excl"] = waves["mean_all"] - waves["mean_excl_extreme"]
    for c in ["mean_all", "mean_excl_extreme", "diff_all_minus_excl"]:
        waves[c] = waves[c].round(2)
    return waves


def main():
    OUT.mkdir(exist_ok=True)
    data = read_raw(RAW)
    long = to_long(data)
    waves = to_waves(long)

    long.to_csv(OUT / "yale_monthly_long_1995_2002.csv", index=False, date_format="%Y-%m-%d")
    waves.to_csv(OUT / "yale_waves_1995_2002.csv", index=False)
    print(f"monthly rows: {len(long)}, wave rows: {len(waves)}")


if __name__ == "__main__":
    main()
