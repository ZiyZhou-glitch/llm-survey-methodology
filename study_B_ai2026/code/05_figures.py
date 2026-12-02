"""
Study B figures (descriptive; the numbers come from the pre-registered models in 04_analysis.py).

    python study_B_ai2026/code/05_figures.py --tag main1

Writes  figures/B_fig1_gap_closed.png     share of the gap to the scenario's level that is closed (β₂, β₃), 95% CI
        figures/B_fig2_distributions.png  average 8-bin distribution: prior vs posterior after T2 and T3
        figures/B_fig1_data.csv, figures/B_fig2_data.csv   the plotted numbers (table view)
"""
import argparse
import importlib.util
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

STUDY = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("ana", STUDY / "code" / "04_analysis.py")
ana = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ana)

# colours (validated: CVD ΔE 26.6; orange < 3:1 on white, so every mark also has a direct label)
OPT, PES = "#257de0", "#f47230"          # optimistic T2 = blue, pessimistic T3 = orange, in every figure
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
NAMES = {"openai": "GPT-6 Luna", "anthropic": "Claude Haiku 5.5", "deepseek": "DeepSeek V4.1 Flash"}
ORDER = ["openai", "anthropic", "deepseek"]
BIN_LABELS = ["< −30", "−30 to\n−20", "−20 to\n−10", "−10 to\n0", "0 to\n10", "10 to\n20", "20 to\n30", "> 30"]

plt.rcParams.update({"font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "sans-serif"})


def fig1(use, out):
    rows = []
    for p in ORDER:
        b, V, n, G = ana.ols(use[use.provider == p], "d_q2", ["info", "T2gap", "T3gap"])
        for k, arm in [("T2gap", "T2"), ("T3gap", "T3")]:
            se = math.sqrt(max(V.loc[k, k], 0))
            rows.append({"model": NAMES[p], "arm": arm, "beta": b[k], "se": se,
                         "lo": b[k] - 1.96 * se, "hi": b[k] + 1.96 * se, "n": n})
    t = pd.DataFrame(rows)
    t.to_csv(out / "B_fig1_data.csv", index=False)

    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ys = {NAMES[p]: i for i, p in enumerate(reversed(ORDER))}
    for arm, col, mk, dy in [("T2", OPT, "o", 0.13), ("T3", PES, "s", -0.13)]:
        x = t[t.arm == arm]
        y = [ys[m] + dy for m in x.model]
        ax.errorbar(x.beta, y, xerr=[x.beta - x.lo, x.hi - x.beta], fmt=mk, color=col, ms=8, lw=2, capsize=0,
                    mec="white", mew=1.5, zorder=3)
        for xi, hi, yi in zip(x.beta, x.hi, y):  # label sits right of the CI, never on it
            ax.text(max(xi + 0.018, hi + 0.01), yi, f"{xi:.2f}", va="center", ha="left", color=INK, fontsize=9)
    top = max(ys.values())
    ax.set_yticks(list(ys.values()), list(ys.keys()), color=INK)
    ax.set_xlim(0, 0.75)
    ax.set_ylim(-0.5, top + 0.5)
    ax.set_xlabel("share of the gap to the scenario's S&P 500 level that is closed (β, 95% CI)")
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    leg = [plt.Line2D([], [], marker="o", color=OPT, ls="", ms=8, label="optimistic (T2)"),
           plt.Line2D([], [], marker="s", color=PES, ls="", ms=8, label="pessimistic (T3)")]
    leg[0].set_label("optimistic scenario (T2, S&P 500 9,500)")
    leg[1].set_label("pessimistic scenario (T3, 5,500)")
    fig.legend(handles=leg, frameon=False, loc="upper left", bbox_to_anchor=(0.01, 0.86), ncol=2, fontsize=9,
               labelcolor=INK)
    fig.suptitle("All three models move further toward the pessimistic scenario", x=0.01, y=0.98, ha="left",
                 color=INK, fontsize=12, fontweight="bold")
    fig.text(0.01, 0.885, "0 = ignores the scenario, 1 = adopts its level. Pre-registered model; lines = 95% CI "
             "(SE clustered by persona).", color=INK2, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.83))
    fig.savefig(out / "B_fig1_gap_closed.png", dpi=200)
    plt.close(fig)
    return t


def fig2(use, out):
    rows = []
    for p in ORDER:
        x = use[(use.provider == p) & use.arm.isin(["T2", "T3"])]
        for b in ana.BINS:
            rows.append({"model": NAMES[p], "bin": b, "prior (T2 and T3 arms)": x[f"pri_{b}"].mean(),
                         "posterior T2": x[x.arm == "T2"][f"post_{b}"].mean(),
                         "posterior T3": x[x.arm == "T3"][f"post_{b}"].mean()})
    t = pd.DataFrame(rows)
    t.to_csv(out / "B_fig2_data.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(10.5, 4.0), sharey=True)
    xs = range(8)
    for ax, p in zip(axes, ORDER):
        x = t[t.model == NAMES[p]]
        ax.plot(xs, x["prior (T2 and T3 arms)"], color=INK2, lw=2, ls="--", label="prior")
        ax.plot(xs, x["posterior T2"], color=OPT, lw=2, marker="o", ms=5, mec="white", label="after optimistic")
        ax.plot(xs, x["posterior T3"], color=PES, lw=2, marker="s", ms=5, mec="white", label="after pessimistic")
        ax.set_title(NAMES[p], loc="left", color=INK, fontsize=10)
        ax.set_xticks(list(xs), BIN_LABELS, fontsize=7)
        ax.yaxis.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_ylim(0, None)
    axes[0].set_ylabel("average probability (%)")
    axes[1].set_xlabel("S&P 500 change from today to end of 2027 (%)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, ["prior (before any information)", "after the optimistic scenario (T2)",
                   "after the pessimistic scenario (T3)"], frameon=False, loc="upper left",
               bbox_to_anchor=(0.005, 0.90), ncol=3, fontsize=9, labelcolor=INK)
    fig.suptitle("The pessimistic scenario shifts much more probability into large falls", x=0.01, y=0.98,
                 ha="left", color=INK, fontsize=12, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(out / "B_fig2_distributions.png", dpi=200)
    plt.close(fig)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    d, meta = ana.pre.build_long(a.tag)
    d = ana.apply_rules(d, meta["spx"])
    use = d[d.excluded == ""]
    out = STUDY / "figures"
    out.mkdir(exist_ok=True)
    print(fig1(use, out).round(3).to_string(index=False))
    print(fig2(use, out).round(1).to_string(index=False))
    print(f"\nWritten to {out}")


if __name__ == "__main__":
    main()
