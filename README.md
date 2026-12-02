# Phys 39A · Team R&X

Ricky Huang and Yanheng (Xavier) Zhu built and tested a six-channel instrument for measuring heat transport in an aluminum rod. This repository follows the work from Arduino measurements and thermoelectric cooler (TEC) control through the final Ångström-method experiment.

## Final submission

| Deliverable | File |
| --- | --- |
| F1 write-up | [PDF](Module_8/output/pdf/F1_Huang_Zhu_writeup.pdf) · [Markdown](docs/assessments/final_thermal_transport_analysis.md) |
| F1 presentation | [PDF](Module_8/output/pdf/F1_Huang_Zhu_slides.pdf) · [PowerPoint](Module_8/output/pptx/F1_Huang_Zhu_slides.pptx) |
| F1 speaking script | [Word document](Module_8/output/docx/F1_Huang_Zhu_speaking_script.docx) |
| F1 experiment and analysis | [Dataset index](Module_8/data/DATASET_INDEX.md) · [Five-period results](Module_8/docs/five_period_review_2026-11-18.md) · [Transport and uncertainty](Module_8/docs/transport_and_model_note_2026-11-18.md) |

The two submission PDFs cite the same [frozen analysis commit](https://github.com/zhuyanheng/Phys39-teamR-X/tree/49e48bd818d1213cdc5d48358d24c9a6da0a31a9). The five PI periods from 100 to 500 s gave a mean thermal conductivity of 164.5 W/(m·K). All five estimates are diagnostic because the measured windows missed the stationarity criterion. Side heat transfer was less tightly constrained. [F1 write-up](Module_8/output/pdf/F1_Huang_Zhu_writeup.pdf)

## Modules

| Module | Work | Starting point |
| --- | --- | --- |
| [1](Module_1/README.md) | Arduino digital I/O, ADC averaging and LED PWM | [Measurement records](Module_1/data/README.md) |
| [2](Module_2/README.md) | Thermistors, H-bridge and motor | [Instrument notes](docs/module_notes/module_02_instrument_pieces.md) |
| [3](Module_3/README.md) | Manual TEC control and first Python GUI | [Serial GUI](Module_3/python/README.md) |
| [4](Module_4/README.md) | Open-loop heating and cooling calibration | [A2 analysis](docs/assessments/a2_open_loop_tec.md) |
| [5](Module_5/README.md) | Proportional temperature control and droop | [Data and gain sweeps](Module_5/data/README.md) |
| [6](Module_6/README.md) | P/PI experiments and lumped thermal models | [A3 PDF](Module_6/output/pdf/A3_Huang_Zhu.pdf) |
| [7](Module_7/README.md) | Six-channel rod instrument and stationary-fin model | [A4 PDF](Module_7/output/pdf/A4_Zhu.pdf) |
| [8](Module_8/README.md) | Periodic rod experiment, simulation and transport fits | [A5 PDF](Module_8/output/pdf/A5_Zhu.pdf) · [Module 8 documentation](Module_8/docs/README.md) |

## Repository layout

| Path within a module | Contents |
| --- | --- |
| `arduino/` | Arduino sketches and C++ headers. Each `.ino` is in a folder with the same name. |
| `python/` | Control and acquisition GUIs, simulations, analysis scripts and tests. |
| `config/` | JSON experiment plans, analysis settings and sensor maps where used. |
| `data/` | Experimental CSVs, serial logs and plan snapshots. Modules 7–8 separate raw records, processed results and reference inputs. Module 8 also has a dedicated simulation directory. |
| `figures/` and `videos/` | Plots, diagrams, photographs and experiment videos. |
| `docs/` and `output/` | Technical notes and documents. Final files use format-specific directories such as `pdf/`, `pptx/` and `docx/`. |

Cross-module [lab notes](docs/module_notes/) and [assessment sources](docs/assessments/) live in the root `docs/` directory. Keep measured files grouped by acquisition stem so each CSV stays traceable to its serial log and saved plan.

## Running the code

Open the relevant sketch in Arduino IDE, select the board and port, and follow the module's firmware and serial instructions. Close the Arduino Serial Monitor before opening a Python acquisition GUI. The early sketches use 9600 baud, while the Module 8 controller uses 115200 baud.

From the repository root, create the Python environment and install the dependencies for the module you intend to run. For Module 8, use its [setup and launcher instructions](Module_8/README.md#setup). Module 6 documents a separate [simulation GUI environment](Module_6/README.md#首次配置环境).

## AI assistance

AI assisted with firmware and GUI development, numerical scripts, plotting, documentation and F1 presentation preparation. The team collected the experimental records and checked the reported values against the analysis outputs. See the [F1 methods and disclosure](docs/assessments/final_thermal_transport_analysis.md#7-reproduction-and-ai-assistance).
