"""Slide-4 figure: one 200 s period, five sensors, folded from the five cycles.

Design (option A of the slide-4 redesign):
  * the last five complete cycles are folded into a single 200 s period and
    binned, so the trace is real data without the noise spaghetti;
  * each sensor's own mean is subtracted, so the five curves start together and
    the amplitude decay is visible instead of being hidden by the 4 degC offset;
  * every peak gets a dot and T1 gets a vertical guide, so the ~23 s per-sensor
    delay is a visible horizontal shift;
  * curves are labelled at their right ends - no legend.

Numbers come from the frozen 200 s analysis; nothing is re-fitted here.
"""
import csv
import json
import math
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/module8-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / "Module_8"
OUT = M / "figures/ppt"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 9.5, "axes.labelsize": 10, "axes.titlesize": 10,
    "axes.grid": True, "grid.alpha": .22, "grid.linewidth": .6,
    "xtick.labelsize": 8.8, "ytick.labelsize": 8.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 220, "savefig.bbox": "tight", "savefig.pad_inches": .02,
})

NAVY = "#0F3D5C"
COLOURS = {"rod1_C": "#0F3D5C", "rod2_C": "#2E7D7B", "rod3_C": "#2E7D4F",
           "rod4_C": "#C57A2B", "rod5_C": "#6B7A86"}
CH = list(COLOURS)
LABEL = {c: "T%d" % (i + 1) for i, c in enumerate(CH)}

DOC = json.loads((M / "data/processed/five_period_review/"
                  "m08_pi_p200s_analysis.json").read_text())
ANALYSIS = DOC["analysis"]
FITS = ANALYSIS["channel_fits"]
PERIOD = int(DOC["period_s"])
T0, T1 = ANALYSIS["start_s"], ANALYSIS["end_s"]
RAW = M / "data/raw" / Path(DOC["source"]["raw"]).name
W = 2 * math.pi / PERIOD


def folded_cycle():
    """Mean of (T - a) over one period, binned in 100 phase bins."""
    rows = []
    with RAW.open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("run_state") != "RUNNING":
                continue
            try:
                t = float(r["time_s"])
            except (TypeError, ValueError):
                continue
            if T0 <= t < T1:
                rows.append((t, r))
    nb = 100
    edges = np.linspace(0, 2 * np.pi, nb + 1)
    out = {}
    for ch in CH:
        mean = FITS[ch]["mean_C"]
        acc = np.zeros(nb)
        cnt = np.zeros(nb)
        for t, r in rows:
            try:
                v = float(r[ch])
            except (TypeError, ValueError):
                continue
            if not np.isfinite(v):
                continue
            ph = (W * (t - T0)) % (2 * np.pi)
            k = min(int(ph / (2 * np.pi) * nb), nb - 1)
            acc[k] += v - mean
            cnt[k] += 1
        vals = np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan)
        out[ch] = (edges[:-1] / W, vals)          # x in seconds inside the period
    return out, len(rows)



def main():
    folded, nrows = folded_cycle()
    print("rows in window:", nrows)

    fig, ax = plt.subplots(figsize=(7.4, 3.55))
    for ch in CH:
        x, y = folded[ch]
        ax.plot(x, y, color=COLOURS[ch], lw=1.8, solid_capstyle="round", zorder=3)

    # cos(omega t + phi) = 1  ->  t_peak = (-phi) mod 2pi, in seconds
    peak_t = {ch: ((-FITS[ch]["phase_rad"]) % (2 * np.pi)) / W for ch in CH}
    for ch in CH:
        ax.plot([peak_t[ch]], [FITS[ch]["amplitude_C"]], "o", ms=5.4,
                mfc="white", mec=COLOURS[ch], mew=1.6, zorder=5)

    tp1 = peak_t["rod1_C"]
    ax.axvline(tp1, color=NAVY, lw=.9, ls=(0, (4, 3)), alpha=.5, zorder=2)
    ax.text(tp1 - 3, -1.42, "T1 peak", color=NAVY, fontsize=8.2, ha="right",
            va="center", alpha=.85)

    tp5 = peak_t["rod5_C"]
    if tp5 < tp1:
        tp5 += PERIOD
    ax.add_patch(FancyArrowPatch((tp1, -1.80), (tp5, -1.80), arrowstyle="<|-|>",
                                 mutation_scale=8, lw=.9, color="#6B7A86", zorder=4))
    ax.text((tp1 + tp5) / 2, -1.66, "%d s" % round(tp5 - tp1), color="#5A6B78",
            fontsize=8.4, ha="center", va="bottom")

    ax.axhline(0, color="#B7C2CB", lw=.7, zorder=1)

    # direct labels at the right end of each curve (no legend, no overlap)
    ends = {ch: float(np.nanmean(folded[ch][1][-4:])) for ch in CH}
    order = sorted(CH, key=lambda c: ends[c])
    min_gap = 0.26
    placed = {}
    last = None
    for ch in reversed(order):                 # top first, push downwards
        y = ends[ch] if last is None else min(ends[ch], last - min_gap)
        placed[ch] = y
        last = y
    for ch in CH:
        ax.text(PERIOD + 5, placed[ch], LABEL[ch], color=COLOURS[ch], fontsize=9.6,
                fontweight="bold", ha="left", va="center", zorder=6)

    ax.annotate("amplitude %.2f °C" % FITS["rod1_C"]["amplitude_C"],
                xy=(tp1, FITS["rod1_C"]["amplitude_C"]), xytext=(tp1 + 16, 2.20),
                color=NAVY, fontsize=8.6,
                arrowprops=dict(arrowstyle="-", color=NAVY, lw=.6, alpha=.55))

    ax.set_xlim(0, PERIOD + 22)
    ax.set_ylim(-2.25, 2.55)
    ax.set_xticks(range(0, 201, 50))
    ax.set_yticks([-2, -1, 0, 1, 2])
    ax.set_xlabel("time within one 200 s period (s)")
    ax.set_ylabel("sensor $T_i$ minus its own mean (°C)")
    ax.set_title("Five cycles folded into one period; every curve is centred on its own mean\n"
                 "so the height above zero is the amplitude", fontsize=8.4,
                 color="#44576A", loc="left")
    fig.savefig(OUT / "fig04_one_cycle.png")
    plt.close(fig)
    print("wrote", OUT / "fig04_one_cycle.png")
    for ch in CH:
        print("  %-3s B=%.3f  peak at %5.1f s  delay vs T1 = %5.1f s"
              % (LABEL[ch], FITS[ch]["amplitude_C"], peak_t[ch],
                 (peak_t[ch] - tp1) % PERIOD))


if __name__ == "__main__":
    main()

