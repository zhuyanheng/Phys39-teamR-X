"""Render an approximate visual proof of a .pptx (no PowerPoint required).

Reads shapes with python-pptx and redraws them with matplotlib on a 13.333x7.5 in
canvas: rectangles, text boxes (wrapping measured from the real font), pictures
and tables.  Output: one PNG per slide plus a combined PDF.

This is a *proof*, not a renderer: sub/superscripts are flattened and text is
laid out with Arial metrics, so expect 1-2 px of drift.
"""
import io
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/module8-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from PIL import Image
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[2]
DECK = ROOT / "Module_8/output/Phys39A_Final_Presentation_Final.pptx"
OUT = ROOT / "Module_8/output/deck_preview"
PREVIEW_NAME = "Phys39A_Final_Presentation_Final_preview"
EMU = 914400.0


def colour_of(c):
    try:
        v = c.rgb
    except Exception:
        return None
    if v is None:
        return None
    return "#%02X%02X%02X" % (v[0], v[1], v[2])


def para_runs(p):
    out = []
    for r in p.runs:
        f = r.font
        size = f.size.pt if f.size else 15
        try:
            col = colour_of(f.color) or "#1A1A1A"
        except Exception:
            col = "#1A1A1A"
        out.append((r.text, size, bool(f.bold), bool(f.italic), col,
                    f.name or "Arial"))
    return out


def wrap(text, size, bold, italic, family, max_pt, renderer, fig):
    if not text:
        return [""]
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        t = fig.text(0, 0, trial, fontsize=size, family=family,
                     fontweight="bold" if bold else "normal",
                     fontstyle="italic" if italic else "normal")
        width = t.get_window_extent(renderer).width * 72.0 / fig.dpi
        t.remove()
        if width <= max_pt or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def draw_text(ax, shp, renderer, fig, S, zo=2):
    tf = shp.text_frame
    left = shp.left / EMU
    top = shp.top / EMU
    w_in = shp.width / EMU
    h_in = shp.height / EMU
    anchor = str(tf.vertical_anchor or "TOP")
    # first pass: lay out every paragraph into lines, measure the total height
    blocks = []
    for p in tf.paragraphs:
        runs = para_runs(p)
        text = "".join(r[0] for r in runs)
        if not text.strip():
            blocks.append(([], 15, "", None))
            continue
        _, size, bold, italic, col, fam = runs[0]
        spacing = p.line_spacing or 1.15
        lines = wrap(text, size, bold, italic, fam, w_in * 72 - 2, renderer, fig)
        blocks.append((lines, size, text, (bold, italic, col, fam, spacing,
                                           str(p.alignment or "LEFT"),
                                           (p.space_after.pt if p.space_after else 0))))
    total = 0.0
    for lines, size, text, style in blocks:
        if not lines:
            total += 0.14
        else:
            total += len(lines) * size / 72.0 * style[4] + style[6] / 72.0
    y = top + 0.02
    if "MIDDLE" in anchor:
        y = top + max(0.0, (h_in - total) / 2.0)
    elif "BOTTOM" in anchor:
        y = top + max(0.0, h_in - total)
    worst = "The "
    for lines, size, text, style in blocks:
        if not lines:
            y += 0.14
            continue
        bold, italic, col, fam, spacing, align, after = style
        x_anchor, ha = left, "left"
        if "CENTER" in align:
            x_anchor, ha = left + w_in / 2, "center"
        elif "RIGHT" in align:
            x_anchor, ha = left + w_in, "right"
        for ln in lines:
            ax.text(x_anchor, y + size / 72.0 * 0.66, ln, fontsize=size, color=col,
                    family=fam, ha=ha, va="bottom",
                    fontweight="bold" if bold else "normal",
                    fontstyle="italic" if italic else "normal", zorder=zo)
            y += size / 72.0 * spacing
        y += after / 72.0
        worst = text
    if total > h_in + 0.03 and "TOP" in anchor:
        print("   ! overflow %.2f > %.2f in : %r" % (total, h_in, worst[:48]))


