# Presentation Deck Outline (12 Slides)

1. **Title Slide:** VLSI-Based Sleep Apnea Detection System Using ECG Signal Processing and Verilog HDL (with educational disclaimer).
2. **Problem Statement & Motivation:** Limitations of clinical PSG vs. low-cost single-lead ECG screening.
3. **Biomedical Background:** How apnea affects heart rate, R-peaks, RR intervals, and HRV (`Mean RR`, `SDNN`, `RMSSD`).
4. **System Architecture:** Hardware-software co-design block diagram (Python -> Verilog RTL -> Streamlit).
5. **Dataset & Patient-Wise Split:** PhysioNet Apnea-ECG (`35` records, `17,023` windows @ `100 Hz`, zero-leakage split).
6. **ECG Preprocessing:** 15-tap causal `Q1.14` FIR bandpass (`5–15 Hz`, `43.64 dB` HF reduction, `70 ms` latency).
7. **QRS Detection & HRV Extraction:** `Variant_A_DiffSq` (`250 ms` refractory) + `300–2000 ms` RR bounds.
8. **Python ML & Fixed-Point Quantization:** `LogReg_Clipped_Balanced` (`test F1 = 0.5998`), folded MAC (`99.51%` test agreement).
9. **Verilog-2001 RTL Architecture:** 8-module pipeline & 5-state `control_unit.v` FSM.
10. **Simulation & Verification:** Icarus Verilog `14.0` (`0` mismatches across all 6 unit TBs + `tb_top_e2e.v` + GTKWave).
11. **Yosys Synthesis Results:** `34,937` total cells, `612` flip-flops (`hrv_features` = `24,752` cells).
12. **Streamlit Dashboard, Limitations & Future Scope:** Live demo screenshot + FPGA mapping & EDR future work.
