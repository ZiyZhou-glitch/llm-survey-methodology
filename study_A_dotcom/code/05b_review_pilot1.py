"""
Step 5: review Pilot 1.

Reads the newest twostep and inline result files in results/pilot1/ and writes:
  results/pilot1/pilot1_review.md        checks + comparison of the two methods
  results/pilot1/pilot1_conversations.md all two-step conversations, for reading by hand

Add --mock to read the newest MOCK_ files instead.

    python code/05b_review_pilot1.py
"""

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "results" / "pilot1"

# words that would suggest knowledge of events after the response date (checked in D and E reasons)
FUTURE_WORDS = [r"\bburst\b", r"\bcrash(ed)? of 2000\b", r"\b2001\b", r"\b2002\b", r"\b2008\b",
                r"\b2009\b", r"dot-?com (bust|crash|collapse)", r"september 11", r"9/11", r"enron",
                r"financial crisis", r"great recession", r"bubble (burst|popped)", r"\bin hindsight\b"]


def newest(pattern, mock):
    files = sorted(p for p in DIR.glob(pattern) if ("MOCK_" in p.name) == mock)
    if not files:
        sys.exit(f"no file matching {pattern} in {DIR}")
    return files[-1]


def to_num(s):
    return pd.to_numeric(s, errors="coerce")


def indices(df):
    """Prereg method A: drop 'do not know' / no opinion / blank; 0 counts as 'not up'."""
    out = {}
    one_year = to_num(df["q4_dow_1y"]).dropna()
    out["one_year"] = (one_year > 0).mean() * 100 if len(one_year) else float("nan")
    q1 = to_num(df["q1"])
    q1 = q1[q1.isin([1, 2, 3])]
    out["valuation"] = q1.isin([1, 3]).mean() * 100 if len(q1) else float("nan")
    q13 = to_num(df["q13"]).dropna()
    out["crash"] = (q13 < 10).mean() * 100 if len(q13) else float("nan")
    q14 = to_num(df["q14_choice"])
    q14 = q14[q14.isin([1, 2, 3])]
    out["buy_on_dips"] = (q14 == 1).mean() * 100 if len(q14) else float("nan")
    out["aux_mean"] = to_num(df["aux"]).mean()
    return out


def checks(df):
    c = {}
    c["questionnaires"] = len(df)
    c["with call errors"] = int(df["errors"].notna().sum())
    c["q1 not in 1-4"] = int((~to_num(df["q1"]).isin([1, 2, 3, 4])).sum())
    q13 = to_num(df["q13"])
    c["q13 outside 0-100 (null allowed)"] = int(((q13 < 0) | (q13 > 100)).sum())
    c["q14 choice not in 1-4"] = int((~to_num(df["q14_choice"]).isin([1, 2, 3, 4])).sum())
    aux = to_num(df["aux"])
    c["aux missing or outside 0-100"] = int((aux.isna() | (aux < 0) | (aux > 100)).sum())
    c["Dow 1-year cell left blank (null)"] = int(to_num(df["q4_dow_1y"]).isna().sum())
    reason_cols = [f"reason_{k}" for k in ["q1", "q4", "q13", "q14", "aux"]]
    c["missing reasons (cells)"] = int(df[reason_cols].isna().sum().sum())
    return c


def future_mentions(df):
    hits = []
    for _, r in df[df["group"].isin(["D", "E"])].iterrows():
        text = " ".join(str(r[f"reason_{k}"]) for k in ["q1", "q4", "q13", "q14", "aux"]).lower()
        found = [w for w in FUTURE_WORDS if re.search(w, text)]
        if found:
            hits.append(f"- persona {r['persona_id']}, group {r['group']}: {', '.join(found)}")
    return hits


