"""Build the F1 final-presentation deck (11 slides, 16:9).

Design system ("Report Navy + editorial cover + KPI tiles"):
  white ground, navy #0F3D5C, ink #1A1A1A, red #B03A2E (failure / caveat),
  green #2E7D4F (passing check), grey #6B7A86, hairline #CFD8DE.
Typography: Arial for text, Times New Roman italic for Greek symbols,
sub/superscripts through a tiny markup ("m^{2}", "T_{1}").

Every number below is copied from the frozen analyses named in the doc;
nothing is recomputed here.
"""
from pathlib import Path
import subprocess

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / "Module_8"
FIG = M / "figures"
OUT = M / "output/Phys39A_Final_Presentation_Final.pptx"

SW, SH = 13.333, 7.5
MARGIN = 0.67
NAVY = RGBColor(0x0F, 0x3D, 0x5C)
NAVY_LT = RGBColor(0x14, 0x50, 0x6E)
INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x6B, 0x7A, 0x86)
HAIR = RGBColor(0xCF, 0xD8, 0xDE)
RED = RGBColor(0xB0, 0x3A, 0x2E)
GREEN = RGBColor(0x2E, 0x7D, 0x4F)
PALE = RGBColor(0xF0, 0xF4, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xDD, 0xE3, 0xE8)
MUTED = RGBColor(0xF7, 0xF9, 0xFA)

SERIF_GREEK = set("κνρΩωθψΔσε∂Λμ")
def _short_commit():
    """The commit the deck was built from, so the slides and the write-up agree."""
    try:
        h = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=8", "HEAD"],
                           capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                               capture_output=True, text=True, check=True).stdout.strip()
        return h + (" + uncommitted" if dirty else "")
    except Exception:
        return "unknown"


PROVENANCE = "frozen analyses · commit %s · Module 8 · 2026-11-30" % _short_commit()

prs = Presentation()
prs.slide_width = Inches(SW)


# ----------------------------------------------------------------- xml helpers
def _border(cell, edge, color, width=6350):
    tcPr = cell._tc.get_or_add_tcPr()
    tag = {"L": "a:lnL", "R": "a:lnR", "T": "a:lnT", "B": "a:lnB"}[edge]
    ln = tcPr.find(qn(tag))
    if ln is None:
        ln = etree.SubElement(tcPr, qn(tag))
    ln.set("w", str(width))
    ln.set("cap", "flat")
    ln.set("cmpd", "sng")
    ln.set("algn", "ctr")
    for child in list(ln):
        ln.remove(child)
    fill = etree.SubElement(ln, qn("a:solidFill"))
    clr = etree.SubElement(fill, qn("a:srgbClr"))
    clr.set("val", color)


def _run(p, text, size, color, bold=False, italic=False, serif=False, baseline=None):
    r = p.add_run()
    r.text = text
    f = r.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    f.name = "Times New Roman" if serif else "Arial"
    if baseline:
        r.font._rPr.set("baseline", str(baseline))
    return r


def _segmented(p, chunk, size, color, bold, baseline):
    buf, greek = "", None
    for ch in chunk:
        g = ch in SERIF_GREEK
        if greek is None or g == greek:
            buf += ch
            greek = g
        else:
            _run(p, buf, size, color, bold, italic=greek, serif=greek,
                 baseline=baseline)
            buf, greek = ch, g
    if buf:
        _run(p, buf, size, color, bold, italic=bool(greek), serif=bool(greek),
             baseline=baseline)


def rich(p, text, size, color, bold=False):
    """Add runs; Greek letters become serif italic, ^{} and _{} set baseline."""
    i = 0
    while i < len(text):
        if text.startswith("^{", i) or text.startswith("_{", i):
            j = text.index("}", i)
            body = text[i + 2:j]
            base = 30000 if text[i] == "^" else -25000
            _segmented(p, body, size * 0.74, color, bold, base)
            i = j + 1
            continue
        nxt = [k for k in (text.find("^{", i), text.find("_{", i)) if k >= 0]
        end = min(nxt) if nxt else len(text)
        _segmented(p, text[i:end], size, color, bold, None)
        i = end


def box(slide, x, y, w, h, fill=None, line=None, line_w=0.75, rounded=False):
    shp = slide.shapes.add_shape(5 if rounded else 1, Inches(x), Inches(y),
                                 Inches(w), Inches(h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    tf = shp.text_frame
    tf.word_wrap = True
    return shp

prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


def txt(slide, x, y, w, h, text, size=15, color=INK, bold=False,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.18,
        space_after=0, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after if i == len(text.split("\n")) - 1 else 0)
        if italic:
            _run(p, line, size, color, bold, italic=True)
        else:
            rich(p, line, size, color, bold)
    return tb


def bullets(slide, x, y, w, items, size=14.5, color=INK, gap=8, dot=NAVY):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w),
                                  Inches(0.46 * len(items) + 0.40))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.22
        p.space_after = Pt(gap)
        r = p.add_run()
        r.text = "▪  "
        r.font.size = Pt(size)
        r.font.color.rgb = dot
        r.font.name = "Arial"
        rich(p, item, size, color)
    return tb


def rule(slide, x, y, w, color=HAIR, width=0.75):
    ln = slide.shapes.add_connector(1, Inches(x), Inches(y), Inches(x + w), Inches(y))
    ln.line.color.rgb = color
    ln.line.width = Pt(width)


