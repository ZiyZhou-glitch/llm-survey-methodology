"""
Extract the financial-risk question (X3014) from the SCF 2025 full public data set,
because the summary extract only keeps X3014 = 1 (YESFINRISK) and X3014 = 4 (NOFINRISK).

Input : data_raw/p25i6.dta           (Full Public Data Set, Stata; ~221 MB, not kept in the repo)
Output: data_processed/scf2025_x3014.csv   (columns Y1, YY1, X3014)

    python code/00_extract_scf_risk.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_stata(ROOT / "data_raw" / "p25i6.dta", convert_categoricals=False,
                  columns=["y1", "yy1", "x3014"])
d.columns = ["Y1", "YY1", "X3014"]
out = ROOT / "data_processed" / "scf2025_x3014.csv"
out.parent.mkdir(exist_ok=True)
d.to_csv(out, index=False)
print(f"saved {out} ({len(d)} rows); X3014 counts:", d.X3014.value_counts().sort_index().to_dict())
