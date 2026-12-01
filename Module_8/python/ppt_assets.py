"""Generate the deck's cover art and a small 'apparatus map' strip.

Outputs (Module_8/figures/ppt/):
  cover_hero.png      2000 x 1125 px (13.333 x 7.5 in at 150 dpi), full-bleed cover
  apparatus_map.png   annotated rod strip used on the boundary slide

Pure matplotlib; no measurements are drawn, this is a schematic.
"""
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/module8-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Module_8/figures/ppt"
OUT.mkdir(parents=True, exist_ok=True)

NAVY_DARK = "#061726"
NAVY = "#0F3D5C"
NAVY_LIGHT = "#1A567E"
CYAN = "#4FC3F7"
ORANGE = "#E97132"
WHITE = "#F2F7FB"
X_MM = [0, 38.5, 89.5, 140.5, 191.5]
L_MM = 271.5


def cover():
    fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_axis_off()

    # base: navy gradient, light at the top and darker at the bottom-left (title area)
    ny, nx = 600, 1000
    v = np.linspace(0, 1, ny)[:, None]          # 0 bottom, 1 top
    h = np.linspace(0, 1, nx)[None, :]
    field = 0.62 * v + 0.38 * (1 - h)
    cmap = LinearSegmentedColormap.from_list(
        "navy", ["#030C15", "#0A2033", "#164766", "#1C5F86"])
    ax.imshow(field, extent=(0, 1, 0, 1), aspect="auto", cmap=cmap, zorder=0,
              origin="lower")

    # soft warm glow behind the near end of the rod
    gx, gy = np.meshgrid(np.linspace(0, 1, 500), np.linspace(0, 1, 350))
    glow = np.exp(-(((gx - 0.13) / 0.17) ** 2 + ((gy - 0.84) / 0.11) ** 2))
    ax.imshow(glow, extent=(0, 1, 0, 1), aspect="auto", zorder=1, alpha=.38,
              origin="lower",
              cmap=LinearSegmentedColormap.from_list("glow", [(0, 0, 0, 0), ORANGE]))

    # rod: warm at the TEC end, cooling downstream
    x0, x1, y0, y1 = 0.105, 1.02, 0.800, 0.855
    n = 300
    xs = np.linspace(x0, x1, n)
    t = (xs - x0) / (x1 - x0)
    warm = np.array([0.91, 0.44, 0.20])
    cool = np.array([0.11, 0.30, 0.44])
    for i in range(n - 1):
        f = (1 - t[i]) ** 3.2
        ax.fill_between([xs[i], xs[i + 1]], y0, y1,
                        color=warm * f + cool * (1 - f), lw=0, zorder=2)
    ax.fill_between([x0, x1], y1, y1 + .004, color="#BFD8E8", lw=0, alpha=.30, zorder=3)

    # TEC block, fully inside the canvas
    ax.add_patch(FancyBboxPatch((.014, .782), .078, .091, boxstyle="round,pad=0.003",
                                fc=ORANGE, ec="none", alpha=.95, zorder=4))
    ax.text(.053, .8275, "TEC", color="#0B2030", ha="center", va="center",
            fontsize=8.5, fontweight="bold", zorder=5)

    # sensors at their real fractions of the rod length
    for i, xm in enumerate(X_MM):
        x = x0 + (xm / L_MM) * (x1 - x0)
        ax.add_patch(Circle((x, .8275), .0130, fc=CYAN, ec="none", alpha=.16, zorder=5))
        ax.add_patch(Circle((x, .8275), .0056, fc=WHITE, ec="#0B2233", lw=.8, zorder=6))
        ax.text(x, .768, "T%d" % (i + 1), color=WHITE, ha="center", va="center",
                fontsize=9.5, alpha=.80, zorder=6)

    # decaying thermal wave
    xx = np.linspace(.10, .88, 600)
    env = .080 * np.exp(-2.5 * (xx - .10))
    ax.plot([.10, .88], [.688, .688], color=WHITE, lw=.6, alpha=.14, zorder=4)
    ax.plot(xx, .688 + env * np.sin(2 * np.pi * 3.0 * (xx - .10)), color=CYAN,
            lw=2.3, alpha=.95, zorder=6)
    ax.plot(xx, .688 + env, color=CYAN, lw=.7, ls=(0, (4, 3)), alpha=.28, zorder=5)
    ax.text(.895, .688, "T(x, t)", color=WHITE, fontsize=10.5, alpha=.50,
            va="center", ha="left", style="italic")

    fig.savefig(OUT / "cover_hero.png", facecolor="#04101B")
    plt.close(fig)
    print("wrote", OUT / "cover_hero.png")


