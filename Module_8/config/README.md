# Module 8 configuration

| Use | Files |
| --- | --- |
| Schedule templates | `single_plan.json`, `comparison_plan.json`, `rehearsal_plan.json` |
| Calibrated or feedback control | `control_open_*`, `control_p_*`, `comparison_p_*`, `pilot_pi_*`, `production_pi_*` |
| Raw PWM and scalar feedforward | `raw_zero_*`, `raw_positive_*`, `feedforward_*` |
| Offline periodic analysis | [Analysis template](analysis_plan.json) and [sensor geometry](sensor_map.json) |
| One-lump simulations | [Six S18.3 setup files](simulation/) |

Load acquisition plans from the GUI's **Load plan** dialog. A plan is an editable starting point. Its recorded duration is a run budget. The sensor map and acquisition plan are copied into the JSON snapshot saved beside each raw CSV. Use the snapshot to reproduce a recorded run's settings and the editable plan to prepare a new run. [Recorded datasets and plan snapshots](../data/DATASET_INDEX.md)
