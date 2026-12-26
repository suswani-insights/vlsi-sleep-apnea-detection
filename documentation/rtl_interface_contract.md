# Verilog-2001 RTL Interface Contract (`Phase 7`)

**Coding Standard:** Verilog-2001 (`iverilog -g2001`), synchronous active-low reset (`rst_n`), single clock (`clk`), `valid`/`ready` handshaking.

## 1. Module Port Contracts
- **`ecg_input.v`:** `clk, rst_n, start, sample_in[15:0], sample_valid` -> `ecg_data_out[15:0], data_valid, ready_out, sample_count[12:0], window_done`
- **`ecg_filter.v`:** `clk, rst_n, enable, ecg_data_in[15:0], data_valid` -> `filtered_ecg[15:0], filter_valid`
- **`qrs_detector.v`:** `clk, rst_n, enable, filtered_ecg[15:0], filter_valid` -> `r_peak_pulse, qrs_valid`
- **`rr_calculator.v`:** `clk, rst_n, enable, r_peak_pulse, sample_tick` -> `rr_interval_ms[11:0], rr_valid, invalid_rr_flag`
- **`hrv_features.v`:** `clk, rst_n, calc_en, rr_interval_ms[11:0], rr_valid, window_done` -> `mean_rr[11:0], sdnn_val[11:0], rmssd_val[11:0], hrv_valid, invalid_signal_flag`
- **`apnea_classifier.v`:** `clk, rst_n, classify_en, mean_rr[11:0], sdnn_val[11:0], rmssd_val[11:0], hrv_valid, invalid_signal_flag` -> `class_out[1:0], class_valid` (`00`=Normal, `01`=Possible Apnea, `10`=Invalid Signal)
- **`control_unit.v`:** `clk, rst_n, start, window_done, hrv_valid, class_valid` -> `state[2:0], enable_pipeline, calc_hrv, classify_en, system_done`
- **`top_module.v`:** `clk, rst_n, start, sample_in[15:0], sample_valid` -> `ready_out, class_out[1:0], class_valid, system_done`

## 2. `control_unit.v` FSM States
`IDLE (3'd0)` -> `INPUT_PROCESS (3'd1)` -> `FEATURE_EXTRACTION (3'd2)` -> `CLASSIFICATION (3'd3)` -> `DONE (3'd4)`

## 3. Windows Tooling Readiness (`iverilog` / `gtkwave` / `yosys`)
- **Status:** `iverilog`, `gtkwave`, and `yosys` were not detected in Windows `PATH` during Phase 1.
- **Action Required Before Phase 8:** Install Icarus Verilog + GTKWave (e.g., via `bleyer.org/icarus/` or OSS CAD Suite) and add `bin/` to `PATH`. `yosys` is needed in Phase 11.
