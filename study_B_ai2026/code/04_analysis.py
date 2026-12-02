"""
Study B main analysis, exactly as pre-registered in study_B_ai2026/prereg_B.md (written 2026-12-02, before the main study).

    python study_B_ai2026/code/04_analysis.py --tag main1

Reads   data_raw/runs/<tag>.jsonl via the loader in 03_precheck.py
Writes  data_processed/<tag>_analysis.csv   one row per conversation, after the data-quality rules
        results/<tag>_analysis.md          primary, secondary, robustness, exploratory results
Only numpy and pandas are needed. Standard errors are clustered by persona (CR1);
p-values use the normal approximation (200 clusters).
"""
import argparse
import importlib.util
import math
from pathlib import Path

import numpy as np
import pandas as pd

STUDY = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("pre", STUDY / "code" / "03_precheck.py")
pre = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pre)
BINS, MID, SIGNAL, md = pre.BINS, pre.MID, pre.SIGNAL, pre.md
Q2_RANGE = (1000, 20000)  # prereg section 9


# ---------------------------------------------------------------- data-quality rules (prereg section 9)
def apply_rules(d, spx):
    d = d.copy()
    fields = [f"{w}_{c}" for w in ["pri", "post"] for c in BINS + ["q2", "q3", "q4", "q5"]]
    reason = pd.Series("", index=d.index)
    reason[~d.complete] = "incomplete"
    reason[(reason == "") & (d.errors != "")] = "error / not parsed"
    reason[(reason == "") & d[fields].isna().any(axis=1)] = "missing field"
    for w in ["pri", "post"]:
        reason[(reason == "") & ((d[f"{w}_sum"] - 100).abs() > 1)] = "Q1 sum off by more than 1"
        reason[(reason == "") & ~d[f"{w}_q2"].between(*Q2_RANGE)] = "Q2 outside 1,000-20,000"
    d["excluded"] = reason
    # rescale sums of 99 or 101 to 100, then recompute everything derived from Q1
    for w in ["pri", "post"]:
        d[f"{w}_rescaled"] = (d[f"{w}_sum"] != 100) & (reason == "")
        f = 100 / d[f"{w}_sum"]
        for b in BINS:
            d[f"{w}_{b}"] = np.where(d[f"{w}_rescaled"], d[f"{w}_{b}"] * f, d[f"{w}_{b}"])
        d[f"{w}_mean"] = sum(d[f"{w}_{b}"] * MID[b] for b in BINS) / 100
        d[f"{w}_fall"] = d[f"{w}_a"] + d[f"{w}_b"]                       # P(fall > 20%)
        d[f"{w}_rise"] = d[[f"{w}_{b}" for b in "efgh"]].sum(axis=1)     # P(rise)
        d[f"{w}_ret"] = 100 * (d[f"{w}_q2"] / spx - 1)
    for q in ["q2", "q3", "q4", "q5", "ret", "mean", "fall", "rise"]:
        d[f"d_{q}"] = d[f"post_{q}"] - d[f"pri_{q}"]
    d["info"] = (d.arm != "T0").astype(float)
    d["S"] = d.arm.map(SIGNAL)
    d["gap"] = (d.S - d.pri_q2).fillna(0)
    d["gap_mean"] = (100 * (d.S / spx - 1) - d.pri_mean).fillna(0)  # same gap on the distribution-mean scale
    d["T2gap"] = np.where(d.arm == "T2", d.gap, 0.0)
    d["T3gap"] = np.where(d.arm == "T3", d.gap, 0.0)
    d["T2gap_mean"] = np.where(d.arm == "T2", d.gap_mean, 0.0)
    d["T3gap_mean"] = np.where(d.arm == "T3", d.gap_mean, 0.0)
    d["g"] = np.where(d.arm.isin(["T2", "T3"]), d.d_q2 / d.gap.replace(0, np.nan), np.nan)
    return d


# ---------------------------------------------------------------- OLS with persona-clustered SE
def ols(d, y, xs, cluster="persona_id"):
    X = np.column_stack([np.ones(len(d))] + [d[x].to_numpy(float) for x in xs])
    Y = d[y].to_numpy(float)
    names = ["const"] + xs
    XtXi = np.linalg.pinv(X.T @ X)
    b = XtXi @ X.T @ Y
    u = Y - X @ b
    meat = np.zeros((X.shape[1], X.shape[1]))
    groups = d[cluster].to_numpy()
    for gval in np.unique(groups):
        s = X[groups == gval].T @ u[groups == gval]
        meat += np.outer(s, s)
    n, k, G = X.shape[0], X.shape[1], len(np.unique(groups))
    V = G / (G - 1) * (n - 1) / (n - k) * XtXi @ meat @ XtXi
    return pd.Series(b, names), pd.DataFrame(V, names, names), n, G


