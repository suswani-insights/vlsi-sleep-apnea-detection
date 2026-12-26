# Functional Requirements

## 1. Dataset & Preprocessing Requirements
- **FR-1.1:** The system shall load single-lead ECG recordings (`100 Hz`) and minute-level annotations (`A` / `N`) from the PhysioNet Apnea-ECG database using `wfdb`.
- **FR-1.2:** The dataset shall be split strictly **patient/record-wise** into training and validation sets to prevent data leakage.
- **FR-1.3:** ECG signals shall be segmented into aligned 1-minute (`6000`-sample) windows matching the official minute-level annotations.

## 2. Python Reference & Verification Requirements
- **FR-2.1:** Python shall implement reference digital filtering, R-peak detection, RR interval calculation, and HRV feature extraction (`Mean RR`, `SDNN`, `RMSSD`).
- **FR-2.2:** Python shall train and evaluate a lightweight, hardware-friendly classifier and export quantized fixed-point parameters.
- **FR-2.3:** Python shall generate fixed-point input test vectors for Verilog testbenches and compare Verilog simulation outputs against Python fixed-point reference outputs.

## 3. Verilog RTL Hardware Requirements
- **FR-3.1:** All signal processing stages (filtering, QRS detection, RR calculation, HRV extraction, and classification) shall be implemented in synthesizable Verilog HDL.
- **FR-3.2:** The final classification (`Normal`, `Possible Apnea`, `Invalid Signal`) shall be computed inside `apnea_classifier.v`—never passed from Python.
- **FR-3.3:** The RTL design shall simulate cleanly in **Icarus Verilog** and synthesize cleanly in **Yosys**.

## 4. Frontend Dashboard Requirements
- **FR-4.1:** The Streamlit dashboard shall allow users to select a PhysioNet record or upload an ECG file.
- **FR-4.2:** The dashboard shall display raw ECG, filtered ECG, detected R-peaks, RR intervals, heart rate, HRV features (`Mean RR`, `SDNN`, `RMSSD`), classification result, and downloadable analysis reports.
