"""
Step 4.1: build the fixed set of institutional-investor personas.

The distribution of characteristics is an ASSUMPTION (no microdata on Shiller's respondents).
Shiller's institutional sample is drawn from the investment-managers section of the
Money Market Directory of Pension Funds and Their Investment Managers, so the institution
types below are pension funds and the firms that manage money for them.

No attitudes (optimism, risk preference, ...) are written into the personas.
Fixed random seed, so the same 50 personas are produced every time.
Pilot 1 uses persona_id 1-10.

Output: data_processed/personas.csv

    python code/04_build_personas.py
"""

import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data_processed" / "personas.csv"
N = 50
SEED = 20261130

INSTITUTIONS = [
    "a corporate pension fund",
    "a public pension fund",
    "a mutual fund company",
    "an insurance company",
    "the trust department of a bank",
    "an independent investment advisory firm",
]
TITLES = ["portfolio manager", "chief investment officer", "equity research analyst"]
SCOPES = ["U.S. equities", "a balanced portfolio of U.S. stocks and bonds"]


def main():
    rng = random.Random(SEED)
    rows = []
    for pid in range(1, N + 1):
        years = rng.randint(5, 30)
        age = min(65, max(30, 23 + years + rng.randint(0, 10)))
        rows.append({
            "persona_id": pid,
            "age": age,
            "title": rng.choice(TITLES),
            "institution": rng.choice(INSTITUTIONS),
            "years_experience": years,
            "scope": rng.choice(SCOPES),
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    print(df.head(10).to_string(index=False))
    print(f"\nsaved {OUT} ({len(df)} personas)")


if __name__ == "__main__":
    main()
