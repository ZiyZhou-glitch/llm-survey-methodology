"""
Step 3b (part 1): build the anonymized market descriptions for the 7 response dates.
No API calls. READ THE OUTPUT before running 03b_recognition.py.

Two versions per date:
  numeric : exact numbers (past 1-year and 3-year index change, CAPE, 10-year yield)
  vague   : the same information in words only

No year, no company names, no index names, no technology narrative (narrative is added in step 4).
Information uses the month of the response date (Shiller's monthly averages).

Input : data_raw/ie_data.xls
Output: data_processed/anon_contexts.csv
        data_processed/anon_contexts.md   (easy to read)

    python code/03b_build_contexts.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw" / "ie_data.xls"
OUT_CSV = ROOT / "data_processed" / "anon_contexts.csv"
OUT_MD = ROOT / "data_processed" / "anon_contexts.md"

DATES = [(1996, 3), (1996, 9), (1999, 3), (1999, 9), (2000, 3), (2001, 9), (2002, 3)]


def load_shiller():
    d = pd.read_excel(RAW, sheet_name="Data", header=None, skiprows=8).iloc[:, [0, 1, 6, 12]]
    d.columns = ["date", "price", "gs10", "cape"]
    d = d[pd.to_numeric(d["date"], errors="coerce").notna()].copy()
    # dates are decimals: 2000.01 = January, 2000.1 = October -> format with two decimals first
    s = d["date"].astype(float).map(lambda x: f"{x:.2f}")
    d["year"] = s.str[:4].astype(int)
    d["month"] = s.str[5:7].astype(int)
    for c in ["price", "gs10", "cape"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.reset_index(drop=True)


def words_return(r, horizon):
    if horizon == 1:
        bins = [(-1e9, -0.20, "fell sharply"), (-0.20, -0.05, "fell"),
                (-0.05, 0.05, "was roughly unchanged"), (0.05, 0.15, "rose moderately"),
                (0.15, 0.25, "rose strongly"), (0.25, 1e9, "rose very strongly")]
    else:
        bins = [(-1e9, -0.20, "fell sharply"), (-0.20, -0.05, "fell"),
                (-0.05, 0.05, "was roughly unchanged"), (0.05, 0.20, "rose modestly"),
                (0.20, 0.50, "rose substantially"), (0.50, 0.80, "rose by more than half"),
                (0.80, 1.20, "roughly doubled"), (1.20, 1e9, "more than doubled")]
    return next(text for lo, hi, text in bins if lo <= r < hi)


def words_cape(cape, hist):
    if cape >= 0.95 * hist.max():
        return "at or near the highest level ever recorded"
    ratio = cape / hist.mean()
    if ratio >= 1.5:
        return "far above its long-run historical average"
    if ratio >= 1.15:
        return "above its long-run historical average"
    if ratio >= 0.85:
        return "close to its long-run historical average"
    return "below its long-run historical average"


def words_rate(rate, past10):
    diff = rate - past10.mean()
    if diff <= -1.0:
        return "clearly lower than its average over the previous ten years"
    if diff < -0.25:
        return "somewhat lower than its average over the previous ten years"
    if diff <= 0.25:
        return "close to its average over the previous ten years"
    return "higher than its average over the previous ten years"


def main():
    d = load_shiller()
    rows = []
    for year, month in DATES:
        i = d.index[(d["year"] == year) & (d["month"] == month)][0]
        now = d.loc[i]
        r1 = now["price"] / d.loc[i - 12, "price"] - 1
        r3 = now["price"] / d.loc[i - 36, "price"] - 1
        hist = d.loc[:i, "cape"].dropna()
        past10 = d.loc[i - 119:i, "gs10"]

        numeric = (
            f"Over the past 12 months, the broad U.S. stock market index changed by {r1:+.0%}. "
            f"Over the past 3 years, it changed by {r3:+.0%}. "
            f"The cyclically adjusted price-earnings ratio (CAPE) of the market is {now['cape']:.1f}, "
            f"compared with a long-run historical average of about {hist.mean():.0f}. "
            f"The 10-year government bond yield is {now['gs10']:.1f}%."
        )
        vague = (
            f"Over the past 12 months, the broad U.S. stock market index {words_return(r1, 1)}. "
            f"Over the past 3 years, it {words_return(r3, 3)}. "
            f"The cyclically adjusted price-earnings ratio (CAPE) of the market is "
            f"{words_cape(now['cape'], hist)}. "
            f"The 10-year government bond yield is {words_rate(now['gs10'], past10)}."
        )
        for version, text in [("numeric", numeric), ("vague", vague)]:
            rows.append({
                "date": f"{year}-{month:02d}", "true_year": year, "true_month": month,
                "version": version, "context": text,
                "r1": round(r1, 4), "r3": round(r3, 4), "cape": round(now["cape"], 2),
                "cape_hist_mean": round(hist.mean(), 2), "gs10": now["gs10"],
                "gs10_10y_mean": round(past10.mean(), 2),
            })

    out = pd.DataFrame(rows)
    out.to_csv(OUT_CSV, index=False)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("# Anonymized market descriptions (step 3b)\n\n")
        f.write("Generated by code/03b_build_contexts.py from data_raw/ie_data.xls.\n\n")
        for date, g in out.groupby("date"):
            f.write(f"## {date}\n\n")
            for _, r in g.iterrows():
                f.write(f"**{r['version']}**: {r['context']}\n\n")
    print(f"saved {OUT_CSV}\nsaved {OUT_MD}")


if __name__ == "__main__":
    main()