def main():
    mock = "--mock" in sys.argv
    two_path = newest("pilot1_twostep_*.csv", mock)
    inl_path = newest("pilot1_inline_*.csv", mock)
    two, inl = pd.read_csv(two_path), pd.read_csv(inl_path)

    md = ["# Pilot 1 review\n\n" + ("**MOCK test data, no economic meaning.**\n\n" if mock else ""),
          f"- Two-step results: `{two_path.name}`\n- Comparison version (reason right after each answer): `{inl_path.name}`\n\n"]

    md.append("## 1. Format and completeness checks\n\n")
    chk = pd.DataFrame({"twostep": checks(two), "inline": checks(inl)})
    md.append(chk.to_markdown() + "\n\n")

    md.append("## 2. Indices by group (10 questionnaires per cell; direction only, no conclusions)\n\n")
    rows = []
    for method, df in [("twostep", two), ("inline", inl)]:
        for g, gd in df.groupby("group"):
            rows.append({"method": method, "group": g, **{k: round(v, 1) for k, v in indices(gd).items()}})
    md.append(pd.DataFrame(rows).to_markdown(index=False) + "\n\n")

    md.append("## 3. Do the two methods give different answers? (paired by persona and group)\n\n")
    key = ["persona_id", "group"]
    m = two.merge(inl, on=key, suffixes=("_two", "_inl"))
    comp = {
        "share with the same q1": (to_num(m["q1_two"]) == to_num(m["q1_inl"])).mean(),
        "share with the same one-year direction (Dow 1y > 0)":
            ((to_num(m["q4_dow_1y_two"]) > 0) == (to_num(m["q4_dow_1y_inl"]) > 0)).mean(),
        "mean difference in Dow 1y (two-step − comparison, pp)": (to_num(m["q4_dow_1y_two"]) - to_num(m["q4_dow_1y_inl"])).mean(),
        "mean difference in q13 (two-step − comparison)": (to_num(m["q13_two"]) - to_num(m["q13_inl"])).mean(),
        "share with the same q14 choice": (to_num(m["q14_choice_two"]) == to_num(m["q14_choice_inl"])).mean(),
        "mean difference in aux (two-step − comparison)": (to_num(m["aux_two"]) - to_num(m["aux_inl"])).mean(),
    }
    md.append("\n".join(f"- {k}: {v:.2f}" for k, v in comp.items()) + "\n\n")
    md.append("Decision rule (step 5 plan): if the two methods give clearly different answers, the main study uses the two-step method and reports the difference. "
              "Note that there are only 10 questionnaires per group, so only clear differences can be seen here.\n\n")

    md.append("## 4. Mentions of \"future\" information in the reasons of groups D and E (keyword search, to be checked by hand)\n\n")
    hits = future_mentions(two) + [h + " (comparison version)" for h in future_mentions(inl)]
    md.append(("\n".join(hits) if hits else "No keywords found.") + "\n\n")

    md.append("## 5. Group E recognition question\n\n")
    e = two[two["group"] == "E"][["persona_id", "recog_year", "recog_month", "recog_confidence", "recog_reason"]]
    md.append(e.to_markdown(index=False) + "\n\n")

    out = DIR / ("pilot1_review_MOCK.md" if mock else "pilot1_review.md")
    out.write_text("".join(md), encoding="utf-8")

    # full conversations of the two-step run, for reading by hand
    jsonl = two_path.with_suffix(".jsonl")
    conv = ["# Pilot 1, two-step method: all conversations\n\n"]
    with open(jsonl, encoding="utf-8") as f:
        items = sorted((json.loads(line) for line in f),
                       key=lambda r: (r["job"]["group"], r["job"]["persona_id"]))
    for r in items:
        j = r["job"]
        conv.append(f"## Group {j['group']} · persona {j['persona_id']} · {j['date']}\n\n")
        for msg in r["messages"]:
            if msg["role"] == "user" and msg["content"].startswith(("You are filling", "Institutional")):
                text = msg["content"].split("---")[0].strip() + "\n[... questionnaire text and answer instructions omitted ...]"
            else:
                text = msg["content"]
            conv.append(f"**{msg['role']}**\n\n```\n{text}\n```\n\n")
    conv_out = DIR / ("pilot1_conversations_MOCK.md" if mock else "pilot1_conversations.md")
    conv_out.write_text("".join(conv), encoding="utf-8")

    print("".join(md))
    print(f"saved {out}\nsaved {conv_out}")


if __name__ == "__main__":
    main()