def chrome(slide, page, kicker="PHYS 39A  /  TEAM R&X"):
    rule(slide, MARGIN, 6.93, 12.0)
    txt(slide, MARGIN, 7.03, 4.6, 0.24, kicker, 10, GREY)
    txt(slide, 5.4, 7.03, 6.4, 0.24, PROVENANCE, 9, GREY, align=PP_ALIGN.RIGHT)
    txt(slide, 12.02, 7.02, 0.65, 0.24, "%02d" % page, 10, NAVY, bold=True,
        align=PP_ALIGN.RIGHT)


def heading(slide, title, claim):
    txt(slide, MARGIN, 0.40, 12.0, 0.60, title, 29, NAVY, bold=True, spacing=1.0)
    txt(slide, MARGIN, 1.10, 11.6, 0.50, claim, 17.5, NAVY_LT, spacing=1.12)


def takeaway(slide, text):
    box(slide, MARGIN, 6.27, 12.0, 0.51, fill=PALE)
    box(slide, MARGIN, 6.27, 0.05, 0.51, fill=NAVY)
    txt(slide, MARGIN + 0.22, 6.27, 11.55, 0.51, text, 12.5, NAVY,
        anchor=MSO_ANCHOR.MIDDLE, spacing=1.08)


def kpi(slide, x, y, w, h, value, sub, vsize=26, accent=NAVY):
    box(slide, x, y, w, h, fill=WHITE, line=CARD, line_w=1.0)
    box(slide, x, y, 0.04, h, fill=accent)
    txt(slide, x + 0.22, y + 0.12, w - 0.36, 0.52, value, vsize, accent, bold=True,
        spacing=1.0)
    txt(slide, x + 0.22, y + h - 0.52, w - 0.36, 0.40, sub, 9.5, GREY,
        spacing=1.15)


def figure(slide, path, x, y, max_w, max_h, align="center", border=True,
           valign="center"):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w, h = iw * scale, ih * scale
    if align == "center":
        x = x + (max_w - w) / 2
    elif align == "right":
        x = x + max_w - w
    top = y if valign == "top" else y + (max_h - h) / 2
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(top),
                                   width=Inches(w), height=Inches(h))
    if border:
        pic.line.color.rgb = HAIR
        pic.line.width = Pt(0.75)
    return pic


def notes_script(slide, header, paras):
    """Speaker notes: bold header (speaker + timing), then one paragraph per cue."""
    tf = slide.notes_slide.notes_text_frame
    tf.text = ""
    p0 = tf.paragraphs[0]
    run = p0.add_run()
    run.text = header
    run.font.bold = True
    run.font.size = Pt(11)
    p0.space_after = Pt(6)
    for text in paras:
        p = tf.add_paragraph()
        r = p.add_run()
        r.text = text
        r.font.size = Pt(11)
        p.space_after = Pt(5)


def new_slide():
    return prs.slides.add_slide(BLANK)


# --------------------------------------------------------------- speaker notes
# The full speaking script, one entry per slide.  Header = speaker + timing;
# each paragraph is one cue.  Stage directions are in square brackets.
NOTES = {}

NOTES[1] = ("XAVIER  ·  0:00–0:30  ·  slide 1 (cover)", [
    "Hi, I'm Xavier, and this is Ricky. We used an aluminum rod to ask two "
    "questions. How easily does heat move along the rod? How quickly does heat "
    "leave its surface?",
    "We heated and cooled one end over and over, then measured how the "
    "temperature signal changed along the rod. This is the Angstrom method.",
])

NOTES[2] = ("XAVIER  ·  0:30–1:40  ·  slide 2 (boundary)", [
    "The Python program sends a repeating temperature target to the Arduino, and "
    "records the readings. The Arduino compares that target with the thermistor "
    "on the TEC — the module that heats and cools the rod.",
    "[POINT — the TEC on the left of the diagram, then along the rod.]",
    "The PI controller uses the error right now and the error added up over time, "
    "and sets the power from both. The H-bridge sets the direction — heat or cool "
    "— and the PWM signal sets how hard it drives.",
    "Here is the split that matters: the controller only looks at the TEC, and the "
    "five rod sensors are measured but never fed back. So the boundary the model "
    "receives is the T1 we actually measured — about a third of the requested "
    "amplitude survives the interface, and it arrives about three quarters of a "
    "radian late. We measure that loss; we never model it.",
])

NOTES[3] = ("XAVIER  ·  1:40–2:45  ·  slide 3 (energy balance)", [
    "One piece of notation first: theta is the temperature above room temperature. "
    "Every equation on this slide is written in theta.",
    "[POINT — the short piece of rod, then the equations on the right.]",
    "Take this short piece of rod. Heat comes in from the left, some leaves "
    "through the right, and some leaves through the side. Whatever is left changes "
    "the temperature of the piece. Fourier's law tells us how heat flows along the "
    "rod. Newton's law of cooling tells us how fast it leaks from the surface: "
    "faster when the surface is further above room temperature.",
    "Putting those together gives the balance on the right, and dividing by rho c A "
    "gives the line underneath. Kappa is how fast temperature changes spread along "
    "the rod. Nu is how fast the rod loses heat through the side. Every term is "
    "watts per meter.",
])

