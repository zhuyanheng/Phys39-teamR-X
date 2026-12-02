# Module 8 documentation index

| File | Purpose |
| --- | --- |
| `../README.md` | Module structure, programs, status, output locations and deadlines |
| `theory_and_analysis.md` | Periodic derivation, offline fitting/viewer, reproduction and uncertainty limits |
| `f1_derivation_kappa_nu.html` | Why the rod balance is divided by rho*c*A: slice energy balance → kappa = k/(rho c) and nu = hP/(rho c A) → s² = (nu + i omega)/kappa → kappa = omega/(2qq'); prints to `../output/pdf/F1_derivation_kappa_nu_Huang.pdf` |
| `q10_steady_state_derivation.html` | Q10: why a steady state cannot give k. Sets d(theta)/dt = 0 → single number m (so only h/k is observable), shows steady state is the omega→0 limit where the phase observable vanishes, and quantifies the room-reference sensitivity; prints to `../output/pdf/Q10_steady_state_derivation_Huang.pdf` |
| `f1_five_questions.html` | F1's five required questions in one pass — measurable boundary (hardware chain), conservation + Fourier → rod model, sensors → slopes q and q′, slopes → k and h with units and three-layer uncertainty, credibility/limits/next steps. Each section is a 30-second oral version + body + follow-up table; appendix A is a spoken script, B an English card, C twelve numbers plus a file map; prints to `../output/pdf/F1_five_questions_Huang.pdf` |
| `serial_protocol.md` | Commands, schema, events, timing and safety state |
| `transport_and_model_note_2026-11-18.md` | k/h conversion with sourced constants, conditioning and drift systematics, mean-profile cross-route, measured actuator response, remaining measurements |
| `verification.json` | Current software verification and build results |
| `source_manifest.json` | Original copied files and their source SHA-256 hashes |
| `../../docs/module_notes/module_08_angstrom.md` | Current setup and experimental evidence status |
| `../../docs/module_notes/module_08_lab_day_runbook_2026-11-04.md` | Ordered trials and acceptance gates |
| `../../docs/module_notes/module_08_modeling_app.md` | Implemented offline analysis and remaining experimental requirements |

Course evidence remains in repository-root `docs/`, consistent with Modules 1–7.

## Rebuilding the printed notes

The HTML files are self-contained (A4 `@page` rule, no external scripts). Figures and the PDF are regenerated from the repository root with:

```sh
.venv/bin/python Module_8/python/derivation_figures.py
.venv/bin/python Module_8/python/build_doc_pdf.py \
    Module_8/docs/f1_derivation_kappa_nu.html \
    Module_8/output/pdf/F1_derivation_kappa_nu_Huang.pdf
```

`build_doc_pdf.py` prints any self-contained HTML to PDF with headless Chrome; the same command works for `f1_study_guide.html`, `f1_oral_answers.html`, `f1_variables_table.html`, `q10_steady_state_derivation.html` and `f1_five_questions.html`.

The Q10 note draws its own three figures (degeneracy line, room-reference sensitivity, d.c. limit) with a separate script:

```sh
.venv/bin/python Module_8/python/q10_figures.py
```

The five-question note has one new figure (boundary chain plus the A0→T5 amplitude ladder, read from `m08_pi_p200s_analysis.json`) and reuses the handbook figures otherwise:

```sh
.venv/bin/python Module_8/python/f1_five_questions_figures.py
.venv/bin/python Module_8/python/build_doc_pdf.py \
    Module_8/docs/f1_five_questions.html \
    Module_8/output/pdf/F1_five_questions_Huang.pdf
```

## Building the final presentation deck

The 11-slide 16:9 deck is generated from a single script, so the styling stays
consistent and the numbers stay tied to the frozen analyses:

```sh
.venv/bin/python Module_8/python/ppt_assets.py        # cover art, apparatus strip, slice sketch
.venv/bin/python Module_8/python/build_final_deck.py  # -> output/Phys39A_Final_Presentation_Final.pptx
.venv/bin/python Module_8/python/preview_deck.py      # -> output/deck_preview/*.png + preview.pdf
```

`build_final_deck.py` holds the whole design system (navy `#0F3D5C`, ink, red for
failures, green for passing checks, Arial + Times New Roman italic for Greek
symbols, sub/superscripts via the `^{}`/`_{}` markup, footer provenance on every
slide). `preview_deck.py` redraws each slide with matplotlib so the layout can be
checked without PowerPoint; it is a proof, not a renderer — flattened subscripts
and single-run text styling are expected there.

| Output | What it is |
| --- | --- |
| `../output/Phys39A_Final_Presentation_Final.pptx` | the deliverable (11 slides, speaker notes on every slide) |
| `../output/deck_preview/*.png` | per-slide layout proof |
| `../output/deck_preview/Phys39A_Final_Presentation_Final_preview.pdf` | same proofs as one PDF |
| `../figures/ppt/{cover_hero,apparatus_map,slice_deck}.png` | deck-specific artwork |

## Building the F1 write-up

The course requires the write-up to be exported from
`docs/assessments/final_thermal_transport_analysis.md`; that markdown file is the
single source and this repository ships the exporter:

```sh
.venv/bin/python Module_8/python/build_writeup_pdf.py --output /path/to/F1_Huang_Zhu_writeup.pdf
```

`build_writeup_pdf.py` converts the markdown subset used there (headings,
paragraphs, bullets, pipe tables, figures with captions, display equations,
fenced code, note boxes) into a self-contained A4 HTML in the same visual
language as the other notes, prints it with headless Chrome, and stamps each
page with the full current Git hash and a page number. To prepare the Moodle
files, run the exporter from a clean checkout of the pushed analysis commit.
Export the presentation used in class as PDF and cite that same full hash there.
With no `--output`, the write-up is generated in `Module_8/output/pdf/`.

## Rebuilding the speaking script

The deck is the single source of truth. Every slide carries its speaker notes
in Presenter-View form: a bold header (`SPEAKER · timing · slide n label`) and
then one paragraph per cue, with stage directions in square brackets and
hand-offs marked `>>`. `build_script_docx.py` reads those notes and prints them
as a rehearsal script in the team's own styles (`Title`, `Heading 1`,
`Delivery`, `Stage Direction`, `Rehearsal Note`), so the printable script can
never drift from the deck. The original hand-written script is only used as a
style template and is never modified.

```sh
.venv/bin/python Module_8/python/build_script_docx.py
# -> output/Phys39A_Final_Presentation_Script_v2.docx
```

Slides 1–8 carry the 9:25 talk (1,106 words, 111–123 wpm per slide); slides
9–11 carry Q&A answers, each headed with its owner.

