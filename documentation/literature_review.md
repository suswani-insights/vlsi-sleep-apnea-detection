# Literature Review

## 1. ECG-Based Sleep Apnea Detection
Sleep apnea causes repetitive upper airway obstruction (obstructive sleep apnea) or lack of respiratory drive (central sleep apnea). Penzel et al. (2000) introduced the **Apnea-ECG Database** for the Computers in Cardiology Challenge 2000, demonstrating that single-lead ECG recordings contain sufficient information—primarily through cyclic variations in heart rate (CVHR) and ECG-derived respiration (EDR)—to detect minute-by-minute sleep apnea events.

## 2. PhysioNet Apnea-ECG Database
The **PhysioNet Apnea-ECG Database** (Penzel et al., 2000; Goldberger et al., 2000) is the standard benchmark dataset for ECG-based sleep apnea research. It provides 70 overnight single-lead ECG recordings sampled at `100 Hz` with 16-bit resolution (`200 A/D units per mV`), divided into a learning set (`35` recordings) and a test set (`35` recordings), along with minute-by-minute apnea annotations (`A` for apnea, `N` for normal).

## 3. ECG Preprocessing and QRS / R-Peak Detection
Accurate R-peak detection is critical because RR intervals and HRV features depend directly on it.
- **Pan & Tompkins (1985)** proposed a foundational real-time QRS detection algorithm using a bandpass filter (typically `5–15 Hz` to attenuate baseline wander and high-frequency noise), differentiation, squaring, moving-window integration, and adaptive dual-thresholding. Because it relies on simple arithmetic operations (shifts, additions, and multiplications), it is well suited for fixed-point hardware implementation.
- **Hamilton (2002)** provided open-source refinements to QRS detection rules and refractory-period handling, widely used as a reference in biomedical signal processing.

## 4. RR Interval Calculation and HRV Feature Extraction
The **Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996)** standardized Heart Rate Variability (HRV) measurement. Time-domain metrics—specifically **Mean RR**, **SDNN** (standard deviation of normal-to-normal intervals), and **RMSSD** (root mean square of successive differences)—are computationally lightweight and capture autonomic nervous system modulation during apnea episodes.

## 5. Lightweight Machine Learning Classifiers
For hardware-constrained or wearable systems, lightweight classifiers such as **Logistic Regression**, **Linear Support Vector Machines (SVM)**, and **Decision Trees** are preferred over deep neural networks because they require minimal memory and can be quantized to fixed-point multiply-accumulate (MAC) operations or simple threshold comparisons in Verilog RTL.

## 6. FPGA / Verilog-Based Biomedical Signal Processing
Hardware implementations of ECG filtering and QRS detection in Verilog HDL typically use fixed-point arithmetic (e.g., Q-format), pipelined FIR/IIR filters, and finite state machines (FSMs) to achieve real-time throughput with low power consumption.
