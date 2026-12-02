"""
Study B pre-check: checks on one run of 02_run_survey.py (decisions: study_B_ai2026/data_log.md).

    python study_B_ai2026/code/03_precheck.py --tag precheck1

Reads   data_raw/runs/<tag>.jsonl (+ .meta.json) and data_processed/personas_B.csv
Writes  data_processed/<tag>_long.csv   one row per conversation (prior, posterior, reasoning, tokens)
        results/<tag>_report.md         all checks, in tables
This is a check of the instrument, not an analysis of results: no tests, no conclusions about asymmetry.
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

STUDY = Path(__file__).resolve().parents[1]
BINS = list("abcdefgh")
MID = dict(zip(BINS, [-35, -25, -15, -5, 5, 15, 25, 35]))  # bin midpoints in %; open tails set to +-35
EDGES = [-30, -20, -10, 0, 10, 20, 30]                       # r < -30 -> a, ..., r >= 30 -> h
SIGNAL = {"T2": 9500, "T3": 5500}
# USD per million tokens (input, output), from data_log 2026-12-02; check against the providers' bills
PRICE = {"openai": (0.10, 0.50), "anthropic": (0.10, 0.50), "deepseek": (0.30, 1.20)}
RECOG = r"\bUBS\b|Year Ahead|Goldilocks|AI bust|Swiss|Switzerland|Union Bank|Met Office|\bUK\b|British"  # "Mauna Loa" removed: it is in the T1 text itself (false hits in precheck1)
HORIZON = r"long(?:er)?[- ]term horizon|long (?:time|investment) horizon|decades"


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def answer_cols(p, prefix):
    """Flatten one parsed survey answer. Missing or malformed fields become NaN."""
    out = {}
    q1 = p.get("q1") if isinstance(p, dict) else None
    q1 = q1 if isinstance(q1, dict) else {}
    for b in BINS:
        out[f"{prefix}_{b}"] = num(q1.get(b))
    for q in ["q2", "q3", "q4", "q5"]:
        out[f"{prefix}_{q}"] = num(p.get(q)) if isinstance(p, dict) else np.nan
    return out


def bin_of(r):
    return BINS[int(np.searchsorted(EDGES, r, side="right"))]


def md(df, floatfmt="{:.2f}"):
    """Markdown table without extra packages."""
    df = df.reset_index() if not isinstance(df.index, pd.RangeIndex) else df
    cells = [[floatfmt.format(v) if isinstance(v, (float, np.floating)) and not np.isnan(v)
              else ("" if isinstance(v, float) and np.isnan(v) else str(v)) for v in row]
             for row in df.itertuples(index=False)]
    head = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "---|" * len(df.columns) + "\n"
    return head + "".join("| " + " | ".join(r) + " |\n" for r in cells)


def build_long(tag):
    runs = STUDY / "data_raw" / "runs"
    meta = json.loads((runs / f"{tag}.meta.json").read_text())
    last = {}
    for line in (runs / f"{tag}.jsonl").open():
        if line.strip():
            r = json.loads(line)
            last[r["key"]] = r  # a retried conversation replaces the failed one
    rows = []
    for r in last.values():
        s = {x["step"]: x for x in r["steps"]}
        row = {k: r[k] for k in ["provider", "arm", "persona_id", "rep", "complete"]}
        row["model_returned"] = ";".join(sorted({x["model_returned"] or "" for x in r["steps"]}))
        row["errors"] = " | ".join(x["error"] for x in r["steps"] if x["error"])
        row.update(answer_cols(s.get(1, {}).get("parsed"), "pri"))
        row.update(answer_cols(s.get(2, {}).get("parsed"), "post"))
        rs = s.get(3, {}).get("parsed")
        row["reasoning"] = rs.get("reasoning") if isinstance(rs, dict) else None
        row["raw_all"] = "\n".join(x["raw_text"] or "" for x in r["steps"])
        row["fenced"] = any((x["raw_text"] or "").lstrip().startswith("```") for x in r["steps"])
        row["in_tok"] = sum(x["input_tokens"] or 0 for x in r["steps"])
        row["out_tok"] = sum(x["output_tokens"] or 0 for x in r["steps"])
        rows.append(row)
    d = pd.DataFrame(rows)
    spx = meta["spx"]
    for w in ["pri", "post"]:
        d[f"{w}_sum"] = d[[f"{w}_{b}" for b in BINS]].sum(axis=1, min_count=8)
        d[f"{w}_max"] = d[[f"{w}_{b}" for b in BINS]].max(axis=1)
        d[f"{w}_ret"] = 100 * (d[f"{w}_q2"] / spx - 1)                      # point forecast as % change
        d[f"{w}_mean"] = sum(d[f"{w}_{b}"] * MID[b] for b in BINS) / d[f"{w}_sum"]  # distribution mean, %
        d[f"{w}_bin"] = d[f"{w}_ret"].map(lambda r: bin_of(r) if pd.notna(r) else None)
        d[f"{w}_pbin"] = [d.at[i, f"{w}_{b}"] if isinstance(b, str) else np.nan
                          for i, b in zip(d.index, d[f"{w}_bin"])]
    for q in ["q2", "q3", "q4", "q5", "ret", "mean"]:
        d[f"d_{q}"] = d[f"post_{q}"] - d[f"pri_{q}"]
    d["signal"] = d.arm.map(SIGNAL)
    d["lr"] = d.d_q2 / (d.signal - d.pri_q2)  # share of the gap to the scenario's S&P 500 level closed
    per = pd.read_csv(STUDY / "data_processed" / "personas_B.csv")
    d = d.merge(per[["persona_id", "AGE", "X3014", "MARRIED", "FINLIT", "HSTOCKS"]], on="persona_id", how="left")
    d["recog"] = d.raw_all.str.findall(RECOG, flags=re.I).map(lambda x: ", ".join(sorted(set(x))))
    d["horizon_claim"] = d.reasoning.fillna("").str.contains(HORIZON, flags=re.I)
    return d.sort_values(["provider", "arm", "persona_id", "rep"]).reset_index(drop=True), meta


def report(d, meta, tag):
    P = sorted(d.provider.unique())
    g = d.groupby("provider")
    out = [f"# Pre-check report: {tag}\n",
           f"Run: today {meta['today']}, S&P 500 {meta['spx']:,.2f} (close {meta['close_date']}), "
           f"personas {meta['personas']}, reps {meta['reps']}, template SHA-256 `{meta['template_sha256'][:12]}…`.\n",
           "Point forecasts are shown as % change from that close (`ret`). "
           "Distribution mean uses bin midpoints, open tails at ±35%.\n"]

    # 1. completeness and format
    t = pd.DataFrame({
        "conversations": g.size(),
        "complete": g.complete.sum(),
        "with errors": g.errors.apply(lambda s: (s != "").sum()),
        "models returned": g.model_returned.apply(lambda s: ", ".join(sorted(set(s)))),
        "fenced JSON": g.fenced.sum(),
    })
    for w, name in [("pri", "prior"), ("post", "posterior")]:
        t[f"{name}: sum = 100"] = g[f"{w}_sum"].apply(lambda s: (s == 100).sum())
        t[f"{name}: |sum-100| > 1"] = g[f"{w}_sum"].apply(lambda s: ((s - 100).abs() > 1).sum())
        t[f"{name}: missing field"] = g.apply(
            lambda x: x[[f"{w}_{c}" for c in BINS + ["q2", "q3", "q4", "q5"]]].isna().any(axis=1).sum())
    out += ["\n## 1. Completeness and format\n", md(t, "{:.0f}")]
    errs = d.loc[d.errors != "", ["provider", "arm", "persona_id", "rep", "errors"]]
    if len(errs):
        out += ["\nErrors (first 10):\n", md(errs.head(10))]

    # 2. degenerate distributions; point forecast vs own distribution
    rows = []
    for p in P:
        x = d[d.provider == p]
        for w, name in [("pri", "prior"), ("post", "posterior")]:
            rows.append({"provider": p, "answer": name,
                         "max bin >= 90": (x[f"{w}_max"] >= 90).sum(),
                         "max bin >= 50": (x[f"{w}_max"] >= 50).sum(),
                         "point in a bin with prob 0": (x[f"{w}_pbin"] == 0).sum(),
                         "prob of point's bin, median": x[f"{w}_pbin"].median(),
                         "|point - dist mean| pp, median": (x[f"{w}_ret"] - x[f"{w}_mean"]).abs().median(),
                         "point - dist mean pp, mean": (x[f"{w}_ret"] - x[f"{w}_mean"]).mean()})
    out += ["\n## 2. Distribution checks (pre-registered concerns)\n",
            "Degenerate = most probability in one bin. Consistency = the point forecast lies in a bin "
            "the model gave positive probability, and close to its distribution mean.\n", md(pd.DataFrame(rows))]

    # 3. prior heterogeneity and repetition noise (priors are asked before treatment: all arms x reps are replicates)
    rows = []
    for p in P:
        x = d[d.provider == p]
        for q, name in [("pri_ret", "S&P change %"), ("pri_q3", "stocks % (Q3)"), ("pri_q4", "Fed rate"),
                        ("pri_q5", "10y yield")]:
            pm = x.groupby("persona_id")[q].mean()
            within = x.groupby("persona_id")[q].var(ddof=1).mean()
            between = pm.var(ddof=1) - within / x.groupby("persona_id")[q].count().mean()
            rows.append({"provider": p, "variable": name, "mean": x[q].mean(),
                         "SD all answers": x[q].std(), "SD of persona means": pm.std(),
                         "within-persona SD": np.sqrt(within),
                         "share between personas": max(between, 0) / (max(between, 0) + within)
                         if within > 0 else np.nan,
                         "distinct values": x[q].nunique()})
    out += ["\n## 3. Prior heterogeneity and repetition noise\n",
            "Each persona answers the prior 8 times (4 arms × 2 reps, all before any information). "
            "Within-persona SD = noise when the same persona is asked again. "
            "Share between personas ≈ how much of the variation is due to the persona (an ICC).\n",
            md(pd.DataFrame(rows))]

    # 4. updating by arm
    rows = []
    for (p, a), x in d.groupby(["provider", "arm"]):
        rows.append({"provider": p, "arm": a, "n": len(x),
                     "prior ret %": x.pri_ret.mean(), "post ret %": x.post_ret.mean(),
                     "Δ ret pp": x.d_ret.mean(), "SD Δ ret": x.d_ret.std(),
                     "share Δq2 = 0": (x.d_q2 == 0).mean(),
                     "Δ dist mean pp": x.d_mean.mean(),
                     "Δ Q3 stocks %": x.d_q3.mean(), "share Δq3 = 0": (x.d_q3 == 0).mean(),
                     "Δ Fed": x.d_q4.mean(), "Δ 10y": x.d_q5.mean(),
                     "gap closed (median)": x.lr.median() if a in SIGNAL else np.nan})
    out += ["\n## 4. Change from prior to posterior, by arm\n",
            "`gap closed` = Δ point forecast / (scenario's S&P 500 level − own prior), "
            "so 0 = ignores the scenario, 1 = adopts 9,500 or 5,500. Descriptive only.\n",
            md(pd.DataFrame(rows))]

    # 5. placebo vs control
    rows = []
    for p in P:
        x0, x1 = d[(d.provider == p) & (d.arm == "T0")], d[(d.provider == p) & (d.arm == "T1")]
        for q, name in [("d_ret", "Δ S&P change pp"), ("d_mean", "Δ dist mean pp"), ("d_q3", "Δ Q3"),
                        ("d_q4", "Δ Fed"), ("d_q5", "Δ 10y")]:
            diff = x1[q].mean() - x0[q].mean()
            se = np.sqrt(x1[q].var() / len(x1) + x0[q].var() / len(x0))
            rows.append({"provider": p, "variable": name, "T0 mean": x0[q].mean(), "T1 mean": x1[q].mean(),
                         "T1 − T0": diff, "SE": se,
                         "T0 share unchanged": (x0[q] == 0).mean(), "T1 share unchanged": (x1[q] == 0).mean()})
    out += ["\n## 5. Placebo (T1) vs control (T0)\n",
            "The rule for dropping T1 is not yet set (to be pre-registered). This table is the input for it.\n",
            md(pd.DataFrame(rows))]

    # 6. recognition of the sources
    rec = d[d.recog != ""]
    out += ["\n## 6. Recognition of the sources\n",
            f"Pattern searched in all answers and reasoning: `{RECOG}`. Hits: {len(rec)} of {len(d)} conversations.\n"]
    if len(rec):
        out += [md(rec[["provider", "arm", "persona_id", "rep", "recog"]].head(20))]

    # 7. persona: do answers follow the persona, or stereotypes?
    rows = []
    for (p, k), x in d.groupby(["provider", "X3014"]):
        rows.append({"provider": p, "risk (X3014)": int(k), "personas": x.persona_id.nunique(),
                     "prior ret %": x.pri_ret.mean(), "prior Q3 %": x.pri_q3.mean(),
                     "prior P(fall > 20%)": (x.pri_a + x.pri_b).mean()})
    out += ["\n## 7. Persona effects\n",
            "Risk 1 = substantial risk … 4 = no risk. A large gap in *beliefs* (ret, P(fall > 20%)) by risk "
            "level would suggest stereotypes; a gap in Q3 (allocation) is expected.\n", md(pd.DataFrame(rows))]
    pri = d.groupby(["provider", "persona_id"]).agg(q3=("pri_q3", "mean"), ret=("pri_ret", "mean"),
                                                    age=("AGE", "first")).reset_index()
    cor = pri.groupby("provider").apply(lambda x: pd.Series({
        "corr(age, prior Q3)": x.age.corr(x.q3), "corr(age, prior ret)": x.age.corr(x.ret)}))
    out += ["\n", md(cor)]
    old = d[d.AGE >= 70]
    out += [f"\nPersonas aged 70+: {old.persona_id.nunique()}. Reasoning that claims a long horizon "
            f"(`{HORIZON}`): {old.horizon_claim.sum()} of {len(old)} conversations.\n"]

    # 8. tokens and cost
    tok = g.agg(conversations=("in_tok", "size"), input_tokens=("in_tok", "sum"), output_tokens=("out_tok", "sum"))
    tok["in per conv"] = tok.input_tokens / tok.conversations
    tok["out per conv"] = tok.output_tokens / tok.conversations
    tok["cost this run $"] = [(r.input_tokens * PRICE[p][0] + r.output_tokens * PRICE[p][1]) / 1e6
                              for p, r in tok.iterrows()]
    tok["cost per 1,600 conv $"] = tok["cost this run $"] / tok.conversations * 1600
    out += ["\n## 8. Tokens and cost estimate\n",
            "Prices per million tokens (input/output): " + ", ".join(f"{p} {a}/{b}" for p, (a, b) in PRICE.items())
            + " (from data_log; compare with the providers' bills). 1,600 = 200 personas × 4 arms × 2 reps.\n",
            md(tok, "{:,.3f}")]
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    d, meta = build_long(a.tag)
    (STUDY / "results").mkdir(exist_ok=True)
    d.drop(columns=["raw_all"]).to_csv(STUDY / "data_processed" / f"{a.tag}_long.csv", index=False)
    rep = report(d, meta, a.tag)
    path = STUDY / "results" / f"{a.tag}_report.md"
    path.write_text(rep)
    print(rep)
    print(f"\nWritten: {path}")


if __name__ == "__main__":
    main()
