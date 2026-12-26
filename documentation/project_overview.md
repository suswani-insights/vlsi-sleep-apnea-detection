# Project Overview: VLSI-Based Sleep Apnea Detection System Using ECG Signal Processing and Verilog HDL

## 1. Introduction
Sleep apnea is a common and potentially serious sleep disorder in which breathing repeatedly stops and starts during sleep. The gold standard for diagnosing sleep apnea is **polysomnography (PSG)**, an overnight sleep study conducted in a clinical laboratory that records multiple physiological signals (EEG, EOG, EMG, airflow, respiratory effort, oxygen saturation, and ECG). However, PSG is expensive, uncomfortable, requires specialized clinical staff, and has limited availability.

Electrocardiogram (ECG) signals offer a promising, low-cost, and minimally invasive alternative for **indirectly** screening or detecting possible sleep apnea events. During apnea episodes, the body experiences intermittent hypoxia (low oxygen) and hypercapnia (high carbon dioxide), which trigger autonomic nervous system responses. These responses cause characteristic cyclic variations in heart rate—specifically, bradycardia (slowing of heart rate) during the apnea event followed by tachycardia (rapid heart rate) upon arousal/resumption of breathing.

> **Important Disclaimer:** This project is an **educational prototype**, not a clinically validated medical diagnostic device. ECG-based detection is indirect and must not be presented as equivalent to clinical PSG diagnosis.

## 2. Why ECG, R-Peaks, RR Intervals, and HRV?
- **R-Peaks:** The R-peak is the most prominent upward deflection in the QRS complex of an ECG waveform, corresponding to ventricular depolarization (each heartbeat). Accurate R-peak detection is the foundation for measuring heart rate and rhythm.
- **RR Intervals:** The RR interval is the time elapsed between two successive R-peaks (measured in milliseconds or samples). Changes in heart rate directly manifest as variations in RR intervals.
- **Heart Rate Variability (HRV):** HRV refers to the physiological variation in the time intervals between consecutive heartbeats. Key time-domain HRV features include:
  - **Mean RR:** Average RR interval over a window (e.g., 1 minute).
  - **SDNN:** Standard deviation of normal-to-normal RR intervals, reflecting overall autonomic variability.
  - **RMSSD:** Root mean square of successive differences between adjacent RR intervals, reflecting short-term (parasympathetic/vagal) variability.
  During sleep apnea, cyclic heart rate oscillations alter these HRV metrics compared to normal sleep.

## 3. Role of Digital Signal Processing (DSP)
Raw ECG signals are contaminated by noise, including baseline wander (low-frequency drift from breathing/movement, < 0.5 Hz), powerline interference (50 Hz or 60 Hz), and muscle/motion artifacts (high-frequency noise). Digital Signal Processing (DSP) filters out these unwanted frequencies, isolates the QRS complex, detects R-peaks reliably, computes RR intervals, and extracts HRV features.

## 4. Why Both Python and Verilog HDL?
- **Python (Reference & Algorithm Development):** Python (with NumPy, SciPy, WFDB, Scikit-learn, and Streamlit) is ideal for rapid prototyping, loading the PhysioNet Apnea-ECG dataset, designing and validating DSP filters, training lightweight machine learning classifiers, evaluating metrics, and building an interactive healthcare dashboard.
- **Verilog HDL (Hardware Implementation):** Verilog is a Hardware Description Language used to design dedicated digital hardware (ASIC or FPGA). Implementing the ECG processing pipeline and classifier in Verilog demonstrates how biomedical algorithms can run in real-time, low-power, dedicated silicon—essential for wearable or portable edge medical devices.
- **Python vs. Verilog:** Python serves as the **floating-point reference model** and **verification harness** (generating test vectors and comparing outputs), whereas Verilog is the **fixed-point, clock-driven, synthesizable RTL hardware implementation** that performs the actual filtering, R-peak detection, RR/HRV computation, and classification in hardware.
