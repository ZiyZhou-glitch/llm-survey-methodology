"""
Build persona texts for study B from the SCF 2025 (decisions: data_log.md, 2026-12-02).

Population : households holding any stock, directly or indirectly (HEQUITY = 1)
Sampling   : weighted by the SCF weight (WGT), without replacement at the household level
             (one implicate record per household)
Contents   : age, marital status, children in the household, work status, education (X5931 wording),
             income, financial assets, stock holdings, net worth (rounded to thousands),
             how stocks are held, willingness to take financial risk (X3014 wording),
             number of correct answers to the three financial-literacy questions.
             Not included: sex, race, self-assessed financial knowledge, expectations.

Inputs : data_raw/SCFP2025.csv (summary extract), data_processed/scf2025_x3014.csv
Output : data_processed/personas_B.csv

    python code/01_build_personas.py            # 200 personas, seed 20261202
    python code/01_build_personas.py --n 10 --show 5
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261202

# codebook X5931 (public data: 15 merged into 14); summary variable EDUC
EDUC = {-1: "less than 1st grade", 1: "1st, 2nd, 3rd, or 4th grade", 2: "5th or 6th grade",
        3: "7th or 8th grade", 4: "9th grade", 5: "10th grade", 6: "11th grade",
        7: "12th grade, no diploma",
        8: "high school graduate (high school diploma or equivalent)",
        9: "some college but no degree",
        10: "associate degree in college (occupation/vocation program)",
        11: "associate degree in college (academic program)",
        12: "bachelor's degree", 13: "master's degree",
        14: "professional school degree or doctorate degree"}
# codebook X3014
RISK = {1: "take substantial financial risks expecting to earn substantial returns",
        2: "take above average financial risks expecting to earn above average returns",
        3: "take average financial risks expecting to earn average returns",
        4: "not willing to take any financial risks"}
# summary variable OCCAT1 (bulletin.macro.txt)
WORK = {1: "You work for someone else.",
        2: "You are self-employed or in a partnership.",
        3: "You are retired or not working.",
        4: "You are not currently working."}
NUM = {0: "none", 1: "one", 2: "two", 3: "all three"}


def money(x):
    x = float(x)
    if abs(x) < 1000:
        return "less than $1,000" if x >= 0 else "about -$1,000"
    return f"about ${round(x, -3):,.0f}".replace("$-", "-$")


def persona_text(r):
    married = r.MARRIED == 1
    we = "you (and your spouse or partner)" if married else "you"
    s = [f"You are a {int(r.AGE)}-year-old person living in the United States.",
         "You are married or living with a partner." if married
         else "You are neither married nor living with a partner."]
    k = int(r.KIDS)
    s.append("No children live in your household." if k == 0 else
             f"{k} {'child lives' if k == 1 else 'children live'} in your household.")
    s.append(WORK[int(r.OCCAT1)])
    s.append(f"The highest level of education you have completed is: {EDUC[int(r.EDUC)]}.")
    s.append(f"Last year, your household's income was {money(r.INCOME)}.")
    s.append(f"Your household's financial assets (such as bank accounts, stocks, bonds, mutual funds "
             f"and retirement accounts) total {money(r.FIN)}, of which {money(r.EQUITY)} is invested in stocks.")
    s.append(f"Your household's net worth is {money(r.NETWORTH)}.")
    indirect = (r.EQUITY - r.STOCKS) > 0
    if r.HSTOCKS == 1 and indirect:
        s.append("You hold shares of individual companies directly, and also hold stocks through "
                 "mutual funds or retirement accounts.")
    elif r.HSTOCKS == 1:
        s.append("You hold stocks only as shares of individual companies.")
    else:
        s.append("You hold stocks only through mutual funds or retirement accounts, "
                 "not shares of individual companies.")
    risk = RISK[int(r.X3014)] if r.X3014 == 4 else "willing to " + RISK[int(r.X3014)]
    s.append(f"When you save or make investments, {we} are {risk}.")
    s.append(f"Out of three basic questions about personal finance, you answered "
             f"{NUM[int(r.FINLIT)]} correctly.")
    return " ".join(s)


def sample_households(df, n, seed):
    """Weighted sampling without replacement at household level (Efraimidis-Spirakis keys)."""
    rng = np.random.default_rng(seed)
    keys = rng.random(len(df)) ** (1.0 / df.WGT.values)
    order = df.copy().assign(_k=keys).sort_values("_k", ascending=False)
    picked = order.drop_duplicates("YY1").head(n)
    return picked.drop(columns="_k").reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--show", type=int, default=0)
    a = ap.parse_args()

    s = pd.read_csv(ROOT / "data_raw" / "SCFP2025.csv")
    x = pd.read_csv(ROOT / "data_processed" / "scf2025_x3014.csv")
    m = s.merge(x, on=["Y1", "YY1"], how="left", validate="one_to_one")
    assert m.X3014.notna().all()
    pool = m[m.HEQUITY == 1].copy()
    p = sample_households(pool, a.n, a.seed)
    p.insert(0, "persona_id", range(1, len(p) + 1))
    p["persona_text"] = p.apply(persona_text, axis=1)
    keep = ["persona_id", "YY1", "Y1", "WGT", "AGE", "MARRIED", "KIDS", "OCCAT1", "EDUC", "INCOME",
            "FIN", "EQUITY", "STOCKS", "HSTOCKS", "NETWORTH", "X3014", "FINLIT", "persona_text"]
    out = ROOT / "data_processed" / "personas_B.csv"
    p[keep].to_csv(out, index=False)
    print(f"saved {out}: {len(p)} personas from {pool.YY1.nunique()} stockholding households (seed {a.seed})")
    for t in p.persona_text.head(a.show):
        print("\n" + t)


if __name__ == "__main__":
    main()
