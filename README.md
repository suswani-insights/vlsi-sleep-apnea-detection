# VLSI-Based Sleep Apnea Detection System Using ECG Signal Processing and Verilog HDL

An educational final-year ECE project implementing an end-to-end **hardware-software co-design** system for indirect sleep apnea screening from single-lead ECG signals.

> **Disclaimer:** This is an educational prototype, not a clinically validated medical diagnostic device.

## Project Structure
- `dataset/` — PhysioNet Apnea-ECG raw and processed data
- `python/` — Reference DSP, HRV extraction, ML training, and fixed-point verification
- `frontend/` — Streamlit interactive healthcare dashboard
- `rtl/` — Synthesizable Verilog HDL modules (`top_module.v` and submodules)
- `testbench/` — Verilog testbenches for Icarus Verilog
- `simulation/` — Fixed-point test vectors, expected outputs, and `.vcd` waveforms
- `results/` — Signal plots, ML metrics, and Yosys synthesis reports
- `documentation/` — Architecture, specifications, literature review, and 12-phase roadmap

## Current Status
- **Progress:** `12 / 12` Phases Complete
- **All Phases (1–12):** Complete (Dataset, DSP, ML, Fixed-Point, Verilog-2001 RTL, Icarus Verilog Simulation, Streamlit Dashboard, Yosys Synthesis, Final Report & Viva Prep).

## Quick-Start Commands
- **Unit RTL Tests:** `iverilog -g2001 -o simulation/tb_classifier.vvp rtl/apnea_classifier.v testbench/tb_classifier.v; vvp simulation/tb_classifier.vvp`
- **End-to-End RTL Test:** `iverilog -g2001 -o simulation/tb_top_e2e.vvp rtl/*.v testbench/tb_top_e2e.v; vvp simulation/tb_top_e2e.vvp`
- **Yosys Synthesis:** `yosys -p "read_verilog rtl/*.v; synth -top top_module; stat" -l results/synthesis/yosys_synth.log`
- **Streamlit Dashboard:** `streamlit run frontend/app.py`
