# Top-Level RTL Integration & Control Unit (`Phase 9`)

## 1. `control_unit.v` FSM States
- `IDLE (3'd0)`: Waits for `start = 1`.
- `INPUT_PROCESS (3'd1)`: Enables datapath (`ecg_input`, `ecg_filter`, `qrs_detector`, `rr_calculator`) until `window_done` (`6000` samples).
- `FEATURE_EXTRACTION (3'd2)`: Asserts `calc_hrv` until `hrv_features` asserts `hrv_valid`.
- `CLASSIFICATION (3'd3)`: Asserts `classify_en` until `apnea_classifier` asserts `class_valid`.
- `DONE (3'd4)`: Asserts `system_done = 1` until `start` is deasserted.

## 2. `top_module.v` Integration
Instantiates and connects all 7 submodules (`control_unit`, `ecg_input`, `ecg_filter`, `qrs_detector`, `rr_calculator`, `hrv_features`, `apnea_classifier`) using strict Verilog-2001 syntax.

## 3. Smoke Test Verification (`tb_top_smoke.v`)
- **Command:** `iverilog -g2001 -o simulation/tb_top_smoke.vvp rtl/*.v testbench/tb_top_smoke.v; vvp simulation/tb_top_smoke.vvp`
- **Result:** `PASS: tb_top_smoke (6000 samples, system_done=1, class_out=10 Invalid Signal)`
- **Waveform:** `simulation/waveforms/tb_top_smoke.vcd`
