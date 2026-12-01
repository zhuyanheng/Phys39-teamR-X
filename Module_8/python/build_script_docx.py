"""Print the speaker notes of the deck as a rehearsal script (.docx).

The deck is the single source of truth: this reads
output/Phys39A_Final_Presentation_Final.pptx, takes every slide's notes
(bold header = speaker + timing, then one paragraph per cue) and lays them out
in the team's own script styles (Title / Heading 1 / Delivery / Stage Direction
/ Rehearsal Note / Normal).

It writes output/Phys39A_Final_Presentation_Script_v2.docx and never touches the
original hand-written script.
"""
import re
from pathlib import Path

from docx import Document
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[2]
DECK = ROOT / "Module_8/output/Phys39A_Final_Presentation_Final.pptx"
SRC = ROOT / "Module_8/output/Phys39A_Final_Presentation_Script.docx"
DST = ROOT / "Module_8/output/Phys39A_Final_Presentation_Script_v2.docx"

SLIDE_TITLES = {
    1: "The experiment",
    2: "Making the temperature signal",
    3: "How heat moves through the rod",
    4: "What the sensors recorded",
    5: "Getting the two slopes",
    6: "What the slopes tell us",
    7: "Checking the model",
    8: "Results across the five periods",
    9: "Q&A  Instrument and PI",
    10: "Q&A  Derivation and phase",
    11: "Q&A  Settling and uncertainty",
}

REHEARSAL = [
    "Xavier speaks on slides 1 through 4 and 8. Ricky speaks on slides 5 through "
    "7.",
    "Target finish 9:25. Brackets mark cues. Slides 9 to 11 are for questions: 9 "
    "the instrument and PI settings (Xavier), 10 the derivation and phase "
    "convention (Ricky), 11 settling and uncertainty (Ricky, with Xavier on the "
    "geometry bound).",
]


def name_case(text):
    """'RICKY (Xavier on the geometry bound)' -> 'Ricky (Xavier on the geometry bound)'."""
    return re.sub(r"(^|\()(\w)", lambda m: m.group(1) + m.group(2).upper(), text.lower())


def sentence_case(text):
    return text[:1].upper() + text[1:] if text else text


def read_notes(deck):
    """[(speaker, timing, [paragraphs])] in slide order."""
    out = []
    for slide in Presentation(str(deck)).slides:
        paras = [p.text.strip() for p in slide.notes_slide.notes_text_frame.paragraphs]
        paras = [p for p in paras if p]
        head = paras[0] if paras else ""
        m = re.match(r"(.+?)\s+·\s+(\d+:\d+–\d+:\d+)\s+·", head)
        if m:
            speaker = name_case(m.group(1))
            timing = m.group(2)
        else:                      # Q&A slides have no timing
            parts = [x.strip() for x in head.split("·")]
            owner = parts[1].replace(" owns this slide", "") if len(parts) > 1 else ""
            topic = parts[2] if len(parts) > 2 else ""
            speaker = "Q&A — %s" % name_case(owner) if owner else "Q&A"
            timing = sentence_case(topic)
        out.append((speaker, timing, paras[1:]))
    return out


def build():
    notes = read_notes(DECK)
    doc = Document(str(SRC))
    body = doc.element.body
    for p in list(doc.paragraphs):
        body.remove(p._element)

    def para(style):
        p = doc.add_paragraph()
        p.style = doc.styles[style]
        return p

    para("Title").add_run("PHYS 39A Final Presentation Script")
    para("Delivery").add_run("Aluminum rod heat transport")
    for line in REHEARSAL:
        para("Rehearsal Note").add_run(line)

    for i, (speaker, timing, cues) in enumerate(notes, start=1):
        para("Heading 1").add_run("Slide %d  %s" % (i, SLIDE_TITLES.get(i, "")))
        label = speaker if not timing else "%s     %s" % (speaker, timing)
        para("Delivery").add_run(label)
        for cue in cues:
            if cue.startswith("["):
                para("Stage Direction").add_run(cue)
            elif cue.startswith(">>"):
                para("Normal").add_run(cue.lstrip("> ").strip()).bold = True
            else:
                para("Normal").add_run(cue)

    doc.save(str(DST))
    words = sum(len(c.split()) for _, _, cues in notes for c in cues)
    print("wrote", DST)
    print("  %d slides, %d words of cue text" % (len(notes), words))


if __name__ == "__main__":
    build()