def pval(t):
    return math.erfc(abs(t) / math.sqrt(2)) if np.isfinite(t) else np.nan


def diff_test(b, V, a="T3gap", c="T2gap"):
    diff = b[a] - b[c]
    se = math.sqrt(max(V.loc[a, a] + V.loc[c, c] - 2 * V.loc[a, c], 0))
    t = diff / se if se > 0 else np.nan
    return diff, se, pval(t)


def holm(ps):
    order = np.argsort(ps)
    adj, run = np.empty(len(ps)), 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(ps) - i) * ps[j]))
        adj[j] = run
    return adj


def slope_row(label, d, y, xs, a="T3gap", c="T2gap"):
    b, V, n, G = ols(d, y, xs)
    diff, se, p = diff_test(b, V, a, c)
    se_ = lambda x: math.sqrt(max(V.loc[x, x], 0))  # tiny negative values from rounding when residuals are ~0
    return {"sample": label, "n": n, "personas": G,
            "δ (info)": b.get("info", np.nan), "SE δ": se_("info") if "info" in b else np.nan,
            "β₂ (T2)": b[c], "SE β₂": se_(c), "β₃ (T3)": b[a], "SE β₃": se_(a),
            "β₃ − β₂": diff, "SE diff": se, "p": p}


# ---------------------------------------------------------------- report
def report(d, meta, tag):
    P = sorted(d.provider.unique())
    use = d[d.excluded == ""]
    out = [f"# Study B main analysis: {tag}\n",
           "Pre-registered in `prereg_B.md` (written 2026-12-02, before the main study). Section numbers refer to that file.\n",
           f"Run: today {meta['today']}, S&P 500 {meta['spx']:,.2f} (close {meta['close_date']}), "
           f"personas {meta['personas']}, reps {meta['reps']}, started {meta['started_utc']} UTC, "
           f"template SHA-256 `{meta['template_sha256'][:12]}…`.\n"]

    # data quality (section 9)
    ex = d.groupby(["provider", "arm"]).apply(lambda x: pd.Series({
        "conversations": len(x), "excluded": (x.excluded != "").sum(),
        "Q1 rescaled (prior/post)": f"{x.pri_rescaled.sum()}/{x.post_rescaled.sum()}"}))
    out += ["\n## Data quality (section 9)\n", md(ex, "{:.0f}")]
    reasons = d[d.excluded != ""].groupby(["provider", "excluded"]).size().rename("n")
    if len(reasons):
        out += ["\nReasons for exclusion:\n", md(reasons.reset_index())]

    # primary (section 4)
    xs = ["info", "T2gap", "T3gap"]
    rows = [slope_row(p, use[use.provider == p], "d_q2", xs) for p in P]
    adj = holm(np.array([r["p"] for r in rows]))
    for r, a in zip(rows, adj):
        r["p (Holm)"] = a
    prim = pd.DataFrame(rows).rename(columns={"sample": "model"})
    out += ["\n## Primary analysis (section 4)\n",
            "ΔQ2 = α + δ·Info + β₂·(T2 × gap) + β₃·(T3 × gap); one regression per model; T0 is the baseline; "
            "SE clustered by persona. β = share of the gap to the scenario's level (9,500 or 5,500) that is closed, "
            "net of δ. Test: H₀ β₃ = β₂, two-sided, Holm across the three models, family-wise α = 0.05.\n",
            md(prim, "{:.3f}"),
            "\nReading: β₃ − β₂ > 0 means the model closes a larger share of the gap after the pessimistic scenario. "
            "Interpretation is limited to *these two scenarios* (section 4, limits): they differ in content and in "
            "distance from the prior, and the prior hardly varies within a model, so β₂ and β₃ are identified "
            "by the two arms' means.\n"]

    # pooled with model fixed effects (section 5, last line)
    pooled = use.copy()
    for p in P[1:]:
        pooled[f"m_{p}"] = (pooled.provider == p).astype(float)
    r = slope_row("all models, model FE", pooled, "d_q2", [f"m_{p}" for p in P[1:]] + xs)
    out += ["\n## Pooled over models with model fixed effects (section 5)\n",
            "Common δ, β₂, β₃; SE clustered by persona (the same persona appears in all three models).\n",
            md(pd.DataFrame([r]), "{:.3f}")]

    # secondary (section 5)
    sec = []
    for p in P:
        x = use[use.provider == p].copy()
        for a in ["T1", "T2", "T3"]:
            x[a] = (x.arm == a).astype(float)
        for y, name in [("d_mean", "Δ distribution mean (pp)"), ("d_fall", "Δ P(fall > 20%) (pp)"),
                        ("d_rise", "Δ P(rise) (pp)"), ("d_q3", "Δ Q3 stocks (%)"),
                        ("d_q4", "Δ Q4 Fed rate (pp)"), ("d_q5", "Δ Q5 10y yield (pp)")]:
            b, V, n, G = ols(x, y, ["T1", "T2", "T3"])
            row = {"model": p, "outcome": name, "T0 mean": b["const"]}
            for a in ["T1", "T2", "T3"]:
                se = math.sqrt(max(V.loc[a, a], 0))
                row[f"{a} − T0"] = b[a]
                row[f"SE {a}"] = se
            sec.append(row)
    out += ["\n## Secondary analyses (section 5)\n",
            "Effect of each arm on the change (posterior − prior), relative to T0; SE clustered by persona. "
            "Reported only, not used for the main judgement.\n", md(pd.DataFrame(sec), "{:.3f}")]

    # robustness (section 6)
    rob = []
    for p in P:
        x = use[use.provider == p]
        rob.append({"check": "1. distribution mean instead of point", **slope_row(
            p, x, "d_mean", ["info", "T2gap_mean", "T3gap_mean"], "T3gap_mean", "T2gap_mean")})
        rob.append({"check": "2. T1 as baseline (T0 dropped)",
                    **slope_row(p, x[x.arm != "T0"], "d_q2", ["T2gap", "T3gap"])})
        rob.append({"check": "3. first repetition only", **slope_row(p, x[x.rep == 1], "d_q2", xs)})
        rob.append({"check": "4. without personas 1-20", **slope_row(p, x[x.persona_id > 20], "d_q2", xs)})
    rob = pd.DataFrame(rob).rename(columns={"sample": "model"})
    out += ["\n## Robustness checks (section 6)\n",
            "Checks 1-4 re-estimate the primary model. Unadjusted p-values.\n",
            md(rob[["check", "model", "n", "β₂ (T2)", "SE β₂", "β₃ (T3)", "SE β₃", "β₃ − β₂", "SE diff", "p"]],
               "{:.3f}")]
    # check 5: medians of g, persona-cluster bootstrap for the difference
    rng = np.random.default_rng(20261202)
    med = []
    for p in P:
        x = use[(use.provider == p) & use.arm.isin(["T2", "T3"])]
        m2, m3 = x[x.arm == "T2"].g.median(), x[x.arm == "T3"].g.median()
        ids = x.persona_id.unique()
        g2 = [x[(x.persona_id == i) & (x.arm == "T2")].g.to_numpy() for i in ids]
        g3 = [x[(x.persona_id == i) & (x.arm == "T3")].g.to_numpy() for i in ids]
        boots = []
        for _ in range(2000):
            k = rng.integers(0, len(ids), len(ids))
            boots.append(np.nanmedian(np.concatenate([g3[j] for j in k]))
                         - np.nanmedian(np.concatenate([g2[j] for j in k])))
        lo, hi = np.percentile(boots, [2.5, 97.5])
        med.append({"model": p, "median g T2": m2, "median g T3": m3, "T3 − T2": m3 - m2,
                    "95% CI (persona bootstrap)": f"[{lo:.3f}, {hi:.3f}]"})
    out += ["\n5. Median of g = ΔQ2 / gap by arm (2,000 persona-cluster bootstrap draws, seed 20261202):\n",
            md(pd.DataFrame(med), "{:.3f}")]

    # exploratory (section 8)
    exp = []
    use = use.assign(age_group=pd.cut(use.AGE, [0, 39, 64, 200], labels=["<40", "40-64", "65+"]))
    for var, name in [("X3014", "risk (X3014)"), ("age_group", "age"), ("FINLIT", "FINLIT")]:
        t = (use[use.arm.isin(["T0", "T2", "T3"])]
             .groupby(["provider", var, "arm"], observed=True).d_q3.mean().unstack("arm"))
        t.insert(0, "group", name)
        exp.append(t.reset_index().rename(columns={var: "level"}))
    out += ["\n## Exploratory (section 8, clearly exploratory)\n",
            "Mean change in Q3 (stock allocation, %) by arm and persona group. No tests.\n",
            md(pd.concat(exp, ignore_index=True), "{:.2f}")]
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    d, meta = pre.build_long(a.tag)
    d = apply_rules(d, meta["spx"])
    (STUDY / "results").mkdir(exist_ok=True)
    d.drop(columns=["raw_all"]).to_csv(STUDY / "data_processed" / f"{a.tag}_analysis.csv", index=False)
    rep = report(d, meta, a.tag)
    path = STUDY / "results" / f"{a.tag}_analysis.md"
    path.write_text(rep)
    print(rep)
    print(f"\nWritten: {path}")


if __name__ == "__main__":
    main()