NOTES[4] = ("XAVIER  ·  2:45–3:55  ·  slide 4 (measured)", [
    "Here is the same record folded into one two-hundred-second period: five "
    "cycles averaged, every curve centred on its own mean, so the decay is "
    "visible instead of hidden by the four-degree offset between sensors.",
    "[POINT — T1's peak, then follow the dots marching to the right.]",
    "From T1 outward the amplitude drops from one point seven degrees to a tenth "
    "of a degree, and the peak arrives later at every sensor — ninety seconds "
    "later by T5.",
    "[POINT — the table on the right.]",
    "Amplitude here means from the middle of the wave to its peak, not peak to "
    "peak — so one point six nine is a size, not a temperature. Two numbers: "
    "the amplitude halves every four point four centimetres, and each sensor "
    "adds about twenty-three seconds.",
    "This run came closest to our stability targets, but size and timing still "
    "drift, so every number here is diagnostic.",
    ">> HAND-OFF TO RICKY: \"Ricky will turn these curves into numbers.\"",
])

NOTES[5] = ("RICKY  ·  3:55–5:20  ·  slide 5 (two slopes)", [
    "Thanks, Xavier. We start by fitting a smooth wave to each temperature curve. "
    "The fit gives two numbers: the amplitude, which is how far the wave rises "
    "above its own mean, and "
    "the phase, which is where the peak falls in the cycle. T1 is our starting "
    "point for both.",
    "[POINT — the top row, then the bottom row. Stay in the 200 s column.]",
    "The top row is amplitude on a log scale against distance. The points fall "
    "close to a straight line, and the line drops because the signal gets smaller. "
    "The size of that drop is q.",
    "The bottom row is the phase: further down the rod the peak comes later, so the "
    "phase falls, and we keep it continuous past minus pi. The slope's size is q "
    "prime. The axis counts the phase itself, which is negative, so the printed "
    "number carries a minus sign.",
    "We used T1 through T3. By T4 and T5 the signal is on the noise floor. These "
    "two lines show where the slopes come from. For the numbers we report, we use "
    "a fit that includes the end of the rod.",
])

NOTES[6] = ("RICKY  ·  5:20–6:30  ·  slide 6 (k and h)", [
    "[POINT — the equations, then the last two rows of the table.]",
    "With the drive frequency and the two slopes we can get both properties. "
    "Divide the angular frequency by twice the product of q and q prime: that is "
    "kappa, the thermal diffusivity. Multiply kappa by the difference between q "
    "squared and q prime squared: that is nu, the side-loss rate.",
    "The frequency is doing real work here. A steady-state run would only give us "
    "the ratio of the two properties. The frequency is what turns one equation "
    "into two.",
    "Then density and specific heat turn kappa into k, and the same values plus "
    "the rod's shape turn nu into h.",
    "For the two-hundred-second run, k comes out at about one hundred sixty-one, "
    "plus or minus four, and h at about nine point four, plus or minus four point "
    "two. Those bars cover only what we could propagate analytically, not a full "
    "uncertainty budget.",
])
NOTES[7] = ("RICKY  ·  6:30–7:55  ·  slide 7 (checks)", [
    "Before we trust that number, we checked three things.",
    "[POINT — the three numbers across the top, then the Biot plot.]",
    "First, the time domain. We drove the model with the measured T1 and compared "
    "it with T2 and T3. Across all five cycles the difference is about four "
    "hundredths of a degree. That is the same data we fitted, so it is a "
    "consistency check, not an independent test.",
    "Second, the end of the rod. Using the finite end instead of an infinite rod "
    "changes the predicted wave by at most about a third of a percent at the first "
    "three sensors.",
    "Third, the cross-section. The Biot number is about two times ten to the minus "
    "four, against a threshold of one tenth, so one temperature per cross-section "
    "is safe.",
    "One more check: using the average temperature along the rod instead of the "
    "oscillating part gives a higher loss estimate at two hundred seconds. That "
    "route depends on how we fix room temperature, so it stays a cross-check, not "
    "the answer.",
    ">> HAND-OFF TO XAVIER: \"Xavier will show how the five periods compare.\"",
])

NOTES[8] = ("XAVIER  ·  7:55–9:25  ·  slide 8 (results)", [
    "[POINT — the highlighted 200 s row, then down the k column, then the h column.]",
    "We ran five periods, from one hundred to five hundred seconds. The "
    "conductivity stays close — one hundred sixty-one to one hundred sixty-nine, "
    "about one percent across five independent frequencies — and that overlaps the "
    "reference range for this alloy.",
    "The side-loss estimates are looser: nine to eighteen, same order as the "
    "reference ten. At one hundred seconds the loss rate even changed sign when we "
    "changed how we handled the drift, so we quote no h there.",
    "So what do we claim? Heat travels with k of about one hundred sixty-five, plus "
    "or minus five watts per meter-kelvin. Heat leaves the side with h of order "
    "ten, which we can only defend to a factor of two, because h lives in the "
    "difference between q squared and q prime squared.",
    "All five runs missed at least one of our stability checks, so these are "
    "diagnostic numbers. Next we would repeat the two-hundred and five-hundred "
    "second runs, measure room temperature independently, and see how well h "
    "repeats.",
    ">> CLOSE: \"Thank you.\"  (then Q&A — see notes on slides 9–11)",
])

