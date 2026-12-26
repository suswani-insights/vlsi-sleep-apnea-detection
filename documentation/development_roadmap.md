# Twelve-Phase Development Roadmap

## Roadmap Overview Diagram

```mermaid
flowchart LR
    P1["Phase 1:\nFoundation & Plan"] --> P2["Phase 2:\nDataset & Analysis"]
    P2 --> P3["Phase 3:\nECG Filtering"]
    P3 --> P4["Phase 4:\nR-Peak Detection"]
    P4 --> P5["Phase 5:\nRR & HRV Features"]
    P5 --> P6["Phase 6:\nPython ML Model"]
    P6 --> P7["Phase 7:\nFixed-Point Plan"]
    P7 --> P8["Phase 8:\nRTL Modules"]
    P8 --> P9["Phase 9:\nClassifier & FSM"]
    P9 --> P10["Phase 10:\nIntegration & UI"]
    P10 --> P11["Phase 11:\nYosys Synthesis"]
    P11 --> P12["Phase 12:\nDocs & Viva"]
```

---

## Phase 1: Project Foundation and Technical Planning
- **Objectives:** Establish architecture, literature review, dataset plan, folder structure, and documentation.
- **Detailed Tasks:** Inspect tools; write 15 planning documents and Mermaid diagrams; create folder structure.
- **Files to Create:** `README.md`, `documentation/*.md`.
- **Expected Outputs:** Complete Phase 1 documentation & diagrams.
- **Tools Required:** VS Code.
- **Completion Checklist:** All 15 docs + `README.md` created and verified.
- **Estimated Duration:** 1 week.
- **Dependencies:** None.

## Phase 2: Dataset Acquisition and Analysis
- **Objectives:** Download PhysioNet Apnea-ECG dataset and verify patient-wise split.
- **Detailed Tasks:** Install `wfdb`; load sample records; inspect `100 Hz` signals and minute-level `.apn` annotations; define patient/record-wise train/val split.
- **Files to Create:** `python/load_ecg.py`, `python/visualize_ecg.py`.
- **Expected Outputs:** Verified dataset loader and raw ECG plots.
- **Tools Required:** Python, `wfdb`, `matplotlib`.
- **Completion Checklist:** Records load cleanly; zero subject overlap between train/val.
- **Estimated Duration:** 1 week.
- **Dependencies:** Phase 1.

## Phase 3: ECG Preprocessing and Filter Design
- **Objectives:** Remove baseline wander and high-frequency noise.
- **Detailed Tasks:** Design bandpass filter (`5–15 Hz`); test on noisy windows; compare raw vs. filtered waveforms.
- **Files to Create:** `python/preprocessing.py`.
- **Expected Outputs:** Filtered ECG signals and frequency-response plots.
- **Tools Required:** Python, `scipy`, `numpy`, `matplotlib`.
- **Completion Checklist:** Clean QRS complexes with attenuated baseline drift.
- **Estimated Duration:** 1 week.
- **Dependencies:** Phase 2.

## Phase 4: R-Peak Detection Algorithm
- **Objectives:** Implement Pan-Tompkins-inspired R-peak detector in Python.
- **Detailed Tasks:** Implement derivative, squaring, moving-window integration, and adaptive thresholding; validate R-peak locations visually.
- **Files to Create:** `python/qrs_reference.py`.
- **Expected Outputs:** R-peak sample indices and annotated ECG plots.
- **Tools Required:** Python, `numpy`, `scipy`.
- **Completion Checklist:** Accurate R-peak detection across normal and apnea windows.
- **Estimated Duration:** 1–2 weeks.
- **Dependencies:** Phase 3.

## Phase 5: RR Interval and HRV Feature Extraction
- **Objectives:** Compute RR intervals and time-domain HRV features.
- **Detailed Tasks:** Calculate RR intervals; filter invalid beats; compute `Mean RR`, `SDNN`, and `RMSSD` per 1-minute window.
- **Files to Create:** `python/rr_calculation.py`, `python/feature_extraction.py`.
- **Expected Outputs:** Feature CSV/DataFrame aligned with minute labels.
- **Tools Required:** Python, `numpy`, `pandas`.
- **Completion Checklist:** Validated HRV features for all selected records.
- **Estimated Duration:** 1 week.
- **Dependencies:** Phase 4.

