"""Plot the 200 s finite-rod reconstruction and residuals used in the F1 write-up."""

import csv
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/module8-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from angstrom_fit import finite_response

MODULE = Path(__file__).resolve().parents[2]
PROCESSED = MODULE / "data/processed/five_period_review"
OUTPUT = MODULE / "figures/f1_submission/fig07_reconstruction.png"

plt.rcParams.update({
    "font.size": 8.5, "axes.titlesize": 9.5, "axes.labelsize": 8.5,
    "axes.grid": True, "grid.alpha": .25, "grid.linewidth": .6,
    "legend.fontsize": 7.3, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 170, "savefig.bbox": "tight", "savefig.pad_inches": .02,
})
C = dict(blue="#1f4e79", orange="#c55a11", grey="#666666", teal="#0f6e6e")


def read_window(period):
    fit_file = PROCESSED / f"m08_pi_p{period}s_analysis.json"
    a = json.loads(fit_file.read_text())
    t0, t1 = a["analysis"]["start_s"], a["analysis"]["end_s"]
    src = MODULE / "data/raw" / Path(a["source"]["raw"]).name
    rows = []
    with src.open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("run_state") != "RUNNING":
                continue
            try:
                t = float(r["time_s"])
            except (TypeError, ValueError):
                continue
            if t0 <= t <= t1:
                rows.append(r)
    t = np.array([float(r["time_s"]) for r in rows]) - t0
    keys = ("rod2_C", "rod3_C")
    cols = {k: np.array([float(r[k]) if r[k] not in ("", "nan") else np.nan for r in rows])
            for k in keys}
    return t, cols, a


def main():
    period = 200
    time, observed, record = read_window(period)
    result = record["analysis"]
    fits = result["channel_fits"]
    fitted = result["finite_periodic_fit"]
    length = result["geometry"]["analysis_length_m"]
    coefficients = fits["rod1_C"]["coefficients"]
    base_harmonic = complex(coefficients[1], -coefficients[2])
    carrier = np.exp(2j * np.pi * time / period)
    last_cycle = (result["complete_cycles"] - 1) * period
    fig, axes = plt.subplots(2, 2, figsize=(6.6, 3.5), sharex="col",
                             gridspec_kw={"height_ratios": [1.35, 1]})
    for index, channel in enumerate(("rod2_C", "rod3_C"), start=1):
        response = finite_response(fitted["q_per_m"], fitted["q_prime_per_m"],
                                   length, result["positions_m"][index])
        model = fits[channel]["mean_C"] + np.real(base_harmonic * response * carrier)
        residual = observed[channel] - model
        top, bottom = axes[:, index - 1]
        top.set_title(f"T{index + 1}")
        top.plot(time, observed[channel], color=C["blue"], lw=1, label="Measured")
        top.plot(time, model, color=C["orange"], lw=.9, ls="--", label="Model")
        top.legend(loc="upper left", ncol=2)
        bottom.plot(time, residual, color=C["teal"], lw=.8)
        bottom.axhline(0, color=C["grey"], lw=.6)
        rms = float(np.sqrt(np.mean(residual ** 2)))
        bottom.set_title(f"Five-cycle RMS: {rms:.3f} °C", fontsize=8.2)
        bottom.set_xlabel("Time in analysis window (s)")
        for ax in (top, bottom):
            ax.axvspan(last_cycle, result["complete_cycles"] * period,
                       color=C["orange"], alpha=.10, zorder=0)
    axes[0, 0].set_ylabel("Temperature (°C)")
    axes[1, 0].set_ylabel("Measured − model (°C)")
    fig.tight_layout()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT)
    plt.close(fig)
    print("wrote", OUTPUT)


if __name__ == "__main__":
    main()
