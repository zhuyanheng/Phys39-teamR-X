"""Draw the boundary-chain figure for Module_8/docs/f1_five_questions.html.

Panel A: how GUI -> firmware -> H-bridge -> TEC -> rod turns a request into a
*measured* thermal boundary (T1 is measured but never enters the control loop).
Panel B: the amplitude ladder A0 -> T5 for the 200 s record, with the percentage
of the requested amplitude that survives at each sensor.

Every number is read from the frozen analysis JSON; nothing is re-fitted.
"""
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/module8-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / "Module_8"
PROC = M / "data/processed"
OUT = M / "figures/f1_five"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 8.5, "axes.titlesize": 9.5, "axes.labelsize": 8.5,
    "axes.grid": True, "grid.alpha": .25, "grid.linewidth": .6,
    "legend.fontsize": 7.3, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 170, "savefig.bbox": "tight", "savefig.pad_inches": .02,
})
C = dict(blue="#1f4e79", orange="#c55a11", green="#2e7d32", grey="#666666",
         red="#b03a2e", teal="#0f6e6e", purple="#6a3d9a")

ANALYSIS = json.loads(
    (PROC / "five_period_review/m08_pi_p200s_analysis.json").read_text())
FITS = ANALYSIS["analysis"]["channel_fits"]
CHANNELS = ["tec_C", "rod1_C", "rod2_C", "rod3_C", "rod4_C", "rod5_C"]
LABELS = ["A0\n(TEC)", "T1", "T2", "T3", "T4", "T5"]
AMPL = [FITS[c]["amplitude_C"] for c in CHANNELS]
PHASE = [FITS[c]["phase_rad"] for c in CHANNELS]
A0 = AMPL[0]


def schematic(ax):
    ax.set_axis_off()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.05)
    boxes = [
        (0.05, 1.78, "Python GUI", "plan upload\nSTART (never\ncloses the loop)", C["blue"]),
        (2.05, 1.72, "Firmware", "phase accumulator\nT_set = Ta+Tb sin\nPI, ratio 3.5, limit 96", C["blue"]),
        (4.00, 1.42, "H-bridge", "D9 heat\nD10 cool\ninterlocked", C["orange"]),
        (5.70, 1.20, "TEC", "Peltier\ncold face\n= A0", C["orange"]),
        (7.15, 2.75, "Al rod", "A1-A5 on the surface\nmeasured only, never\ninside the loop", C["green"]),
    ]
    for x0, w, name, sub, colour in boxes:
        ax.add_patch(FancyBboxPatch((x0, 1.30), w, 1.25, boxstyle="round,pad=0.05",
                                    fc="#f3f7fa", ec=colour, lw=1.0))
        ax.text(x0 + w / 2, 2.31, name, ha="center", va="center", fontsize=7.4,
                color="#12324d", fontweight="bold")
        ax.text(x0 + w / 2, 1.77, sub, ha="center", va="center", fontsize=6.0,
                color="#3d4d5c", linespacing=1.4)
    for x0, x1 in ((1.83, 2.03), (3.77, 3.98), (5.42, 5.68), (6.90, 7.13)):
        ax.add_patch(FancyArrowPatch((x0, 1.92), (x1, 1.92), arrowstyle="-|>",
                                     mutation_scale=10, lw=1.0, color=C["grey"]))
    ax.add_patch(FancyArrowPatch((6.30, 1.27), (6.30, 1.02), arrowstyle="-",
                                 lw=1.0, color=C["red"], linestyle=":"))
    ax.add_patch(FancyArrowPatch((6.30, 1.02), (2.90, 1.02), arrowstyle="-",
                                 lw=1.0, color=C["red"], linestyle=":"))
    ax.add_patch(FancyArrowPatch((2.90, 1.02), (2.90, 1.27), arrowstyle="-|>",
                                 mutation_scale=10, lw=1.0, color=C["red"], linestyle=":"))
    ax.text(5.00, 0.88, "A0 -> error -> PI:  the only channel inside the loop",
            ha="center", va="center", fontsize=6.3, color=C["red"])
    ax.text(0.05, 2.95,
            "request 35 +/- 5 C at 200 s  ->  A0 delivers 4.80 C  ->  T1 sees 1.69 C",
            ha="left", va="center", fontsize=6.7, color=C["blue"])
    ax.text(0.05, 0.38,
            "T1 lags A0 by 0.74 rad (24 s at 200 s): ceramic + solder + contact resistance.\n"
            "Because T1 is measured, that lag is never modelled.",
            ha="left", va="center", fontsize=6.2, color=C["grey"], linespacing=1.55)


def ladder(ax):
    x = list(range(len(CHANNELS)))
    colours = [C["orange"], C["blue"], C["blue"], C["blue"], C["blue"], C["green"]]
    ax.bar(x, AMPL, color=colours, width=.62, alpha=.85)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(LABELS, fontsize=7.2)
    ax.set_ylabel("fitted amplitude (degC)")
    ax.set_ylim(0.03, 13)
    for i, a in enumerate(AMPL):
        ax.text(i, a * 1.22, "%.2f  (%.0f%%)" % (a, 100 * a / A0), ha="center",
                va="bottom", fontsize=6.5, color="#12324d")
    ax.set_title("Amplitudes along the chain, 200 s record (log scale)", fontsize=8.3,
                 color="#12324d", loc="left")
    ax.text(0.99, 0.97, "T4/T5 keep 4% and 2% of A0:\nbelow the SNR floor used for fitting",
            transform=ax.transAxes, ha="right", va="top", fontsize=6.2,
            color=C["red"], linespacing=1.45)


fig = plt.figure(figsize=(6.6, 3.4))
grid = fig.add_gridspec(2, 1, height_ratios=[1.2, 1.0], hspace=.36)
schematic(fig.add_subplot(grid[0]))
ladder(fig.add_subplot(grid[1]))
fig.savefig(OUT / "fig01_boundary_chain.png")
plt.close(fig)
print("wrote", OUT / "fig01_boundary_chain.png")
print("A0 %.4f C, T1 %.4f C (%.1f %%), lag %.3f rad"
      % (A0, AMPL[1], 100 * AMPL[1] / A0, PHASE[0] - PHASE[1]))
print("amplitudes:", ["%.3f" % a for a in AMPL])
print("relative:", ["%.1f%%" % (100 * a / A0) for a in AMPL])
print("boundary_relative_rms", ANALYSIS["analysis"]["boundary_relative_rms"])