NOTES[9] = ("Q&A  ·  XAVIER owns this slide  ·  instrument and PI", [
    "Use this slide only if asked about the hardware or the controller. Do not "
    "present it.",
    "Loop: the PI controller closes on A0, the TEC cold face. T1 to T5 are measured "
    "and never fed back — that is why the boundary is a measurement, not a setpoint.",
    "The 200 s run used 35 ± 5 °C, Kp = 50 PWM/°C, Ki = 0.3 PWM/(°C·s), PWM limit "
    "96 of 255, 10–45 °C operating window, T1 < 56 °C, 2 s heartbeat.",
    "If asked why we skipped the common-bath calibration: all six probes sat in one "
    "bath, so their offsets are common-mode and cancel in amplitude ratios and in "
    "phase differences — the two quantities the fit uses. Gains are not covered by "
    "that argument and stay in the uncertainty budget.",
])

NOTES[10] = ("Q&A  ·  RICKY owns this slide  ·  derivation and phase", [
    "Use this slide only if asked to derive the two relations, or about the phase "
    "sign convention.",
    "Start from theta = theta0 exp(i omega t - s x) with s = q + i q'. Substitute: "
    "i omega = kappa s squared - nu. Compare imaginary parts: omega = 2 kappa q q'. "
    "Compare real parts: nu = kappa (q squared - q' squared).",
    "Phase convention: T_i = T-mean + B_i cos(omega t + psi_i); unwrap psi across "
    "the positions; a positive lag means a later downstream peak.",
    "One-line answer to 'why not steady state': the frequency supplies the second "
    "equation. At omega = 0 the phase slope vanishes and only nu/kappa survives.",
    "Finite tip: F(x)/F(0) = cosh[s(L - x)] / cosh(sL); using it instead of the "
    "semi-infinite form moves the reported quantities by 0.2–0.35 % at T1–T3.",
])

NOTES[11] = ("Q&A  ·  RICKY (Xavier on the geometry bound)  ·  settling", [
    "Use this slide only if asked how settled the runs were, or about uncertainty.",
    "Headline: no window passed our pre-registered tolerances, so every number is "
    "diagnostic. 200 s came closest: the mean span passes at 0.093 °C, but the "
    "amplitude span (8.1 %) and the phase span (0.140 rad) do not.",
    "Uncertainty layers: conditional repeatability (kappa 2–5 %, nu 40–78 %); "
    "frequency-to-frequency scatter 0.8 %; then systematics — sensor position, "
    "channel offset, drift, end condition, scan skew (−0.08 %), material "
    "properties (±1.5 %).",
    "Geometry: a ±1 mm bound per ruler gap moves k by about ±5 % at 200 s.",
    "100 s is the method limit, not a result: q' > q implies nu < 0, which no "
    "passive side loss can produce.",
])





def table(slide, x, y, w, rows, col_frac, row_h=0.36, size=10.5,
          aligns=None, dim=(), marks=None, header_size=None):
    """Plain table: navy header, hairline row rules only, no vertical lines."""
    nrow, ncol = len(rows), len(rows[0])
    gf = slide.shapes.add_table(nrow, ncol, Inches(x), Inches(y), Inches(w),
                                Inches(row_h * nrow))
    tbl = gf.table
    tbl.first_row = False
    tbl.horz_banding = False
    total = sum(col_frac)
    for i, f in enumerate(col_frac):
        tbl.columns[i].width = Inches(w * f / total)
    for r in range(nrow):
        tbl.rows[r].height = Inches(row_h)
    for r in range(nrow):
        for c in range(ncol):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.07)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            is_head = r == 0
            cell.fill.fore_color.rgb = NAVY if is_head else (
                MUTED if r in dim else WHITE)
            for edge in ("T", "R", "L"):
                _border(cell, edge, "FFFFFF", 300)
            _border(cell, "B", "0F3D5C" if is_head else "CFD8DE",
                    12700 if is_head else 6350)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.0
            if aligns:
                p.alignment = aligns[c]
            colour = WHITE if is_head else (GREY if r in dim else INK)
            if marks and (r, c) in marks:
                colour = marks[(r, c)]
            rich(p, str(rows[r][c]), header_size or size if is_head else size,
                 colour, bold=is_head)
    return tbl



# ------------------------------------------------------------------- slides
def slide_cover():
    s = new_slide()
    s.shapes.add_picture(str(FIG / "ppt/cover_hero.png"), 0, 0,
                         width=Inches(SW), height=Inches(SH))
    txt(s, MARGIN, 3.10, 9.6, 0.26,
        "PHYS 39A   ·   MODULE 8   ·   TEAM R&X", 10.5,
        RGBColor(0x9F, 0xC4, 0xDC))
    txt(s, MARGIN, 3.48, 10.4, 1.60,
        "Measuring Heat Transport\nin an Aluminum Rod", 40, WHITE, bold=True,
        spacing=1.06)
    box(s, MARGIN + 0.02, 5.26, 0.90, 0.045, fill=RGBColor(0xE9, 0x71, 0x32))
    txt(s, MARGIN, 5.50, 9.9, 0.70,
        "An Angstrom-method experiment: conductivity from amplitude decay,\n"
        "side-loss coefficient from phase lag", 17, RGBColor(0xCF, 0xE3, 0xF0),
        spacing=1.25)
    txt(s, MARGIN, 6.62, 11.9, 0.26,
        "Ricky Huang   ·   Yanheng (Xavier) Zhu        2026-11-30", 11,
        RGBColor(0x8F, 0xA9, 0xBD))
    notes_script(s, *NOTES[1])


