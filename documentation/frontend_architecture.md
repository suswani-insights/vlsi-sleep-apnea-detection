# Frontend Architecture (Streamlit Dashboard)

## 1. Technology Stack
- **Streamlit:** Rapid, open-source Python web framework for data and healthcare dashboards.
- **Plotly:** Interactive, zoomable ECG waveform and RR-interval plots.
- **Matplotlib:** Static high-resolution plots for report export.

## 2. Planned Dashboard Features
1. **Project Title & Overview:** Clear educational disclaimer (not a clinical diagnostic device) and system summary.
2. **ECG Dataset Upload / Record Selection:** Dropdown for PhysioNet Apnea-ECG records or file uploader for custom CSV/WFDB files.
3. **Raw ECG Waveform Visualization:** Interactive plot of the 1-minute raw ECG window.
4. **Filtered ECG Waveform Visualization:** Overlay or side-by-side comparison of raw vs. bandpass-filtered ECG.
5. **R-Peak Detection Visualization:** Markers on detected R-peaks over the filtered ECG waveform.
6. **RR Interval Display:** Tachogram (RR interval vs. beat index) in milliseconds.
7. **Heart Rate Display:** Instantaneous and average BPM (beats per minute).
8. **HRV Feature Display:** Metric cards for **Mean RR**, **SDNN**, and **RMSSD**.
9. **Classification Result:** Clear badge showing **Normal**, **Possible Apnea**, or **Invalid Signal**.
10. **Detection Summary:** Minute-by-minute summary table across the selected recording.
11. **Performance Metrics & Graphs:** Confusion matrix, accuracy, sensitivity, specificity, and Python-vs-Verilog agreement rate.
12. **Downloadable Analysis Results:** Export button for CSV/JSON summary reports.

## 3. Frontend / Backend Communication Diagram

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant ST as Streamlit Frontend (app.py)
    participant PY as Python Backend (python/)
    participant RTL as Verilog Sim (iverilog/vvp)

    U->>ST: Select ECG Record / Upload File
    ST->>PY: Request ECG Window & Reference Analysis
    PY-->>ST: Raw/Filtered ECG, R-Peaks, HRV, Python Prediction
    U->>ST: Click "Run Hardware Verification"
    ST->>PY: Export Fixed-Point Test Vectors
    PY->>RTL: Run Simulation (vvp)
    RTL-->>PY: Hardware Classification & HRV Outputs
    PY-->>ST: Comparison Metrics (Python vs. Verilog)
    ST-->>U: Render Plots, Metrics & Downloadable Report
```