def slice_deck():
    """Rod segment sketch sized for a 16:9 slide (larger type than the A4 figure)."""
    fig, ax = plt.subplots(figsize=(6.6, 2.35), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.6)
    ax.set_axis_off()

    rod = Rectangle((0.55, 1.15), 9.0, 1.15, fc="#E7EEF4", ec="#8DA3B4", lw=.9)
    ax.add_patch(rod)
    ax.add_patch(Rectangle((4.05, 1.15), 0.95, 1.15, fc="#F6D9C7", ec="#C0552B",
                           lw=1.1, hatch="///"))
    ax.text(4.52, 1.72, "Δx", ha="center", va="center", fontsize=9.5,
            color="#8A3A18", fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.10", fc="#FDF6F1", ec="none"))

    # axial fluxes
    ax.annotate("", xy=(3.85, 1.72), xytext=(2.55, 1.72),
                arrowprops=dict(arrowstyle="-|>", color="#0F3D5C", lw=1.6))
    ax.text(3.12, 1.95, "Q(x)", ha="center", fontsize=9.5, color="#0F3D5C")
    ax.annotate("", xy=(5.95, 1.72), xytext=(5.15, 1.72),
                arrowprops=dict(arrowstyle="-|>", color="#0F3D5C", lw=1.6))
    ax.text(5.60, 1.95, "Q(x+Δx)", ha="center", fontsize=9.5, color="#0F3D5C")

    # side loss
    for xa in (4.25, 4.52, 4.79):
        ax.annotate("", xy=(xa, 3.05), xytext=(xa, 2.34),
                    arrowprops=dict(arrowstyle="-|>", color="#C0552B", lw=1.3))
    ax.text(4.52, 3.18, "hP Δx θ", ha="center", fontsize=9.5, color="#C0552B")

    # dimensions
    ax.annotate("", xy=(0.55, 0.72), xytext=(4.05, 0.72),
                arrowprops=dict(arrowstyle="<|-|>", color="#6B7A86", lw=.8))
    ax.text(2.30, 0.48, "x", ha="center", va="top", fontsize=9, color="#6B7A86")
    ax.annotate("", xy=(5.00, 0.72), xytext=(9.55, 0.72),
                arrowprops=dict(arrowstyle="<|-|>", color="#6B7A86", lw=.8))
    ax.text(7.28, 0.48, "L − x", ha="center", va="top", fontsize=9, color="#6B7A86")
    ax.text(9.45, 2.34, "A, P", ha="right", va="bottom", fontsize=9, color="#5A6B78")

    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(OUT / "slice_deck.png", transparent=True)
    plt.close(fig)
    print("wrote", OUT / "slice_deck.png")


def apparatus():
    fig, ax = plt.subplots(figsize=(6.6, 1.30), dpi=200)
    ax.set_xlim(-82, 300)
    ax.set_ylim(-1.15, 0.95)
    ax.set_axis_off()
    # TEC block, entirely left of x = 0
    ax.add_patch(Rectangle((-74, -0.26), 58, 0.52, fc="#E97132", ec="none", alpha=.92))
    ax.text(-45, 0.0, "TEC\nA0", ha="center", va="center", color="white",
            fontsize=7.8, fontweight="bold", linespacing=1.35)
    ax.add_patch(Rectangle((-4, -0.22), 286, 0.44, fc="#D5E1EA", ec="#8DA3B4", lw=.7))
    for i, xm in enumerate(X_MM):
        ax.plot([xm], [0.26], marker="^", ms=5.0, color="#0F3D5C", clip_on=False)
        ax.text(xm, 0.36, "T%d" % (i + 1), ha="center", va="bottom", fontsize=8.0,
                color="#0F3D5C", fontweight="bold")
        ax.text(xm, -0.28, "%.0f" % xm, ha="center", va="top", fontsize=6.6,
                color="#6B7A86")
    ax.text(139, -0.72,
            "aluminium rod  ·  d = 12.77 mm  ·  L = 271.5 mm  ·  x in mm from T1",
            ha="center", va="top", fontsize=6.9, color="#5A6B78")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(OUT / "apparatus_map.png", transparent=True)
    plt.close(fig)
    print("wrote", OUT / "apparatus_map.png")


if __name__ == "__main__":
    cover()
    apparatus()
    slice_deck()
