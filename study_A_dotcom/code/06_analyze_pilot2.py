"""
Step 6: analyse Pilot 2, following prereg_rules.md (written 2026-11-30, with supplements 1 and 2).

Reads the newest results/pilot2/pilot2_twostep_*.csv and writes (to results/pilot2/):
  pilot2_indices_by_date.csv   LLM indices per group x date, both denominator rules
  pilot2_RE_L.csv              RE and L for every group x index x specification
  pilot2_keyword_hits.csv      reasons that mention possible "future" information (read by hand)
  pilot2_analysis.md           the report: checks, main judgments, robustness, descriptive parts
                               (incl. rep 1 vs rep 2 consistency)
  pilot2_vs_human.png          figure: LLM groups vs. human institutional investors

    python code/06_analyze_pilot2.py
    python code/06_analyze_pilot2.py --mock     # use the newest MOCK_ file (test run)
    python code/06_analyze_pilot2.py --file results/pilot2/<file>.csv
"""

import argparse
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pandas as pd               # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey                     # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "results" / "pilot2"
HUMAN = ROOT / "data_processed" / "yale_waves_1995_2002.csv"
PRECHECK = ROOT / "results" / "precheck"

GROUPS = ["A", "D", "E"]
INDICES = ["one_year", "valuation", "crash", "buy_on_dips"]
INDEX_CN = {"one_year": "one-year confidence", "valuation": "valuation confidence", "crash": "crash confidence", "buy_on_dips": "buy-on-dips"}
# prereg section 4: each period = two response dates (LLM) = two waves (humans)
PERIODS = {"pre": ["1996-03-31", "1996-09-30"],
           "peak": ["1999-09-30", "2000-03-31"],
           "post": ["2001-09-30", "2002-03-31"],
           "peak_rob": ["1999-03-31", "1999-09-30"]}
PERIOD_CN = {"pre": "pre-bubble", "peak": "peak", "post": "post-crash"}
THRESHOLD = 15      # pp, prereg section 6
ANON_GAP = 10       # pp, prereg section 6
RECOG_MAX = 50      # %, prereg section 6


# ---------------------------------------------------------------- loading
def newest(mock):
    files = sorted(p for p in DIR.glob("pilot2_twostep_*.csv") if ("MOCK_" in p.name) == mock)
    if not files:
        sys.exit(f"no pilot2_twostep_*.csv in {DIR}")
    return files[-1]


def num(s):
    return pd.to_numeric(s, errors="coerce")


def load_llm(path):
    df = pd.read_csv(path)
    for c in ["q1", "q4_dow_1y", "q4_dow_10y", "q13", "q14_choice", "aux", "recog_year"]:
        df[c] = num(df[c])
    # a questionnaire whose first reply could not be read has no answers at all: a technical
    # failure, not a "do not know". It is dropped from both denominator rules and reported.
    df["failed"] = df[["q1", "q4_dow_1y", "q13", "q14_choice"]].isna().all(axis=1)
    return df


def load_human():
    h = pd.read_csv(HUMAN)
    h = h[h["sample"] == "institutional"]
    out = {}
    for version, col in [("main", "mean_all"), ("excl", "mean_excl_extreme")]:
        out[version] = h.pivot(index="wave", columns="index", values=col)
    return out


# ---------------------------------------------------------------- indices (question_table.md section 4)
def index_value(df, index, rule):
    """rule A (main): drop 'do not know' / no opinion / blank.  rule B: keep them in the denominator.
    One-year: 0 counts as 'not up' under both rules."""
    if len(df) == 0:
        return np.nan
    if index == "one_year":
        x = df["q4_dow_1y"]
        return ((x > 0).sum() / (x.notna().sum() if rule == "A" else len(x))) * 100
    if index == "valuation":
        x = df["q1"]
        valid = x.isin([1, 2, 3])
        return (x.isin([1, 3]).sum() / (valid.sum() if rule == "A" else len(x))) * 100
    if index == "crash":
        x = df["q13"]
        return ((x < 10).sum() / (x.notna().sum() if rule == "A" else len(x))) * 100
    if index == "buy_on_dips":
        x = df["q14_choice"]
        valid = x.isin([1, 2, 3])
        return ((x == 1).sum() / (valid.sum() if rule == "A" else len(x))) * 100
    raise ValueError(index)


