# Problem Statement

## 1. Background
Sleep apnea affects millions of people worldwide, yet a large percentage of cases remain undiagnosed. Undiagnosed sleep apnea increases the risk of hypertension, cardiovascular disease, stroke, daytime fatigue, and accidents.

## 2. Limitations of Current Clinical Methods
- **Polysomnography (PSG):** Requires overnight hospitalization, 12+ wired sensors, expensive equipment, and manual scoring by sleep technicians. It is unsuitable for large-scale home screening or continuous monitoring.
- **Software-Only Solutions:** Many academic ECG-based apnea detection studies run exclusively in high-level software (Python/MATLAB) using floating-point arithmetic on general-purpose CPUs, which consume significant power and are not directly suitable for ultra-low-power wearable hardware.

## 3. Problem Definition
There is a need for an **educational, end-to-end hardware-software co-design prototype** that:
1. Processes single-lead ECG signals to extract RR intervals and time-domain HRV features (Mean RR, SDNN, RMSSD) for indirect screening of possible sleep apnea events.
2. Translates the validated floating-point Python reference algorithm into a **genuine, synthesizable fixed-point Verilog RTL hardware architecture**—where the final classification is computed in Verilog hardware rather than passed from Python.
3. Provides an accessible, interactive **frontend dashboard** for visualizing raw/filtered ECG waveforms, R-peaks, HRV metrics, and comparing Python reference outputs against Verilog hardware simulation results.