def slide_boundary():
    s = new_slide()
    heading(s, "Creating and Measuring the Thermal Boundary",
            "The boundary is the T1 we measure — not the setpoint we send.")
    figure(s, FIG / "f1_five/fig01_boundary_chain.png", MARGIN, 1.78, 7.05, 4.30)
    x = 7.95
    bullets(s, x, 1.86, 4.72, [
        "Firmware owns the clock: the phase accumulator and the samples share "
        "one millis(), so no clock skew can fake a phase slope.",
        "PI closes the loop on A0, the TEC cold face, with a 3.5 heating/cooling "
        "ratio and a ±96 PWM limit.",
        "T1–T5 are measured only — never inside the loop.",
    ], size=13.5, gap=9)
    kpi(s, x, 4.28, 2.28, 1.06, "35 %", "of the requested amplitude\nsurvives at T1",
        vsize=24)
    kpi(s, x + 2.40, 4.28, 2.32, 1.06, "0.74 rad", "A0 → T1 lag\n(24 s at 200 s)",
        vsize=21)
    txt(s, x, 5.46, 4.72, 0.60,
        "Ceramic, solder and contact resistance cost 65 % of the amplitude and "
        "add 0.74 rad — all of it measured, none of it modelled.", 11, GREY,
        spacing=1.2)
    takeaway(s, "Boundary condition = measured T1(t).  Control error stays out "
                "of the physics.")
    chrome(s, 2)
    notes_script(s, *NOTES[2])


def slide_balance():
    s = new_slide()
    heading(s, "Energy Balance on a Segment of the Rod",
            "Store = conducted in − conducted out − side loss.  Every term is W/m.")
    figure(s, FIG / "ppt/slice_deck.png", MARGIN, 2.30, 5.85, 2.25, valign="top")
    txt(s, MARGIN, 4.72, 5.85, 1.00,
        "κ and ν are quotients: a diffusivity and a rate. Dividing by ρcA is "
        "what makes both coefficients independent of the rod's mass and "
        "length.", 12, GREY, spacing=1.3)
    x = 6.52
    txt(s, x, 1.86, 6.15, 0.30,
        "ρcA Δx ∂θ/∂t = Q̇_{x} − Q̇_{x+Δx} − hP Δx θ", 17, INK)
    txt(s, x, 2.30, 6.15, 0.30,
        "Fourier:  Q̇ = −kA ∂θ/∂x      Newton:  Q̇_{side} = hP Δx θ", 14, GREY)
    rule(s, x, 2.78, 6.15)
    txt(s, x, 2.94, 6.15, 0.46, "ρcA ∂θ/∂t = kA ∂^{2}θ/∂x^{2} − hP θ", 21, NAVY,
        bold=True)
    txt(s, x, 3.58, 6.15, 0.46, "∂θ/∂t = κ ∂^{2}θ/∂x^{2} − νθ", 21, NAVY, bold=True)
    txt(s, x, 4.20, 6.15, 0.70,
        "κ = k/(ρc)  [m^{2}/s]        ν = hP/(ρcA) = 4h/(ρc d)  [1/s]\n"
        "θ = T − T_{room}", 15, INK, spacing=1.35)
    txt(s, x, 5.14, 6.15, 0.80,
        "Both left- and right-hand sides are W/m; κ is m^{2}/s and ν is 1/s. The "
        "next slide turns this into two measurable slopes.", 12, GREY,
        spacing=1.25)
    takeaway(s, "The lateral term −νθ is what splits decay from lag — without it "
                "κ and h could not be separated.")
    chrome(s, 3)
    notes_script(s, *NOTES[3])


