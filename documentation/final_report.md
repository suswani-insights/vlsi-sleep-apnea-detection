# Final Project Report: VLSI-Based Sleep Apnea Detection System Using ECG Signal Processing and Verilog HDL

## 1. Abstract & Problem Statement
Sleep apnea is a widespread sleep disorder traditionally diagnosed via overnight Polysomnography (PSG), which is expensive, uncomfortable, and limited to clinical sleep labs. Single-lead Electrocardiogram (ECG) signals provide an indirect, low-cost screening alternative because apnea episodes trigger autonomic heart-rate oscillations (bradycardia followed by tachycardia). This project presents an **educational, end-to-end hardware-software co-design prototype** that processes single-lead ECG (`100 Hz`), extracts time-domain Heart Rate Variability (HRV) features (`Mean RR`, `SDNN`, `RMSSD`), and performs genuine apnea classification in synthesizable **Verilog-2001 RTL hardware**, paired with a **Python/Streamlit** verification dashboard.

> **Disclaimer:** This is an educational prototype, not a clinically validated medical diagnostic device.

## 2. System Architecture & 8-Module RTL Pipeline
The system comprises:
1. **Python Backend (`python/`):** Dataset loading (`wfdb`), DSP reference, ML training (`scikit-learn`), fixed-point quantization, and test-vector export.
2. **Verilog-2001 RTL (`rtl/`):**
   - `ecg_input.v`: 16-bit signed sample ingestion & `6000`-sample window counter.
   - `ecg_filter.v`: 15-tap symmetric causal FIR bandpass (`5–15 Hz`, `Q1.14` coefficients, `36`-bit accumulator).
   - `qrs_detector.v`: Causal first-difference + squaring + leaky adaptive threshold + `25`-sample (`250 ms`) refractory period.
   - `rr_calculator.v`: Inter-beat sample counter with `300–2000 ms` (`30–200` samples) physiological bounds check.
   - `hrv_features.v`: Computes `Mean RR`, `SDNN`, `RMSSD` with `< 5`-beat `Invalid Signal` guard.
   - `apnea_classifier.v`: Folded linear MAC (`-112*MeanRR + 2267*SDNN - 2090*RMSSD + 27292 >= 0`).
   - `control_unit.v`: 5-state FSM (`IDLE`, `INPUT_PROCESS`, `FEATURE_EXTRACTION`, `CLASSIFICATION`, `DONE`).
   - `top_module.v`: Top-level integration of all 7 submodules.
3. **Frontend Dashboard (`frontend/app.py`):** Interactive Streamlit + Plotly UI.

## 3. Dataset, Preprocessing, QRS, HRV & Fixed-Point Design
- **Dataset:** PhysioNet Apnea-ECG (`35` labeled records, `17,023` aligned 60 s windows @ `100 Hz`), split strictly **patient-wise** (`23` train / `6` val / `6` test; zero record overlap).
- **Filtering:** `Option_B_FIR15_BP` (`5–15 Hz`, `43.64 dB` HF reduction, `7`-sample latency).
- **HRV & Classifier:** `LogReg_Clipped_Balanced` trained on `train` (`11,169` valid windows), threshold `0.58` tuned on `val` (`F1 = 0.6793`, `ROC-AUC = 0.8709`), locked `test` (`F1 = 0.5998`, `ROC-AUC = 0.7467`).
- **Quantization:** Float-vs-fixed agreement is **99.5536%** (`val`) and **99.5147%** (`test`).

## 4. Simulation & End-to-End Verification Results
All 6 unit testbenches (`tb_ecg_input`, `tb_ecg_filter`, `tb_qrs_detector`, `tb_rr_calculator`, `tb_hrv_features`, `tb_classifier`) compiled under `iverilog -g2001` (`14.0 devel`) and passed with **0 mismatches**.
- **Top-Level Smoke (`tb_top_smoke.v`):** Passed (`6000` flatline samples -> `class_out = 2'b10` Invalid Signal).
- **End-to-End (`tb_top_e2e.v`):** Ran 3 full `6000`-sample windows (`Normal`, `Apnea`, `Invalid`). Both Python (`score = -38795`) and Verilog (`class_out = 00`) matched on `a01` min 13 (a linear-model false negative, not a hardware mismatch).

## 5. Yosys Synthesis & Hardware Resource Breakdown
Synthesized with `Yosys 0.72+113` (`synth -top top_module; stat`):
- **Total:** `34,937` cells, `612` flip-flops, `33,401` wires (`0` errors, `0` latches).
- **Per-Module Cells:** `hrv_features` (`24,752`), `ecg_filter` (`5,823`), `qrs_detector` (`3,095`), `apnea_classifier` (`959`), `rr_calculator` (`186`), `ecg_input` (`71`), `control_unit` (`51`).

## 6. Limitations & Future Scope
- Single-lead HRV linear classification has moderate accuracy (`test F1 = 0.5998`); future work can add ECG-Derived Respiration (EDR) or quantized tree/MLP models.
- Target specific FPGA/ASIC technology libraries for timing/power closure.

## 7. Conclusion
The project successfully demonstrates a complete, verified, and synthesizable VLSI hardware-software co-design pipeline for ECG-based sleep apnea screening.
