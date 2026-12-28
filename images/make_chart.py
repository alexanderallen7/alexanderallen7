"""Draw the profile page's chart, once for GitHub's light theme and once for its dark one.

Usage: python make_chart.py <auto-loan-forensics folder> <output folder>

Every number comes from that project's committed results, so nothing is typed in here.
"""
import json
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

LIGHT = dict(bg="#ffffff", ink="#16233f", soft="#4f5b74", grid="#e4e8ef", rule="#a3aec1", kept="#1f5fd1", charged="#d2391f", lost="#8f2413", wash=0.13)
DARK = dict(bg="#0d1117", ink="#e6edf3", soft="#9aa7b8", grid="#21262d", rule="#444c56", kept="#6ea8fe", charged="#ff7b6b", lost="#ffb4a8", wash=0.16)
PERCENT = FuncFormatter(lambda v, _: f"{v * 100:.0f}%")


def draw(repo: Path, out: Path, name: str, c: dict) -> None:
    results = json.loads((repo / "results" / "results.json").read_text(encoding="utf-8"))
    home = json.loads((repo / "site" / "data" / "home.json").read_text(encoding="utf-8"))
    text = lambda key: results[key]["text"]
    bands = len(home["bands"])
    charged = np.array(home["cell"]["charged"][:bands])
    kept = np.array(home["cell"]["return"][:bands])
    millions = results["pricing.all.loans"]["value"] / 1e6

    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "text.color": c["ink"], "axes.labelcolor": c["soft"], "xtick.color": c["soft"],
        "ytick.color": c["soft"], "axes.edgecolor": c["rule"], "xtick.major.size": 0, "ytick.major.size": 0})
    fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=235, facecolor=c["bg"])
    fig.subplots_adjust(left=0.1, right=0.97, top=0.76, bottom=0.235)
    ax.set_facecolor(c["bg"])
    fig.text(0.025, 0.955, f"Above about {text('pricing.all.best_band_floor')}, charging more stopped earning more", fontsize=14, weight="bold", va="top",
             family=["Rockwell", "DejaVu Serif"])
    fig.text(0.025, 0.875, f"Yearly return on {millions:.1f} million U.S. car loans, by the interest rate charged", fontsize=10.5, color=c["soft"], va="top")

    ax.fill_between(charged, kept, charged, color=c["charged"], alpha=c["wash"], lw=0)
    ax.plot(charged, charged, color=c["charged"], lw=1.8)
    ax.plot(charged, kept, color=c["kept"], lw=2.6, marker="o", ms=6.5, mec=c["bg"], mew=1.4)
    ax.text(charged[5] - 0.004, charged[5] + 0.006, "What the loans charged", ha="right", weight="semibold")
    ax.text(charged[8], kept[8] - 0.035, "What was kept", ha="center", weight="semibold")
    ax.text(charged[10] + 0.002, (charged[10] + kept[10]) / 2, "Lost to unpaid loans", ha="center", va="center", color=c["lost"], weight="semibold")

    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color=c["grid"])
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(PERCENT)
    ax.yaxis.set_major_formatter(PERCENT)
    ax.set(ylim=(0, 0.3), xlim=(charged[0] - 0.006, charged[-1] + 0.006), xlabel="Interest rate charged")
    source = (f"Source: SEC loan filings, {text('pricing.all.deals')} deals, no subsidized rates. The last drop leans on one lender, "
              f"{text('pricing.top_lender.name')}: {text('pricing.all.top_band_return')} with it and {text('pricing.top_lender.without.top_band_return')} without.")
    fig.text(0.025, 0.025, textwrap.fill(source, 100), fontsize=8.5, color=c["soft"], va="bottom")
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.png", facecolor=c["bg"], metadata={"Software": None})
    plt.close(fig)


if __name__ == "__main__":
    project, folder = Path(sys.argv[1]), Path(sys.argv[2])
    draw(project, folder, "car_loans_light", LIGHT)
    draw(project, folder, "car_loans_dark", DARK)