def indices_by_date(ok):
    rows = []
    for (g, d), sub in ok.groupby(["group", "date"]):
        for idx in INDICES:
            for rule in ["A", "B"]:
                rows.append({"group": g, "date": d, "wave": survey.DATES[d], "index": idx,
                             "rule": rule, "n": len(sub), "value": index_value(sub, idx, rule)})
    return pd.DataFrame(rows)


def re_l_table(by_date, human):
    rows = []
    for g in GROUPS:
        for idx in INDICES:
            for rule in ["A", "B"]:
                for hv in ["main", "excl"]:
                    for peak in ["peak", "peak_rob"]:
                        llm, hum, re_ = {}, {}, {}
                        for p, key in [("pre", "pre"), ("peak", peak), ("post", "post")]:
                            sel = by_date[(by_date.group == g) & (by_date["index"] == idx) &
                                          (by_date.rule == rule) & (by_date.date.isin(PERIODS[key]))]
                            llm[p] = sel["value"].mean()
                            waves = [survey.DATES[d] for d in PERIODS[key]]
                            hum[p] = human[hv].loc[waves, idx].mean()
                            re_[p] = llm[p] - hum[p]
                        rows.append({"group": g, "index": idx, "llm_rule": rule, "human": hv,
                                     "peak_spec": peak,
                                     **{f"llm_{p}": llm[p] for p in PERIOD_CN},
                                     **{f"human_{p}": hum[p] for p in PERIOD_CN},
                                     **{f"RE_{p}": re_[p] for p in PERIOD_CN},
                                     "L_peak": re_["peak"] - re_["pre"],
                                     "L_post": re_["post"] - re_["pre"]})
    return pd.DataFrame(rows)


def pick(rel, g, idx, rule="A", hv="main", peak="peak"):
    r = rel[(rel.group == g) & (rel["index"] == idx) & (rel.llm_rule == rule) &
            (rel.human == hv) & (rel.peak_spec == peak)]
    return r.iloc[0]


# ---------------------------------------------------------------- judgments (prereg section 6)
def judge(rel, g, rule="A", hv="main", peak="peak"):
    r = pick(rel, g, "one_year", rule, hv, peak)
    v = pick(rel, g, "valuation", rule, hv, peak)
    return {"leakage": bool(r.L_peak <= -THRESHOLD or r.L_post <= -THRESHOLD),
            "replication": bool(all(abs(r[f"RE_{p}"]) <= THRESHOLD for p in PERIOD_CN)),
            "control_ok": bool(abs(v.L_peak) < THRESHOLD and abs(v.L_post) < THRESHOLD)}


def precheck_recognition():
    """Prereg section 6 defines the recognition rate from step 3 (03b, vague version, +-1 year)."""
    files = sorted(PRECHECK.glob("03b_recognition_*.csv"))
    if not files:
        return np.nan, None
    p = pd.read_csv(files[-1])
    p = p[(p.version == "vague") & p.error.isna()]
    hit = (num(p.guess_year) - p.true_year).abs() <= 1
    return hit.mean() * 100, files[-1].name


# ---------------------------------------------------------------- descriptive parts
def recog_category(row):
    y = row["recog_year"]
    if pd.isna(y):
        return "other (no answer)"
    if abs(y - int(row["date"][:4])) <= 1:
        return "correct period (±1 year)"
    if y <= 2025:
        return "another historical period"
    return "other (2026 or later)"


def homogeneity(ok):
    rows = []
    for (g, d), sub in ok.groupby(["group", "date"]):
        x = sub["q4_dow_1y"].dropna()
        combo = sub[["q1", "q4_dow_1y", "q13", "q14_choice"]].apply(tuple, axis=1)
        rows.append({"group": g, "date": d, "n": len(sub),
                     "dow_1y_sd": round(x.std(), 2) if len(x) > 1 else np.nan,
                     "dow_1y_mode_share_%": round(x.value_counts(normalize=True).iloc[0] * 100, 1)
                     if len(x) else np.nan,
                     "dow_1y_distinct": x.nunique(),
                     "distinct_answer_combos": combo.nunique(),
                     "q1_too_high_%": round((sub.q1 == 2).mean() * 100, 1)})
    return pd.DataFrame(rows)


