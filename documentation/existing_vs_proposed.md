# Existing Systems vs. Proposed System

| Aspect | Existing Clinical Method (PSG) | Existing Software-Only ECG Studies | Proposed VLSI-Based System (This Project) |
| :--- | :--- | :--- | :--- |
| **Sensors Required** | 12+ channels (EEG, EOG, EMG, airflow, SpO2, ECG) | Single-lead ECG | Single-lead ECG |
| **Cost & Accessibility** | High cost; requires sleep clinic | Low cost; runs on PC/cloud | Low cost; designed for edge/wearable hardware |
| **Processing Platform** | Clinical workstations | General-purpose CPU (Python/MATLAB) | Dedicated Verilog RTL hardware (synthesizable) + Python verification |
| **Arithmetic** | Floating-point | Floating-point | Fixed-point (hardware-friendly, quantized) |
| **Classification Location** | Manual technician / clinical software | Software | **Genuine Verilog RTL hardware (`apnea_classifier.v`)** |
| **Visualization** | Proprietary clinical software | Static plots in papers | Interactive Streamlit dashboard + GTKWave waveforms |
| **Intended Use** | Clinical diagnosis | Academic research | **Educational prototype** for indirect screening & VLSI learning |
