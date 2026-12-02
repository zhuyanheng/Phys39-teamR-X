"""Render docs/assessments/final_thermal_transport_analysis.md to F1 write-up PDF.

The markdown file is the single source (the course requires the write-up to be
"exported from docs/assessments/final_thermal_transport_analysis.md").  This
converts the small subset of markdown used there - headings, paragraphs,
bullets, pipe tables, images with captions, $$ display equations, inline
**bold** / *italic* / `code`, and > note boxes - into a self-contained A4 HTML
in the same visual language as the other Module 8 notes, then prints it with
headless Chrome.

Every {{COMMIT}} placeholder is replaced with the full hash of HEAD (and a
"+dirty" marker if the tree is not clean), so the PDF always cites the commit it
was built from.
"""
from __future__ import annotations

import argparse
import html
import io
import pathlib
import re
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
MD = ROOT / "docs/assessments/final_thermal_transport_analysis.md"
PDF = ROOT / "Module_8/output/pdf/F1_Huang_Zhu_writeup.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4; margin: 15mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: "PingFang SC","Hiragino Sans GB","Arial Unicode MS",sans-serif;
       font-size: 9.6pt; line-height: 1.55; color: #1a1a1a; margin: 0; }
h1 { font-size: 16pt; margin: 0 0 6pt; color: #0f3d5c; letter-spacing: .2pt;
     page-break-after: avoid; }