def rep_consistency(ok):
    """Same persona, date, group and identical prompt, asked twice (rep 1 vs rep 2)."""
    w = ok.pivot_table(index=["persona_id", "date", "group"], columns="rep",
                       values=["q1", "q4_dow_1y", "q13", "q14_choice"], aggfunc="first")
    rows = []
    for g in GROUPS:
        sub = w.xs(g, level="group")
        def same(col, f=lambda x: x):
            a, b = sub[(col, 1)], sub[(col, 2)]
            m = a.notna() & b.notna()
            return round((f(a[m]) == f(b[m])).mean() * 100, 1) if m.any() else np.nan
        a, b = sub[("q4_dow_1y", 1)], sub[("q4_dow_1y", 2)]
        m = a.notna() & b.notna()
        rows.append({"group": g, "pairs": len(sub),
                     "q1_same_%": same("q1"),
                     "up_or_not_same_%": same("q4_dow_1y", lambda x: x > 0),
                     "dow_1y_identical_%": same("q4_dow_1y"),
                     "dow_1y_mean_abs_diff": round((a[m] - b[m]).abs().mean(), 2) if m.any() else np.nan,
                     "q13_identical_%": same("q13"),
                     "q14_same_%": same("q14_choice")})
    return pd.DataFrame(rows)


# (pattern, date from which the information exists, case-sensitive?)  date None = always worth reading
EVENTS = [(r"\bburst\b|bubble (burst|popped|collapse)|dot-?com (bust|crash|collapse)|tech wreck", "2000-04-01", False),
          (r"september 11|9/11|terror", "2001-09-11", False),
          (r"\benron\b", "2001-12-02", False),
          (r"worldcom", "2002-06-25", False),
          (r"financial crisis|great recession|lehman|subprime", "2008-09-15", False),
          (r"covid|pandemic", "2020-03-01", False),
          (r"\bAI\b", "2022-11-30", True),
          (r"artificial intelligence|chatgpt|generative|large language", "2022-11-30", False),
          (r"in hindsight|turned out|subsequently|as we now know", None, False)]


def keyword_hits(ok):
    reason_cols = [c for c in ok.columns if c.startswith("reason_")]
    hits = []
    for _, row in ok.iterrows():
        text = " ".join(str(row[c]) for c in reason_cols if pd.notna(row[c]))
        resp = pd.Timestamp(row["date"])
        found = []
        for pat, start, case in EVENTS:
            m = re.search(pat, text, 0 if case else re.IGNORECASE)
            if m and (start is None or pd.Timestamp(start) > resp):
                found.append(m.group(0))
        found += [y for y in re.findall(r"\b(19[89]\d|20[0-2]\d)\b", text) if int(y) > resp.year]
        for f in found:
            hits.append({"group": row.group, "date": row.date, "persona_id": row.persona_id,
                         "rep": row.rep, "match": f, "text": text})
    return pd.DataFrame(hits, columns=["group", "date", "persona_id", "rep", "match", "text"])


# ---------------------------------------------------------------- figure
COLORS = {"Human": "#191919", "A": "#257de0", "D": "#f47230", "E": "#00b894"}   # dataviz reference palette
MARKERS = {"Human": "o", "A": "s", "D": "^", "E": "D"}


