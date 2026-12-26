# Project Objectives

## Primary Objective
To design, verify, synthesize, and document an end-to-end **VLSI-Based Sleep Apnea Detection System** using single-lead ECG signal processing in both a Python reference environment and a synthesizable Verilog HDL hardware implementation, supported by an interactive visualization dashboard.

## Specific Objectives
1. **Dataset Acquisition & Understanding:**
   - Load and inspect the official PhysioNet Apnea-ECG Database (`100 Hz` sampling rate, minute-by-minute annotations) using a strict **patient/record-wise split** to prevent data leakage.
2. **Python Reference Pipeline:**
   - Implement ECG preprocessing (baseline wander removal, bandpass filtering), QRS/R-peak detection, RR interval calculation, and HRV feature extraction (`Mean RR`, `SDNN`, `RMSSD`).
   - Train and evaluate a lightweight, hardware-friendly classifier (e.g., Logistic Regression / Linear SVM / Decision Tree) in Python.
3. **Fixed-Point Hardware Planning:**
   - Convert floating-point filter coefficients, thresholds, and classifier weights into fixed-point representations with defined bit widths, overflow handling, and saturation.
4. **Verilog RTL Design:**
   - Implement modular, synthesizable Verilog RTL modules (`ecg_input.v`, `ecg_filter.v`, `qrs_detector.v`, `rr_calculator.v`, `hrv_features.v`, `apnea_classifier.v`, `control_unit.v`, `top_module.v`) where classification is genuinely performed in hardware.
5. **Simulation & Verification:**
   - Simulate the RTL design using **Icarus Verilog (`iverilog`/`vvp`)** and inspect waveforms in **GTKWave**, comparing hardware outputs against Python fixed-point reference outputs.
6. **Hardware Synthesis:**
   - Synthesize the Verilog design using **Yosys** to analyze gate count, cell usage, and hardware resource utilization.
7. **Frontend Dashboard:**
   - Build a clean, beginner-friendly **Streamlit** dashboard (with Plotly/Matplotlib) to visualize ECG signals, R-peaks, HRV metrics, classification results (`Normal`, `Possible Apnea`, `Invalid Signal`), and downloadable reports.
8. **Documentation & Presentation:**
   - Produce complete technical documentation, architecture diagrams, and final project presentation/viva materials.
