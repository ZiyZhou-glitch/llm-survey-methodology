"""
Step 1.5: plot the human confidence indices by half-year wave, 1995-2002.

Input : data_processed/yale_waves_1995_2002.csv   (made by 01_prepare_yale.py)
Output: figures/human_confidence_1995_2002.png

Solid line  = mean over all months in the wave (main version)
Dashed line = mean after dropping months that are exactly 0 or 100 (robustness)
Lines are broken where a wave has no data (individual sample 1997-1998).

Run from the project folder:  python code/02_plot_human.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WAVES = ROOT / "data_processed" / "yale_waves_1995_2002.csv"
OUT = ROOT / "figures" / "human_confidence_1995_2002.png"

COLORS = {"institutional": "#257de0", "individual": "#f47230"}   # categorical slots 1, 2
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e6e6e6"
PANELS = [
    ("one_year", "One-Year Confidence\n% expecting the Dow to rise over the next year"),
    ("crash", "Crash Confidence\n% putting crash probability (next 6 months) below 10%"),
    ("valuation", "Valuation Confidence\n% not saying stock prices are too high"),
    ("buy_on_dips", "Buy-on-Dips Confidence\n% expecting a rebound the day after a 3% drop"),
]
NASDAQ_PEAK = pd.Timestamp("2000-03-10")
INDIVIDUAL_SOURCE_CHANGE = pd.Timestamp("1999-01-01")


def wave_midpoint(wave):
    year, half = int(wave[:4]), wave[4:]
    return pd.Timestamp(year=year, month=4 if half == "H1" else 10, day=1)


def all_waves():
    return [f"{y}{h}" for y in range(1995, 2003) for h in ("H1", "H2")]


def series_with_gaps(df, column):
    """Return x, y over every wave, with NaN where the wave is missing, so lines break."""
    s = df.set_index("wave")[column].reindex(all_waves())
    return [wave_midpoint(w) for w in s.index], s.values


def main():
    waves = pd.read_csv(WAVES)
    OUT.parent.mkdir(exist_ok=True)

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "text.color": TEXT,
                         "axes.labelcolor": TEXT_2, "xtick.color": TEXT_2, "ytick.color": TEXT_2})
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2), sharex=True, sharey=True)

    for ax, (index, title) in zip(axes.flat, PANELS):
        ax.axvline(NASDAQ_PEAK, color=TEXT_2, lw=1, ls=":", zorder=1)
        for sample, color in COLORS.items():
            d = waves[(waves["index"] == index) & (waves["sample"] == sample)]
            x, y_all = series_with_gaps(d, "mean_all")
            _, y_excl = series_with_gaps(d, "mean_excl_extreme")
            ax.plot(x, y_excl, color=color, lw=1.2, ls=(0, (4, 3)), alpha=0.9, zorder=2)
            ax.plot(x, y_all, color=color, lw=2, marker="o", ms=4.5,
                    markeredgecolor="white", markeredgewidth=1, zorder=3)
        ax.set_title(title, fontsize=9.5, loc="left", color=TEXT)
        ax.set_ylim(0, 100)
        ax.set_yticks(range(0, 101, 25))
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.xaxis.set_major_locator(mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    # annotations on the first panel only
    ax0 = axes[0, 0]
    ax0.text(NASDAQ_PEAK, 3, " NASDAQ peak\n (Mar 2000)", fontsize=8, color=TEXT_2, va="bottom")
    ax0.text(pd.Timestamp("1998-01-01"), 3, "individual sample: no data 1997-98,\nnew source from 1999",
             fontsize=8, color=TEXT_2, ha="center", va="bottom")

    for ax in axes[:, 0]:
        ax.set_ylabel("Index (%)")

    handles = [
        plt.Line2D([], [], color=COLORS["institutional"], lw=2, marker="o", ms=4.5, label="Institutional"),
        plt.Line2D([], [], color=COLORS["individual"], lw=2, marker="o", ms=4.5, label="Individual"),
        plt.Line2D([], [], color=TEXT_2, lw=2, label="Mean of all months (main)"),
        plt.Line2D([], [], color=TEXT_2, lw=1.2, ls=(0, (4, 3)), label="Excluding months at exactly 0 or 100"),
    ]
    fig.suptitle("Yale/Shiller U.S. Stock Market Confidence Indices, half-year waves, 1995-2002",
                 x=0.06, y=0.985, ha="left", fontsize=11, color=TEXT)
    fig.legend(handles=handles, loc="upper left", ncol=4, frameon=False,
               bbox_to_anchor=(0.055, 0.955), fontsize=8.5)
    fig.text(0.06, 0.01, "Waves: H1 = Jan-Jun, H2 = Jul-Dec; months averaged with equal weight (no sample sizes "
             "available). 'Institutional' = 'Corporate' column in the Yale file.", fontsize=7.5, color=TEXT_2)
    fig.tight_layout(rect=(0.04, 0.03, 1, 0.92))
    fig.savefig(OUT, dpi=160)
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
