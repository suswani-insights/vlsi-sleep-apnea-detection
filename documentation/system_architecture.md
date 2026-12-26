# System Architecture

## 1. High-Level Overview
The system follows a **hardware-software co-design** architecture with three major layers:
1. **Python Backend:** Loads the PhysioNet Apnea-ECG dataset, performs floating-point reference DSP & ML training, quantizes parameters to fixed-point, generates hardware test vectors, and verifies Verilog outputs.
2. **Verilog RTL Hardware:** Implements the genuine fixed-point ECG processing pipeline (`ecg_input` -> `ecg_filter` -> `qrs_detector` -> `rr_calculator` -> `hrv_features` -> `apnea_classifier`) under `control_unit` FSM supervision.
3. **Streamlit Frontend Dashboard:** Provides an interactive UI for selecting/uploading ECG records, visualizing waveforms, R-peaks, HRV metrics, classification results (`Normal`, `Possible Apnea`, `Invalid Signal`), and comparing Python vs. Verilog outputs.

## 2. Overall System Block Diagram

```mermaid
flowchart LR
    DB["PhysioNet Apnea-ECG\nDataset (100 Hz)"] --> PY["Python Backend\n(DSP, ML, Quantization)"]
    PY -->|"Test Vectors (.hex/.txt)"| RTL["Verilog RTL Hardware\n(top_module.v)"]
    RTL -->|"Simulation Outputs\n(iverilog / vvp)"| VCD["GTKWave Waveforms\n& Output Logs"]
    RTL -->|"Synthesis"| YOSYS["Yosys\n(Gate-Level Netlist)"]
    VCD -->|"Compare Outputs"| PY
    PY <-->|"Data & Metrics"| UI["Streamlit Frontend\nDashboard"]
```

## 3. Complete Data-Flow Diagram

```mermaid
flowchart TD
    A["PhysioNet ECG Dataset\n(.dat, .hea, .apn)"] --> B["Python Dataset Loader\n(wfdb)"]
    B --> C["ECG Preprocessing\n(Windowing, Normalization)"]
    C --> D["ECG Sample Export\n(Fixed-Point Test Vectors)"]
    D --> E["Verilog RTL Processing\n(ecg_input.v -> ecg_filter.v)"]
    E --> F["R-Peak Detection\n(qrs_detector.v)"]
    F --> G["RR Interval Calculation\n(rr_calculator.v)"]
    G --> H["HRV Feature Extraction\n(hrv_features.v: Mean RR, SDNN, RMSSD)"]
    H --> I["Verilog Apnea Classifier\n(apnea_classifier.v)"]
    I --> J["Classification Output\n(Normal / Possible Apnea / Invalid)"]
    J --> K["Python Verification\n(Compare Python Ref vs. Verilog)"]
    K --> L["Frontend Dashboard\n(Streamlit + Plotly/Matplotlib)"]
```

## 4. Distinction Between Outputs
- **Python Reference Outputs:** Floating-point and fixed-point reference results computed in Python for algorithm validation and testbench generation.
- **Verilog Hardware Outputs:** Actual cycle-accurate outputs produced by the Verilog RTL simulation (`vvp`) and captured in output files/waveforms.
- **Actual Dashboard Results:** Interactive visualization of ECG waveforms, HRV metrics, and side-by-side comparison of Python reference vs. Verilog hardware classification results.
