"""
Step 7 diagnostic: is group D's drop at the peak caused by the date or by the restriction sentence?
Rules: prereg_rules.md, supplement 3 (written before the diagnostic was run).

Reads
  results/pilot2/pilot2_twostep_*.csv       groups A, D, E (Pilot 2, unchanged)
  results/diag_d0/diag_d0_twostep_*.csv     group D0 = D without the restriction sentence (700)
  results/diag_anchor/diag_anchor_twostep_*.csv   group D at 1999-09-30 again (100), drift check
Writes (results/diag_d0/)
  diag_analysis.md, diag_one_year.png, diag_indices_by_date.csv, diag_RE_L.csv, diag_keyword_hits.csv

    python code/07_analyze_diagnostic.py
    python code/07_analyze_diagnostic.py --mock     # newest MOCK_ files (test run)
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pandas as pd               # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import survey                     # noqa: E402

# reuse the Pilot 2 analysis functions, so every index is computed exactly the same way
spec = importlib.util.spec_from_file_location("a6", HERE / "06_analyze_pilot2.py")
a6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a6)
a6.GROUPS = ["A", "D", "D0", "E"]

ROOT = HERE.parents[0]
OUT = ROOT / "results" / "diag_d0"
THRESHOLD = 15
D_1999_09_PILOT2 = 40.0          # group D, 1999-09-30, Pilot 2 (supplement 3, anchor rule)
D_PEAK_PILOT2 = 39.0             # group D, peak period, Pilot 2 (supplement 3, rule for delta)


def newest(folder, pattern, mock):
    files = sorted(p for p in (ROOT / "results" / folder).glob(pattern) if ("MOCK_" in p.name) == mock)
    if not files:
        sys.exit(f"no file matching {pattern} in results/{folder}")
    return files[-1]


def f1(v):
    return "–" if pd.isna(v) else f"{v:.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()
    prefix = "MOCK_" if args.mock else ""

    p2_path = newest("pilot2", "pilot2_twostep_*.csv", args.mock)
    d0_path = newest("diag_d0", "diag_d0_twostep_*.csv", args.mock)
    an_path = newest("diag_anchor", "diag_anchor_twostep_*.csv", args.mock)
    p2, d0, anchor = a6.load_llm(p2_path), a6.load_llm(d0_path), a6.load_llm(an_path)
    d0 = d0[d0.group == "D0"]
    anchor = anchor[(anchor.group == "D") & (anchor.date == "1999-09-30")]
    allg = pd.concat([p2, d0], ignore_index=True)
    ok = allg[~allg.failed].copy()

    human = a6.load_human()
    by_date = a6.indices_by_date(ok)
    rel = a6.re_l_table(by_date, human)
    by_date.round(2).to_csv(OUT / f"{prefix}diag_indices_by_date.csv", index=False)
    rel.round(2).to_csv(OUT / f"{prefix}diag_RE_L.csv", index=False)
    hits = a6.keyword_hits(ok[ok.group == "D0"])
    hits.to_csv(OUT / f"{prefix}diag_keyword_hits.csv", index=False)

    L = ["# Diagnostic: does group D's drop at the peak come from the date or from the extra instruction?\n",
         f"Data: `{p2_path.name}` (A, D, E); `{d0_path.name}` (D0); `{an_path.name}` (group D safety check)  \n"
         "Rules: prereg_rules.md, supplement 3 (written before the diagnostic was run).\n",
         "> D0 = group D without the sentence \"Do not reference or rely on any events or developments that occurred after "
         "this date.\"; all other text is identical.\n>\n"
         "> This hypothesis came from the Pilot 2 results; the rules of the diagnostic itself were written before its data were seen. "
         "The limitation of supplement 2 (the model knows the real date, November 2026) applies here as well.\n"]

    # 1. checks
    L.append("## 1. Checks\n")
    for name, df in [("D0", d0), ("D safety check", anchor)]:
        L.append(f"- {name}: {len(df)} questionnaires; answers not readable {int(df.failed.sum())}; with errors "
                 f"{int(df['errors'].notna().sum())}；model_returned {df.model_returned.value_counts().to_dict()}；"
                 f"tokens input {int(df.prompt_tokens.sum()):,}, output {int(df.completion_tokens.sum()):,}; "
                 f"time {df.timestamp_utc.min()} to {df.timestamp_utc.max()}")
    L.append("")

    # 2. anchor
    an_val = a6.index_value(anchor[~anchor.failed], "one_year", "A")
    anchor_ok = abs(an_val - D_1999_09_PILOT2) < THRESHOLD
    L.append("## 2. Safety check (group D at 1999-09-30 asked again)\n")
    L.append(f"- One-year confidence: Pilot 2 {f1(D_1999_09_PILOT2)}, now {f1(an_val)}, "
             f"difference {f1(an_val - D_1999_09_PILOT2)} pp (required |difference| < {THRESHOLD}) → "
             f"{'passed' if anchor_ok else 'failed: the model may now behave differently, so the diagnostic gives no conclusion'}\n")

    # 3. one-year by date
    L.append("## 3. One-year confidence by date (counting rule A)\n")
    tab = by_date[(by_date["index"] == "one_year") & (by_date.rule == "A")].pivot(
        index="date", columns="group", values="value")[a6.GROUPS]
    tab.insert(0, "wave", [survey.DATES[d] for d in tab.index])
    tab["human"] = [human["main"].loc[survey.DATES[d], "one_year"] for d in tab.index]
    L.append(tab.round(1).to_markdown() + "\n")

    # 4. verdict
    r0 = a6.pick(rel, "D0", "one_year")
    rD = a6.pick(rel, "D", "one_year")
    delta = r0.llm_peak - D_PEAK_PILOT2
    if not anchor_ok:
        verdict = "no conclusion (safety check failed)"
    elif delta < THRESHOLD and r0.L_peak <= -THRESHOLD:
        verdict = "the date is the main cause: without the instruction, the drop at the peak remains"
    elif delta >= THRESHOLD and r0.L_peak > -THRESHOLD:
        verdict = "the instruction is the main cause: without it, the drop at the peak largely disappears"
    else:
        verdict = "both play a role, or they cannot be told apart"
    L.append("## 4. Judgement (supplement 3; one-year confidence, counting rule A, main human version, peak = 1999H2 + 2000H1)\n")
    L.append(pd.DataFrame([
        {"group": g, "LLM pre-bubble": f1(r.llm_pre), "LLM peak": f1(r.llm_peak), "LLM post-crash": f1(r.llm_post),
         "RE pre-bubble": f1(r.RE_pre), "RE peak": f1(r.RE_peak), "L peak": f1(r.L_peak), "L post-crash": f1(r.L_post)}
        for g, r in [("D", rD), ("D0", r0)]]).to_markdown(index=False) + "\n")
    L.append(f"- Δ = D0 peak − D peak ({f1(D_PEAK_PILOT2)} in Pilot 2) = {f1(delta)} pp")
    L.append(f"- D0 L peak = {f1(r0.L_peak)}")
    L.append(f"- **Conclusion: {verdict}**\n")
    L.append("Reminder: L post-crash is affected by the ceiling and is not interpreted (see the Pilot 2 entry in data_log.md).\n")

    # 5. robustness / descriptive
    L.append("## 5. Robustness and description (do not change the conclusion of section 4)\n")
    rows = []
    for name, kw in [("main specification", {}), ("peak = 1999H1 + 1999H2", dict(peak="peak_rob")),
                     ("human index without months at exactly 0 or 100", dict(hv="excl")), ("LLM counting rule B", dict(rule="B"))]:
        a = a6.pick(rel, "D0", "one_year", **{**dict(rule="A", hv="main", peak="peak"), **kw})
        b = a6.pick(rel, "D", "one_year", **{**dict(rule="A", hv="main", peak="peak"), **kw})
        rows.append({"specification": name, "D peak": f1(b.llm_peak), "D0 peak": f1(a.llm_peak),
                     "D0 − D": f1(a.llm_peak - b.llm_peak), "D L peak": f1(b.L_peak),
                     "D0 L peak": f1(a.L_peak)})
    L.append(pd.DataFrame(rows).to_markdown(index=False) + "\n")
    v = by_date[(by_date["index"] == "valuation") & (by_date.rule == "A") & (by_date.group == "D0")]
    L.append("D0 valuation confidence by date: " + ", ".join(f"{d} {f1(x)}" for d, x in zip(v.date, v.value)) + "\n")
    hom = a6.homogeneity(ok[ok.group == "D0"])
    L.append("D0 homogeneity:\n\n" + hom.to_markdown(index=False) + "\n")
    a6.GROUPS = ["D0"]
    L.append("D0 agreement between the two repetitions:\n\n" + a6.rep_consistency(ok[ok.group == "D0"]).to_markdown(index=False) + "\n")
    L.append(f"Possible \"future\" information in D0 reasons: {len(hits)} hits (see `{prefix}diag_keyword_hits.csv`).\n")

    # figure
    dates = list(survey.DATES)
    x = np.arange(len(dates))
    colors = {"A": "#257de0", "D": "#f47230", "D0": "#f2a600", "E": "#00b894"}
    markers = {"A": "s", "D": "^", "D0": "v", "E": "D"}
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(x, [human["main"].loc[survey.DATES[d], "one_year"] for d in dates], color="#191919",
            marker="o", lw=2, ms=6, label="Human institutional (Yale)")
    for g in ["A", "D", "D0", "E"]:
        ax.plot(x, tab[g].reindex(dates).values, color=colors[g], marker=markers[g], lw=2, ms=6,
                label=f"LLM group {g}" + (" (D without restriction sentence)" if g == "D0" else ""))
    for edge in [1.5, 4.5]:
        ax.axvline(edge, color="#cccccc", lw=1)
    ax.set_xticks(x, [survey.DATES[d] for d in dates], fontsize=9)
    ax.set_ylim(-3, 103)
    ax.set_ylabel("One-year confidence (%)")
    ax.grid(axis="y", color="#eeeeee", lw=0.8)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.set_title("Diagnostic: group D with and without the restriction sentence", fontsize=11, loc="left")
    fig.tight_layout()
    fig_path = OUT / f"{prefix}diag_one_year.png"
    fig.savefig(fig_path, dpi=160)
    plt.close(fig)
    L.append(f"![one-year]({fig_path.name})\n")

    out = OUT / f"{prefix}diag_analysis.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"saved {out}\nsaved {fig_path}")


if __name__ == "__main__":
    main()
