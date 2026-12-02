# Module 8 · Ångström experiment and final thermal transport

A Peltier module drives periodic temperature changes at the base of an aluminum rod. An Arduino controls the boundary and records six thermistors through the Python acquisition GUI. Offline fits use the measured amplitude decay and phase lag along the rod to estimate thermal diffusivity and side heat loss.

## Deliverables

| File | Contents |
| --- | --- |
| [F1 write-up PDF](output/pdf/F1_Huang_Zhu_writeup.pdf) · [Markdown source](../docs/assessments/final_thermal_transport_analysis.md) | Method, five-period analysis, model checks and uncertainty |
| [F1 slides PDF](output/pdf/F1_Huang_Zhu_slides.pdf) · [PowerPoint](output/pptx/F1_Huang_Zhu_slides.pptx) | Presentation and editable deck |
| [F1 speaking script](output/docx/F1_Huang_Zhu_speaking_script.docx) | Talking points and presenter cues |
| [A5 report PDF](output/pdf/A5_Zhu.pdf) · [Markdown source](../docs/assessments/a5_angstrom_derivation_plan.md) | Derivation and measured, analytical and simulated rod responses |

The F1 PDFs both cite analysis commit `49e48bd818d1213cdc5d48358d24c9a6da0a31a9`. The five PI records cover 100, 200, 300, 400 and 500 s. Their mean conductivity estimate is 164.5 W/(m·K). Every retained window missed the strict stationarity criterion, so the results are diagnostic. The inferred side-loss coefficient is more sensitive to drift and fit uncertainty. [Five-period review](docs/five_period_review_2026-11-18.md) · [Transport analysis](docs/transport_and_model_note_2026-11-18.md)

## Setup

Create the environment from the repository root. The macOS launchers use `.venv/bin/python` in that directory.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r Module_8/python/requirements.txt
```

| Launcher | Use |
| --- | --- |
| [`run_rod_acquisition.command`](run_rod_acquisition.command) | Live six-channel acquisition. Pass `--preview` to open without serial discovery or logging. |
| [`run_angstrom_analysis.command`](run_angstrom_analysis.command) | Offline viewer for saved measurements, time fits, spatial fits and residuals. |
| [`run_simulation.command`](run_simulation.command) | Offline one-lump raw-PWM simulator with six S18.3 presets. |

The hardware GUI requires the [Module 8 v2 sketch](arduino/module_08_rod_controller/module_08_rod_controller.ino) at 115200 baud and the adjacent `angstrom_core.h`. Close other serial applications before connecting. Select **Connect (output off)** and check all six readings. Load a [plan](config/README.md), verify calibration and gains, and enter the measured ambient reference. **Upload plan** leaves output off. **Start schedule** starts the Arduino timing and control loop. Use **STOP** to turn output off. After a latched fault, clear the cause and reset the fault before uploading again. [Serial protocol and safety state](docs/serial_protocol.md) · [Lab runbook](../docs/module_notes/module_08_lab_day_runbook_2026-11-04.md)

## Evidence and reproduction

| Path | Contents |
| --- | --- |
| [Data index](data/DATASET_INDEX.md) | Measurement CSVs, serial logs, saved plans and linked results by run |
| [Data layout](data/README.md) | Raw, processed, simulation, calibration and reference files |
| [Configuration](config/README.md) | Acquisition presets, sensor geometry, analysis template and simulation setups |
| [Analysis programs](python/analysis/) | Fit, settling, control comparison, transport and report-figure scripts |
| [F1 figures](figures/f1_submission/) | Seven figures in write-up order |
| [Technical documentation](docs/README.md) | Theory, evidence notes, Stage 2 worksheet and serial protocol |

From the repository root, run the offline tests and reproduce the analysis with the commands below. Analysis commands regenerate derived tables and plots.

```sh
QT_QPA_PLATFORM=offscreen .venv/bin/python -m unittest discover -s Module_8/python -t Module_8/python
.venv/bin/python Module_8/python/analysis/five_period_review.py
.venv/bin/python Module_8/python/analysis/transport_note.py
.venv/bin/python Module_8/python/analysis/f1_folded_cycle.py
.venv/bin/python Module_8/python/analysis/f1_reconstruction.py
```

For custom fits, fill the [analysis template](config/analysis_plan.json) with a source CSV, selected intervals and measured geometry. [Theory and CLI usage](docs/theory_and_analysis.md)