## Phase 6: Python Classification Model and Evaluation
- **Objectives:** Train and evaluate a lightweight, hardware-friendly classifier.
- **Detailed Tasks:** Train Logistic Regression / Linear SVM / Decision Tree using patient-wise split; evaluate accuracy, sensitivity, specificity, F1.
- **Files to Create:** `python/train_classifier.py`, `python/evaluation.py`.
- **Expected Outputs:** Trained model parameters and evaluation metrics/plots.
- **Tools Required:** Python, `scikit-learn`, `matplotlib`.
- **Completion Checklist:** Model evaluated without data leakage; weights/thresholds saved.
- **Estimated Duration:** 1–2 weeks.
- **Dependencies:** Phase 5.

## Phase 7: Verilog Architecture and Fixed-Point Design
- **Objectives:** Quantize Python parameters and generate RTL test vectors.
- **Detailed Tasks:** Select Q-format bit widths; quantize filter coefficients and classifier weights; export `.hex` input vectors and expected outputs.
- **Files to Create:** `python/fixed_point_reference.py`, `simulation/input_vectors/*`, `simulation/expected_outputs/*`.
- **Expected Outputs:** Bit-accurate Python fixed-point reference and test vectors.
- **Tools Required:** Python, `numpy`.
- **Completion Checklist:** Quantization error < acceptable threshold; test vectors ready.
- **Estimated Duration:** 1 week.
- **Dependencies:** Phase 6.

## Phase 8: Individual Verilog Module Development and Verification
- **Objectives:** Implement and unit-test datapath RTL modules.
- **Detailed Tasks:** Write `ecg_input.v`, `ecg_filter.v`, `qrs_detector.v`, `rr_calculator.v`, `hrv_features.v` and their testbenches.
- **Files to Create:** `rtl/*.v` (datapath), `testbench/tb_*.v`.
- **Expected Outputs:** Passing unit simulations and `.vcd` waveforms.
- **Tools Required:** Icarus Verilog (`iverilog`/`vvp`), GTKWave.
- **Completion Checklist:** All 5 datapath modules match Python fixed-point reference.
- **Estimated Duration:** 2–3 weeks.
- **Dependencies:** Phase 7.

## Phase 9: Verilog Classifier and Control Unit
- **Objectives:** Implement hardware classifier and central FSM.
- **Detailed Tasks:** Write `apnea_classifier.v` and `control_unit.v`; verify state transitions and classification logic.
- **Files to Create:** `rtl/apnea_classifier.v`, `rtl/control_unit.v`, `testbench/tb_classifier.v`, `testbench/tb_control.v`.
- **Expected Outputs:** Verified hardware classification and FSM waveforms.
- **Tools Required:** Icarus Verilog, GTKWave.
- **Completion Checklist:** Hardware classifier matches Python quantized predictions.
- **Estimated Duration:** 1–2 weeks.
- **Dependencies:** Phase 8.

## Phase 10: Complete RTL Integration, Verification and Frontend Dashboard
- **Objectives:** Integrate `top_module.v`, run end-to-end verification, and build Streamlit UI.
- **Detailed Tasks:** Connect all modules in `top_module.v`; run full-window simulations; build `frontend/app.py` with Plotly/Matplotlib.
- **Files to Create:** `rtl/top_module.v`, `testbench/tb_top.v`, `frontend/app.py`, `frontend/pages/*`, `frontend/components/*`.
- **Expected Outputs:** End-to-end verified RTL + interactive healthcare dashboard.
- **Tools Required:** Icarus Verilog, GTKWave, Python, Streamlit, Plotly.
- **Completion Checklist:** Dashboard displays waveforms, HRV, and Python-vs-Verilog comparison.
- **Estimated Duration:** 2 weeks.
- **Dependencies:** Phase 9.

## Phase 11: Synthesis and Hardware Analysis
- **Objectives:** Synthesize Verilog RTL using Yosys.
- **Detailed Tasks:** Run Yosys synthesis scripts; extract gate/cell counts and area/resource estimates.
- **Files to Create:** `results/synthesis/*`.
- **Expected Outputs:** Synthesis reports and netlist statistics.
- **Tools Required:** Yosys.
- **Completion Checklist:** Clean synthesis with zero latches/errors.
- **Estimated Duration:** 1 week.
- **Dependencies:** Phase 10.

## Phase 12: Final Documentation, Presentation and Viva Preparation
- **Objectives:** Finalize project report, slides, and viva Q&A.
- **Detailed Tasks:** Compile results, waveforms, synthesis tables, and architecture diagrams into final report and presentation.
- **Files to Create:** `documentation/project_report/*`, `documentation/presentation/*`.
- **Expected Outputs:** Complete final-year project report and slide deck.
- **Tools Required:** VS Code, Markdown/LaTeX/PowerPoint.
- **Completion Checklist:** Ready for final submission and viva defense.
- **Estimated Duration:** 1 week.
- **Dependencies:** Phase 11.