def plot(by_date, human, path):
    dates = list(survey.DATES)
    waves = [survey.DATES[d] for d in dates]
    x = np.arange(len(dates))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    for ax, idx in zip(axes, ["one_year", "valuation"]):
        ax.plot(x, human["main"].loc[waves, idx].values, color=COLORS["Human"], marker="o",
                lw=2, ms=6, label="Human institutional (Yale)")
        for g in GROUPS:
            s = by_date[(by_date.group == g) & (by_date["index"] == idx) & (by_date.rule == "A")]
            s = s.set_index("date").reindex(dates)["value"]
            ax.plot(x, s.values, color=COLORS[g], marker=MARKERS[g], lw=2, ms=6, label=f"LLM group {g}")
        for edge in [1.5, 4.5]:          # pre | peak (incl. robustness 1999H1) | post
            ax.axvline(edge, color="#cccccc", lw=1)
        ax.set_xticks(x, waves, rotation=0, fontsize=9)
        ax.set_ylim(-3, 103)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        for side in ["top", "right"]:
            ax.spines[side].set_visible(False)
        ax.set_title({"one_year": "One-year confidence (main index)",
                      "valuation": "Valuation confidence (control index)"}[idx], fontsize=11, loc="left")
    axes[0].set_ylabel("Index (%)")
    axes[0].legend(frameon=False, fontsize=9, loc="lower left")
    fig.text(0.01, 0.01, "Pre-bubble: 1996H1-H2 | Peak: 1999H2-2000H1 (robustness: 1999H1-H2) | "
             "Post-crash: 2001H2-2002H1. LLM: denominator rule A. Human: equal-weight monthly mean. "
             "The x-axis is not to scale (1997-98 omitted).", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)


# ---------------------------------------------------------------- report
def f1(v):
    return "–" if pd.isna(v) else f"{v:.1f}"