def draw_table(ax, shp, S, renderer, fig, zo=2):
    tbl = shp.table
    left = shp.left / EMU
    top = shp.top / EMU
    widths = [c.width / EMU for c in tbl.columns]
    heights = [r.height / EMU for r in tbl.rows]
    y = top
    for r, row in enumerate(tbl.rows):
        x = left
        for c, cell in enumerate(row.cells):
            fill = "#FFFFFF"
            try:
                if cell.fill.type is not None:
                    fill = colour_of(cell.fill.fore_color) or "#FFFFFF"
            except Exception:
                pass
            ax.add_patch(Rectangle((x, y), widths[c], heights[r], facecolor=fill,
                                   edgecolor="#CFD8DE", linewidth=.4, zorder=1))
            tf = cell.text_frame
            if tf.paragraphs and tf.paragraphs[0].runs:
                runs = para_runs(tf.paragraphs[0])
                text = "".join(r[0] for r in runs)
                _, size, bold, _, col, fam = runs[0]
                align = str(tf.paragraphs[0].alignment or "LEFT")
                ha, xa = "left", x + 0.07
                if "RIGHT" in align:
                    ha, xa = "right", x + widths[c] - 0.07
                elif "CENTER" in align:
                    ha, xa = "center", x + widths[c] / 2
                ax.text(xa, y + heights[r] / 2, text, fontsize=size, color=col,
                        family=fam, ha=ha, va="center", zorder=zo,
                        fontweight="bold" if bold else "normal")
            x += widths[c]
        y += heights[r]



def render():
    prs = Presentation(str(DECK))
    S = prs.slide_width / EMU
    H = prs.slide_height / EMU
    OUT.mkdir(parents=True, exist_ok=True)
    pdf_path = OUT / (PREVIEW_NAME + ".pdf")
    with PdfPages(str(pdf_path)) as pdf:
        for idx, slide in enumerate(prs.slides, start=1):
            fig = plt.figure(figsize=(S, H), dpi=110)
            ax = fig.add_axes([0, 0, 1, 1])
            ax.set_xlim(0, S)
            ax.set_ylim(H, 0)
            ax.set_axis_off()
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            ax.add_patch(Rectangle((0, 0), S, H, facecolor="white",
                                   edgecolor="none", zorder=-5))
            for zi, shp in enumerate(slide.shapes):
                try:
                    if shp.shape_type == 13:  # picture
                        img = Image.open(io.BytesIO(shp.image.blob))
                        ax.imshow(img, extent=(shp.left / EMU,
                                               (shp.left + shp.width) / EMU,
                                               (shp.top + shp.height) / EMU,
                                               shp.top / EMU),
                                  aspect="auto", zorder=zi)
                        continue
                    if shp.has_table:
                        draw_table(ax, shp, S, renderer, fig, zi)
                        continue
                    fill = line = None
                    try:
                        if shp.fill.type is not None:
                            fill = colour_of(shp.fill.fore_color)
                    except Exception:
                        pass
                    try:
                        line = colour_of(shp.line.color)
                    except Exception:
                        pass
                    w = max(shp.width / EMU, 0.0)
                    h = max(shp.height / EMU, 0.0)
                    if fill or line:
                        ax.add_patch(Rectangle((shp.left / EMU,
                                                shp.top / EMU), w, h,
                                               facecolor=fill or "none",
                                               edgecolor=line or "none",
                                               linewidth=.6, zorder=zi))
                    if shp.has_text_frame and shp.text_frame.text.strip():
                        draw_text(ax, shp, renderer, fig, S, zi)
                except Exception as exc:
                    print("   ? shape skipped:", type(exc).__name__, exc)
            fig.savefig(OUT / ("slide_%02d.png" % idx), dpi=110)
            pdf.savefig(fig)
            plt.close(fig)
            print("slide %02d rendered" % idx)
    print("wrote", pdf_path)


if __name__ == "__main__":
    render()