h1.pb { margin-top: 14pt; }
h2 { font-size: 12pt; margin: 13pt 0 4pt; padding-bottom: 2pt;
     border-bottom: 1.1pt solid #0f3d5c; color: #0f3d5c; page-break-after: avoid; }
h3 { font-size: 10.2pt; margin: 9pt 0 3pt; color: #14506e; page-break-after: avoid; }
p { margin: 3.5pt 0; text-align: left; }
ul { margin: 3pt 0 3pt 16pt; padding: 0; }
li { margin: 1.6pt 0; text-align: left; }
.f { font-family: Menlo,"SF Mono",Consolas,monospace; font-size: 8.4pt;
     background: #f7f9fb; border-left: 3pt solid #0f3d5c; padding: 5pt 8pt;
     margin: 6pt 0; white-space: pre-wrap; line-height: 1.5;
     page-break-inside: avoid; }
.sub { font-size: 11pt; color: #14506e; margin: 2pt 0 0; }
.meta { font-size: 8.8pt; color: #555; margin: 10pt 0 14pt; line-height: 1.6;
        border-top: .8pt solid #cfd8de; border-bottom: .8pt solid #cfd8de;
        padding: 6pt 0; }
code { font-family: Menlo,"SF Mono",Consolas,monospace; font-size: 8.3pt;
       background: #f2f4f6; padding: 0 1.5pt; border-radius: 2pt; }
.eq { font-family: "Times New Roman","Songti SC",serif; font-size: 11.4pt;
      text-align: center; margin: 7pt 0; line-height: 1.4;
      page-break-inside: avoid; }
.note { background: #eef6f1; border-left: 3pt solid #2e7d4f; padding: 5pt 8pt;
        margin: 7pt 0; font-size: 9.2pt; page-break-inside: avoid; }
.warn { background: #fdf1ef; border-left: 3pt solid #b03a2e; padding: 5pt 8pt;
        margin: 7pt 0; font-size: 9.2pt; page-break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0 8pt; font-size: 8.4pt; }
th { background: #0f3d5c; color: #fff; text-align: left; padding: 3pt 4pt;
     font-weight: 600; font-size: 8.3pt; }
td { border-bottom: .6pt solid #cfd8de; padding: 2.6pt 4pt; vertical-align: top; }
tr:nth-child(even) td { background: #f7f9fa; }
tr { page-break-inside: avoid; }
figure { margin: 7pt 0 9pt; page-break-inside: avoid; text-align: center; }
figure img { max-width: 84%; border: .6pt solid #dbe3e8; border-radius: 2pt; }
figcaption { font-size: 8.4pt; color: #333; margin-top: 3pt; text-align: left;
             line-height: 1.45; }
.sym { color: #b03a2e; font-weight: 700; font-style: italic;
       font-family: "Times New Roman","Songti SC",serif; }
"""


def commit_stamp() -> str:
    try:
        h = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                           capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                               capture_output=True, text=True, check=True).stdout.strip()
        return h + (" + uncommitted changes" if dirty else "")
    except Exception:
        return "COMMIT_UNKNOWN"


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"\b([κνρΩωθψΔσ])\b", r'<span class="sym">\1</span>', text)
    return text


def convert(md_text: str) -> str:
    lines = md_text.split("\n")
    out, i = [], 0
    h1_seen = 0
    while i < len(lines):
        line = lines[i].rstrip()

        if line.startswith("```"):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append('<div class="f">%s</div>' % html.escape("\n".join(buf)))
            continue

        if line.startswith("$$"):
            body = line[2:]
            if body.rstrip().endswith("$$"):
                body = body.rstrip()[:-2]
                i += 1
            else:
                parts = [body.strip()]
                i += 1
                closed = False
                while i < len(lines) and not closed:
                    nxt = lines[i].strip()
                    if nxt.endswith("$$"):
                        parts.append(nxt[:-2])
                        closed = True
                    else:
                        parts.append(nxt)
                    i += 1
                body = " ".join(p for p in parts if p)
            out.append('<div class="eq">%s</div>' % html.escape(body.strip()))
            continue

        if line.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
            cap, src = m.group(1), m.group(2)
            path = (MD.parent / src).resolve()
            out.append('<figure><img src="%s"><figcaption>%s</figcaption></figure>'
                       % (path.as_uri(), inline(cap)))
            i += 1
            continue

        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            out.append("<table><thead><tr>"
                       + "".join("<th scope=\"col\">%s</th>" % inline(c) for c in head)
                       + "</tr></thead><tbody>")
            for r in body:
                out.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>")
            out.append("</tbody></table>")
            continue

        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").strip())
                i += 1
            cls = "warn" if any(b.lower().startswith(("do not", "never")) for b in buf) else "note"
            out.append('<div class="%s">%s</div>'
                       % (cls, " ".join(inline(b) for b in buf if b)))
            continue

        if line.startswith("- "):
            items = []
            while i < len(lines) and (lines[i].startswith("- ")
                                      or (lines[i].startswith("  ") and items
                                          and lines[i].strip())):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:].strip())
                else:                      # continuation line of the previous item
                    items[-1] += " " + lines[i].strip()
                i += 1
            out.append("<ul>" + "".join("<li>%s</li>" % inline(x) for x in items) + "</ul>")
            continue

        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            level, text = len(m.group(1)), inline(m.group(2))
            if level == 1:
                cls = ' class="pb"' if h1_seen >= 3 else ""
                h1_seen += 1
                out.append("<h1%s>%s</h1>" % (cls, text))
            elif level == 2:
                out.append("<h2>%s</h2>" % text)
            else:
                out.append("<h3>%s</h3>" % text)
            i += 1
            continue

        if line.startswith("*") and line.endswith("*") and not line.startswith("**"):
            out.append('<p class="sub">%s</p>' % inline(line.strip("*")))
            i += 1
            continue

        if not line.strip():
            i += 1
            continue

        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#|\||- |> |!\[|\$\$)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append("<p>%s</p>" % inline(" ".join(buf)))
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=pathlib.Path, default=PDF)
    args = parser.parse_args()
    output = args.output.resolve()
    md_text = MD.read_text(encoding="utf-8")
    stamp = commit_stamp()
    md_text = md_text.replace("{{COMMIT}}", stamp)
    body = convert(md_text)
    html_doc = ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
                "<title>F1 thermal-transport analysis</title><style>%s</style>"
                "</head><body>\n%s\n</body></html>" % (CSS, body))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="f1-writeup-") as directory:
        tmp = pathlib.Path(directory) / "writeup.html"
        tmp.write_text(html_doc, encoding="utf-8")
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
             "--user-data-dir=%s/profile" % directory,
             "--print-to-pdf=%s" % output, "--virtual-time-budget=8000", tmp.as_uri()],
            capture_output=True, text=True, check=True)
    stamp_footer(output, stamp)
    print("commit:", stamp)
    print("wrote", output, "(%.1f kB)" % (output.stat().st_size / 1024))


def stamp_footer(pdf: pathlib.Path, stamp: str):
    """Every page carries the frozen commit and a page number."""
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen.canvas import Canvas

    writer = PdfWriter(clone_from=io.BytesIO(pdf.read_bytes()))
    for number, page in enumerate(writer.pages, start=1):
        width, height = map(float, (page.mediabox.width, page.mediabox.height))
        overlay = io.BytesIO()
        canvas = Canvas(overlay, pagesize=(width, height))
        canvas.setFont("Helvetica", 7.2)
        canvas.setFillGray(.45)
        canvas.drawString(40, 22, f"PHYS 39A · Team R&X · F1 write-up · commit {stamp}")
        canvas.drawRightString(width - 40, 22, f"{number} / {len(writer.pages)}")
        canvas.save()
        overlay.seek(0)
        page.merge_page(PdfReader(overlay).pages[0])
    writer.write(pdf)


if __name__ == "__main__":
    main()