def slide_measured():
    s = new_slide()
    heading(s, "What the Sensors Recorded",
            "Every sensor sees a smaller amplitude that arrives later — both changes "
            "are big enough to measure.")
    figure(s, FIG / "ppt/fig04_one_cycle.png", MARGIN, 1.80, 7.62, 4.05)
    x = 8.52
    txt(s, x, 1.84, 4.14, 0.50,
        "Amplitude = how far the fitted 200 s wave rises above its own mean, i.e. "
        "half the peak-to-peak. Delay = peak time after T1.", 9.5, GREY, spacing=1.2)
    table(s, x, 2.36, 4.14,
          [["Sensor", "Amplitude (°C)", "% of T1", "Delay (s)"],
           ["T1", "1.69", "100 %", "0"],
           ["T2", "0.92", "54 %", "18"],
           ["T3", "0.42", "25 %", "43"],
           ["T4", "0.20", "12 %", "66"],
           ["T5", "0.10", "6 %", "92"]],
          [0.24, 0.30, 0.20, 0.26], row_h=0.335, size=10.5,
          aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
    txt(s, x, 4.48, 4.14, 0.26, "TWO NUMBERS TO REMEMBER", 9, GREY, bold=True)
    txt(s, x, 4.76, 4.14, 0.78,
        "Amplitude halves about every 4.4 cm.\nEach sensor adds about 23 s of delay.",
        12.5, NAVY, bold=True, spacing=1.35)
    txt(s, x, 5.42, 4.14, 0.62,
        "Noise floor 0.034–0.043 °C — T4/T5 sit on it, so only T1–T3 enter the "
        "transport fit.", 9.5, GREY, spacing=1.2)
    takeaway(s, "Both effects are visible before any fitting: the amplitude halves "
                "about every 4.4 cm, and each sensor adds ≈23 s. Those two facts "
                "become q and q′.")
    chrome(s, 4)
    notes_script(s, *NOTES[4])



def slide_slopes():
    s = new_slide()
    heading(s, "Amplitude Decay and Phase Lag",
            "Two straight lines: log-amplitude gives q, unwrapped phase gives q′.")
    figure(s, FIG / "f1_handbook/fig04_spatial_fit.png", MARGIN, 1.78, 8.05, 4.30)
    x = 8.95
    kpi(s, x, 1.86, 3.72, 1.10, "q = 15.65 m^{−1}", "amplitude slope\n200 s, finite-tip fit",
        vsize=20)
    kpi(s, x, 3.10, 3.72, 1.10, "q′ = 15.06 m^{−1}", "phase slope\n200 s, finite-tip fit",
        vsize=20)
    bullets(s, x, 4.40, 3.70, [
        "Fit three numbers per sensor: mean, amplitude, phase.",
        "Unwrap first — 4.2 rad accumulate across 19 cm.",
        "T1–T3 only; T4/T5 are on the noise floor.",
    ], size=11.5, gap=6)
    takeaway(s, "q and q′ are the real and imaginary parts of one complex root, "
                "s = q + iq′ — not two independent experiments.")
    chrome(s, 5)
    notes_script(s, *NOTES[5])


def slide_kh():
    s = new_slide()
    heading(s, "From the Slopes to k and h",
            "Two slopes, four algebraic steps, one conductivity.")
    x = MARGIN
    eqs = [("κ = ω / (2 q q′)", "diffusivity  [m^{2}/s]"),
           ("ν = κ (q^{2} − q′^{2})", "side-loss rate  [1/s]"),
           ("k = ρ c κ", "conductivity  [W/(m·K)]"),
           ("h = ρ c (A/P) ν = ρ c (d/4) ν", "side coefficient  [W/(m^{2}·K)]")]
    y = 1.86
    for eq, note in eqs:
        txt(s, x, y, 5.9, 0.40, eq, 20, NAVY, bold=True)
        txt(s, x + 0.02, y + 0.42, 5.9, 0.24, note, 10.5, GREY)
        y += 0.92
    txt(s, x, 5.66, 5.9, 0.55,
        "ω = 2π/τ   ·   A/P = d/4 for a round rod   ·   ρ = 2700 kg/m^{3}, "
        "c = 896 J/(kg·K)", 11, GREY, spacing=1.2)
    table(s, 7.05, 1.88, 5.28,
          [["Quantity", "Estimate", "Unit"],
           ["Diffusivity κ", "(6.66 ± 0.14) × 10^{−5}", "m^{2}/s"],
           ["Loss rate ν", "(1.21 ± 0.49) × 10^{−3}", "s^{−1}"],
           ["Conductivity k", "161.2 ± 3.9", "W/(m·K)"],
           ["Side coefficient h", "9.4 ± 4.2", "W/(m^{2}·K)"]],
          [0.42, 0.36, 0.22], row_h=0.44, size=11.5,
          aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
    txt(s, 7.05, 4.30, 5.28, 0.50,
        "200 s worked example.  Across five periods k = 163–169 and "
        "h = 9.3–18.2 W/(m^{2}·K).", 11.5, GREY, spacing=1.25)
    kpi(s, 7.05, 4.94, 5.28, 1.10, "164.5", "W/(m·K), five-period mean — "
        "handbook 6061-T6 gives 166–172", vsize=26)
    takeaway(s, "h needs A/P = d/4, not P/A — and it is a factor-of-two "
                "statement, never “h = 14 ± 2”.")
    chrome(s, 6)
    notes_script(s, *NOTES[6])



def slide_checks():
    s = new_slide()
    heading(s, "Model Checks Against the Measurements",
            "Three independent checks pass before we quote a number.")
    cards = [
        ("Time domain", "0.043 °C", "RMS residual at T2 and T3 across all five "
                                    "fitted cycles", GREEN),
        ("Finite length", "0.35 %", "largest finite-vs-semi-infinite difference "
                                    "at T1–T3, 200 s", NAVY),
        ("Transverse Biot", "1.85 × 10^{−4}", "one temperature per cross-section; "
                                              "the threshold is 0.1", NAVY),
    ]
    w, gap = 3.82, 0.24
    for i, (name, value, note, colour) in enumerate(cards):
        x = MARGIN + i * (w + gap)
        box(s, x, 1.80, w, 1.62, fill=WHITE, line=CARD, line_w=1.0)
        txt(s, x + 0.20, 1.94, w - 0.40, 0.26, name.upper(), 9.5, GREY, bold=True)
        txt(s, x + 0.20, 2.22, w - 0.40, 0.46, value, 23, colour, bold=True,
            spacing=1.0)
        txt(s, x + 0.20, 2.78, w - 0.40, 0.56, note, 11, INK, spacing=1.2)
    figure(s, FIG / "f1_handbook/fig15_biot.png", MARGIN, 3.64, 7.35, 2.50,
           valign="top")
    bullets(s, 8.35, 3.70, 4.30, [
        "The transverse Biot number h d/(4k) uses the measured h and k, not a "
        "textbook value.",
        "Even with h forced to 60 W/(m²·K) it stays below 10^{−3}.",
        "Finite length is a separate question from one-dimensionality.",
    ], size=11.5, gap=7)
    takeaway(s, "One-dimensionality is checked, not assumed — and it does not "
                "depend on knowing h well.")
    chrome(s, 7)
    notes_script(s, *NOTES[7])


def slide_results():
    s = new_slide()
    heading(s, "Transport Results Across Five Periods",
            "k repeats to 0.8 %; h does not repeat at all.")
    table(s, MARGIN, 1.86, 6.45,
          [["Period", "k  [W/(m·K)]", "h  [W/(m^{2}·K)]"],
           ["100 s", "163.3 ± 3.8", "unreliable (ν < 0)"],
           ["200 s", "161.2 ± 3.9", "9.4 ± 4.2"],
           ["300 s", "165.1 ± 8.4", "9.3 ± 7.3"],
           ["400 s", "169.2 ± 5.1", "18.2 ± 4.4"],
           ["500 s", "163.4 ± 7.6", "16.9 ± 4.5"]],
          [0.20, 0.40, 0.40], row_h=0.50, size=11.5,
          aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
          dim=(1,), marks={(1, 2): RED})
    txt(s, MARGIN, 5.46, 6.45, 0.62,
        "κ = ω/(2qq′) from five independent frequencies: 6.66–6.99 × 10^{−5} "
        "m^{2}/s, scatter 0.8 %.", 11.5, GREY, spacing=1.25)
    figure(s, FIG / "f1_handbook/fig08_kappa.png", 7.30, 1.82, 5.25, 2.95,
           valign="top")
    bullets(s, 7.30, 5.06, 5.25, [
        "The 200 s row is the worked example used on slides 5–6.",
        "h doubles at 400–500 s: ν is a difference of two nearly equal numbers.",
    ], size=11.5, gap=7)
    takeaway(s, "Five frequencies agreeing on κ is the evidence that the periodic "
                "model applies; the h spread is conditioning, not scatter.")
    chrome(s, 8)
    notes_script(s, *NOTES[8])



def slide_sensors():
    s = new_slide()
    heading(s, "Sensors, Setpoints and PI Control",
            "All six probes sat in one bath, so their offsets are common-mode.")
    figure(s, FIG / "ppt/apparatus_map.png", MARGIN, 1.80, 11.6, 1.95)
    table(s, MARGIN, 3.86, 6.05,
          [["Setting", "Value"],
           ["Request", "35 ± 5 °C, 200 s period"],
           ["K_{p}", "50 PWM/°C"],
           ["K_{i}", "0.3 PWM/(°C·s)"],
           ["PWM limit", "96 of 255"],
           ["Safety", "10–45 °C · T1 < 56 °C · 2 s heartbeat"]],
          [0.36, 0.64], row_h=0.36, size=10.5,
          aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
    bullets(s, 7.05, 3.92, 5.60, [
        "We skipped the common-bath calibration: all six probes saw the same "
        "bath, so offsets are common-mode.",
        "Common-mode offsets cancel in amplitude ratios and in phase "
        "differences — the two quantities the fit uses.",
        "Channel gains are not covered by that argument, so they stay in the "
        "uncertainty budget.",
    ], size=11.5, gap=8)
    takeaway(s, "The skip is stated as a limitation, not hidden behind a table "
                "we never filled in.")
    chrome(s, 9)
    notes_script(s, *NOTES[9])



def slide_derivation():
    s = new_slide()
    heading(s, "Angstrom Solution and Phase Convention",
            "One complex root s = q + iq′ carries both observables.")
    txt(s, MARGIN, 1.86, 6.30, 0.34, "θ = θ_{0} e^{iωt − s x},   s = q + i q′", 18, INK)
    rule(s, MARGIN, 2.30, 6.30)
    txt(s, MARGIN, 2.44, 6.30, 0.34, "iω = κ s^{2} − ν", 18, INK)
    txt(s, MARGIN, 2.86, 6.30, 0.40,
        "κ(q^{2} − q′^{2}) + i·2κ q q′ = iω", 16, GREY)
    box(s, MARGIN, 3.44, 6.30, 0.92, fill=PALE)
    txt(s, MARGIN + 0.22, 3.44, 5.90, 0.92,
        "ω = 2κ q q′          ν = κ(q^{2} − q′^{2})", 20, NAVY, bold=True,
        anchor=MSO_ANCHOR.MIDDLE)
    txt(s, MARGIN, 4.58, 6.30, 0.28, "FINITE INSULATED TIP", 9.5, GREY, bold=True)
    txt(s, MARGIN, 4.86, 6.30, 0.34,
        "F(x)/F(0) = cosh[ s(L − x) ] / cosh( sL )", 17, INK)
    txt(s, MARGIN, 5.36, 6.30, 0.72,
        "The transport table uses the finite-tip form; the semi-infinite "
        "formula differs by 0.2–0.35 % at T1–T3.", 11, GREY, spacing=1.2)
    box(s, 7.25, 1.86, 5.40, 2.66, fill=WHITE, line=CARD, line_w=1.0)
    txt(s, 7.45, 1.98, 5.00, 0.26, "PHASE CONVENTION", 9.5, GREY, bold=True)
    txt(s, 7.45, 2.26, 5.00, 0.34, "T_{i}(t) = T̄_{i} + B_{i} cos(ωt + ψ_{i})",
        15, INK)
    txt(s, 7.45, 2.72, 5.00, 2.16,
        "Unwrap ψ across the positions: T1 −2.41 → T3 −3.75 crosses −π, so the "
        "raw atan2 jumps by 2π.\n"
        "Positive lag = ψ_{1} − ψ_{i}: a downstream peak is later, never "
        "earlier.\n"
        "Fitting without unwrapping destroys q′ — the most common error in "
        "Angstrom analysis.", 11.5, INK, spacing=1.25, space_after=6)
    takeaway(s, "ω supplies the second equation; a steady state (ω = 0) would "
                "leave only ν/κ — the Q10 argument in one line.")
    chrome(s, 10)
    notes_script(s, *NOTES[10])


def slide_settling():
    s = new_slide()
    heading(s, "Settling and the Validity of the Result",
            "No window passed our own gate — so every number is diagnostic.")
    rows = [["Period", "mean  ≤0.10 °C", "amp.  ≤5 %", "phase  ≤0.10 rad"],
            ["100 s", "0.168", "25.9 %", "0.181"],
            ["200 s", "0.093", "8.1 %", "0.140"],
            ["300 s", "0.166", "25.3 %", "0.268"],
            ["400 s", "0.311", "7.5 %", "0.191"],
            ["500 s", "0.129", "6.9 %", "0.224"]]
    vals = [[None, None, None],
            [0.168, 25.9, 0.181], [0.093, 8.1, 0.140], [0.166, 25.3, 0.268],
            [0.311, 7.5, 0.191], [0.129, 6.9, 0.224]]
    lims = [0.10, 5.0, 0.10]
    x0, y0, row_h = MARGIN, 1.86, 0.44
    col_w = [1.30, 1.68, 1.50, 1.72]
    cx = [x0]
    for w in col_w[:-1]:
        cx.append(cx[-1] + w)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            best = (r == 0)
            if best:
                colour, fill = WHITE, NAVY
            elif c == 0:
                colour, fill = INK, WHITE
            elif vals[r][c - 1] > lims[c - 1]:
                colour, fill = RED, RGBColor(0xF8, 0xE6, 0xE3)
            else:
                colour, fill = GREEN, RGBColor(0xE7, 0xF1, 0xEA)
            box(s, cx[c], y0 + r * row_h, col_w[c], row_h, fill=fill)
            rule(s, cx[c], y0 + (r + 1) * row_h, col_w[c], HAIR, 0.75)
            txt(s, cx[c] + 0.12, y0 + r * row_h, col_w[c] - 0.18, row_h, val,
                10.5 if best else 12, colour, bold=best,
                anchor=MSO_ANCHOR.MIDDLE)
    txt(s, MARGIN, y0 + 6 * row_h + 0.12, 6.4, 0.28,
        "Red = above the pre-registered threshold for that metric.", 10.5, GREY)
    txt(s, MARGIN, y0 + 6 * row_h + 0.60, 6.4, 0.80,
        "The thresholds were fixed before the accepted window was chosen: the "
        "criterion came first, the interval second.", 11.5, GREY, spacing=1.3)
    bullets(s, 7.35, 1.92, 5.30, [
        "200 s came closest: the mean span passes at 0.093 °C, but amplitude "
        "(8.1 %) and phase (0.140 rad) still fail.",
        "A ±1 mm geometry bound moves k by about ±5 % at 200 s.",
        "Mean profile m^{2} = 24.0 m^{−2} against ν/κ = 18.2 m^{−2}: same order, "
        "not closed.",
        "Scan skew 0.17 s is quantified: κ changes by −0.08 %.",
    ], size=11.5, gap=9)
    takeaway(s, "We report cycle-to-cycle ranges, not a confidence interval — and "
                "the 100 s failure is part of the result.")
    chrome(s, 11)
    notes_script(s, *NOTES[11])



def main():
    slide_cover()
    slide_boundary()
    slide_balance()
    slide_measured()
    slide_slopes()
    slide_kh()
    slide_checks()
    slide_results()
    slide_sensors()
    slide_derivation()
    slide_settling()

    cp = prs.core_properties
    cp.title = "Measuring Heat Transport in an Aluminum Rod"
    cp.subject = ("Angstrom-method experiment: thermal conductivity from amplitude "
                  "decay, side-loss coefficient from phase lag")
    cp.author = "Ricky Huang; Yanheng (Xavier) Zhu"
    cp.keywords = "PHYS 39A, Module 8, Angstrom method, thermal conductivity"
    cp.comments = ("Numbers from Module_8/data/processed (five_period_review, "
                   "transport_note); figures from Module_8/figures. "
                   "Built by Module_8/python/build_final_deck.py.")
    cp.category = "Final presentation"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("wrote", OUT, "(%.1f kB)" % (OUT.stat().st_size / 1024))


if __name__ == "__main__":
    main()