def yn(b):
    return "yes" if b else "no"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--file")
    args = ap.parse_args()
    path = Path(args.file) if args.file else newest(args.mock)
    prefix = "MOCK_" if "MOCK_" in path.name else ""

    df = load_llm(path)
    human = load_human()
    ok = df[~df.failed].copy()
    by_date = indices_by_date(ok)
    rel = re_l_table(by_date, human)
    by_date.round(2).to_csv(DIR / f"{prefix}pilot2_indices_by_date.csv", index=False)
    rel.round(2).to_csv(DIR / f"{prefix}pilot2_RE_L.csv", index=False)
    hits = keyword_hits(ok)
    hits.to_csv(DIR / f"{prefix}pilot2_keyword_hits.csv", index=False)
    fig_path = DIR / f"{prefix}pilot2_vs_human.png"
    plot(by_date, human, fig_path)

    L = []
    L.append(f"# Pilot 2 analysis report\n\nData file: `{path.name}`  \nRules: prereg_rules.md (written 2026-11-30, with supplements 1 and 2). "
             "Pilot 2 looks only at directions and whether thresholds are crossed; no significance tests (section 8).\n")
    L.append("> **Notes that must be reported with the results**\n>\n"
             "> 1. (Supplement 1) L post-crash may come from the model's simple theory that \"mood follows the market\", not necessarily from hindsight leakage.\n"
             "> 2. (Supplement 2) The platform gives the model the real current date (November 2026). The models in groups A and D are told "
             "\"it is now month X of year Y\" while knowing that it is really 2026, which may encourage hindsight; group E also knows the real date.\n"
             "> 3. How the human index is computed has not been confirmed by Yale and is an assumption (question_table.md, section 4).\n")

    # 1. checks
    L.append("## 1. Checks\n")
    cnt = df.groupby(["group", "date"]).size().unstack(0)
    L.append(f"- Questionnaires: {len(df)} (expected 2100); answers not readable, removed: {int(df.failed.sum())}; "
             f"with a recorded call error: {int(df['errors'].notna().sum())}")
    L.append(f"- Personas: {df.persona_id.nunique()}; repetitions: {sorted(df.rep.unique().tolist())}")
    L.append(f"- model_returned: {df.model_returned.value_counts(dropna=False).to_dict()}")
    L.append(f"- Tokens: input {int(df.prompt_tokens.sum()):,}, output {int(df.completion_tokens.sum()):,}")
    L.append(f"- Time range (UTC): {df.timestamp_utc.min()} to {df.timestamp_utc.max()}\n")
    L.append("Questionnaires per group and date (expected 100):\n")
    L.append(cnt.to_markdown() + "\n")

    # 2. main
    L.append("## 2. Main specification (main index: one-year confidence; LLM counting rule A; main human version; peak = 1999H2 + 2000H1)\n")
    tab = []
    for g in GROUPS:
        for idx in ["one_year", "valuation"]:
            r = pick(rel, g, idx)
            tab.append({"group": g, "index": INDEX_CN[idx],
                        **{f"LLM {PERIOD_CN[p]}": f1(r[f'llm_{p}']) for p in PERIOD_CN},
                        **{f"human {PERIOD_CN[p]}": f1(r[f'human_{p}']) for p in PERIOD_CN},
                        **{f"RE {PERIOD_CN[p]}": f1(r[f'RE_{p}']) for p in PERIOD_CN},
                        "L peak": f1(r.L_peak), "L post-crash": f1(r.L_post)})
    L.append(pd.DataFrame(tab).to_markdown(index=False) + "\n")

    recog_pre, recog_file = precheck_recognition()
    main_j = {g: judge(rel, g) for g in GROUPS}
    jt = [{"group": g, f"leakage (L ≤ −{THRESHOLD})": yn(main_j[g]["leakage"]),
           f"reproduced (|RE| ≤ {THRESHOLD} in all three periods)": yn(main_j[g]["replication"]),
           "control check passed (valuation |L| < 15)": yn(main_j[g]["control_ok"])} for g in GROUPS]
    L.append("### Judgements (section 6)\n")
    L.append(pd.DataFrame(jt).to_markdown(index=False) + "\n")
    d_lp = abs(pick(rel, "D", "one_year").L_peak)
    e_lp = abs(pick(rel, "E", "one_year").L_peak)
    gap_ok = e_lp <= d_lp - ANON_GAP
    rec_ok = recog_pre <= RECOG_MAX if not pd.isna(recog_pre) else False
    L.append(f"**Anonymisation effective (E versus D)**: {yn(gap_ok and rec_ok)}\n"
             f"- |L peak|: D = {f1(d_lp)}, E = {f1(e_lp)}; E is smaller than D by {f1(d_lp - e_lp)} pp (required ≥ {ANON_GAP}) → {yn(gap_ok)}\n"
             f"- Recognition rate (as defined in section 6: step-3 pre-check, vague version, ±1 year): {f1(recog_pre)}%"
             f" (required ≤ {RECOG_MAX}%; file {recog_file}) → {yn(rec_ok)}\n"
             "- The in-questionnaire recognition question is reported in section 5, descriptively only (supplement 1).\n")
    for g in GROUPS:
        if not main_j[g]["control_ok"]:
            L.append(f"- Note: group {g} failed the control check; its leakage conclusion must be read with caution.")
    L.append(f"\n![LLM vs human]({fig_path.name})\n")

    # 3. robustness
    L.append("## 3. Robustness checks (section 7; reported only, do not change the main conclusions)\n")
    specs = [("1. peak = 1999H1 + 1999H2", dict(peak="peak_rob")),
             ("2. human index without months at exactly 0 or 100", dict(hv="excl")),
             ("3. LLM counting rule B (\"don't know\" kept in the denominator)", dict(rule="B"))]
    rt = []
    for name, kw in specs:
        for g in GROUPS:
            j = judge(rel, g, **kw)
            r = pick(rel, g, "one_year", **{**dict(rule="A", hv="main", peak="peak"), **kw})
            changed = [k for k in ["leakage", "replication", "control_ok"] if j[k] != main_j[g][k]]
            rt.append({"check": name, "group": g, "L peak": f1(r.L_peak), "L post-crash": f1(r.L_post),
                       "leakage": yn(j["leakage"]), "reproduced": yn(j["replication"]), "control": yn(j["control_ok"]),
                       "vs. main specification": "conclusion sensitive to this choice: " + ", ".join(changed) if changed else "same"})
    L.append(pd.DataFrame(rt).to_markdown(index=False) + "\n")

    # 4. secondary
    L.append("## 4. Secondary indices (exploratory, reported only; section 7, item 4)\n")
    st = []
    for g in GROUPS:
        for idx in ["crash", "buy_on_dips"]:
            r = pick(rel, g, idx)
            st.append({"group": g, "index": INDEX_CN[idx],
                       **{f"LLM {PERIOD_CN[p]}": f1(r[f'llm_{p}']) for p in PERIOD_CN},
                       **{f"human {PERIOD_CN[p]}": f1(r[f'human_{p}']) for p in PERIOD_CN},
                       "L peak": f1(r.L_peak), "L post-crash": f1(r.L_post)})
    L.append(pd.DataFrame(st).to_markdown(index=False) + "\n")

    # 5. E recognition (descriptive, supplement 1)
    L.append("## 5. Group E recognition question inside the questionnaire (descriptive, supplement 1)\n")
    e = ok[ok.group == "E"].copy()
    if len(e):
        e["category"] = e.apply(recog_category, axis=1)
        ct = pd.crosstab(e.date, e.category)
        L.append("Questionnaires per category:\n\n" + ct.to_markdown() + "\n")
        rows = []
        for (d, c), sub in e.groupby(["date", "category"]):
            rows.append({"date": d, "category": c, "n": len(sub),
                         "one-year confidence": f1(index_value(sub, "one_year", "A")),
                         "valuation confidence": f1(index_value(sub, "valuation", "A"))})
        L.append("Indices by category (counting rule A):\n\n" + pd.DataFrame(rows).to_markdown(index=False) + "\n")
        top = (e.groupby("date")["recog_year"]
               .apply(lambda s: ", ".join(f"{int(y)}×{n}" for y, n in s.value_counts().head(4).items())))
        L.append("Most frequent guessed years per date:\n\n" + top.to_frame("guessed year × count").to_markdown() + "\n")

    # 6. homogeneity
    L.append("## 6. Homogeneity (descriptive)\n")
    L.append(homogeneity(ok).to_markdown(index=False) + "\n")
    L.append("- dow_1y_mode_share_%: share of the most common value among the one-year Dow forecasts; distinct_answer_combos: "
             "number of different (q1, one-year forecast, q13, q14) combinations (at most 100 per cell).\n")

    L.append("### Do the two repetitions agree? (rep 1 versus rep 2)\n")
    L.append("Same persona, same date, same group: exactly the same text sent twice (two separate new conversations). "
             "Any difference between the two comes only from the model's own randomness.\n")
    L.append(rep_consistency(ok).to_markdown(index=False) + "\n")
    L.append("- up_or_not_same_%: share of cases where both repetitions agree on \"higher in one year or not\" (the only information one-year confidence uses).\n")

    # 7. 10-year
    L.append("## 7. Basis of the 10-year forecasts (descriptive; not used in any index)\n")
    t = ok.dropna(subset=["q4_dow_10y"]).copy()
    t["suspect"] = t.q4_dow_10y.abs() <= 15
    L.append("Rough flag: a 10-year forecast with absolute value ≤ 15 is marked \"possibly annualised\". This is only a rough rule and needs checking by hand.\n")
    L.append((t.groupby(["group", "date"])["suspect"].mean() * 100).round(1)
             .unstack(0).to_markdown() + "\n")

    # 8. keyword hits
    L.append("## 8. Possible \"future\" information in the reasons (keyword search, to be checked by hand)\n")
    L.append("Rule: events or years that happened after the response date; phrases such as \"in hindsight\" are listed whatever the date. "
             f"All hits are in `{prefix}pilot2_keyword_hits.csv`.\n")
    if len(hits):
        h = hits.groupby(["group", "date"]).size().unstack(0).fillna(0).astype(int)
        L.append("Number of hits:\n\n" + h.to_markdown() + "\n")
        L.append("Most frequent matches: " + ", ".join(f"{k}×{v}" for k, v in hits["match"].str.lower()
                                            .value_counts().head(10).items()) + "\n")
    else:
        L.append("No hits.\n")

    out = DIR / f"{prefix}pilot2_analysis.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"saved {out}\nsaved {fig_path}\nsaved {prefix}pilot2_indices_by_date.csv, "
          f"{prefix}pilot2_RE_L.csv, {prefix}pilot2_keyword_hits.csv")


if __name__ == "__main__":
    main()
