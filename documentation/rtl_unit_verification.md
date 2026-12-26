# RTL Unit Verification Report (`Phase 8`)

## 1. Tooling Verification
- **Simulator:** `Icarus Verilog version 14.0 (devel) (s20260301-1708-geb2f75a2a-dirty)` (from `D:\oss-cad-suite\oss-cad-suite\bin`).
- **Standard:** Verilog-2001 (`iverilog -g2001`).

## 2. Unit Testbench Results
| Module | Testbench | Compile | Mismatches | Status | VCD Waveform |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `rtl/ecg_input.v` | `testbench/tb_ecg_input.v` | OK | `0` (256 samples) | **PASS** | `simulation/waveforms/tb_ecg_input.vcd` |
| `rtl/ecg_filter.v` | `testbench/tb_ecg_filter.v` | OK | `0` (256 samples) | **PASS** | `simulation/waveforms/tb_ecg_filter.vcd` |
| `rtl/qrs_detector.v` | `testbench/tb_qrs_detector.v` | OK | `0` (3 R-peaks in 2.56 s) | **PASS** | `simulation/waveforms/tb_qrs_detector.vcd` |
| `rtl/rr_calculator.v` | `testbench/tb_rr_calculator.v` | OK | `0` (800 ms verified) | **PASS** | `simulation/waveforms/tb_rr_calculator.vcd` |
| `rtl/hrv_features.v` | `testbench/tb_hrv_features.v` | OK | `0` (mean=800, sdnn=0, rmssd=0) | **PASS** | `simulation/waveforms/tb_hrv_features.vcd` |
| `rtl/apnea_classifier.v` | `testbench/tb_classifier.v` | OK | `0` (22/22 vectors) | **PASS** | `simulation/waveforms/tb_classifier.vcd` |

## 3. Reproducibility Commands
From `d:\vlsi project` (with `D:\oss-cad-suite\oss-cad-suite\bin;D:\oss-cad-suite\oss-cad-suite\lib` in `PATH`):
```powershell
iverilog -g2001 -o simulation/tb_ecg_input.vvp rtl/ecg_input.v testbench/tb_ecg_input.v; vvp simulation/tb_ecg_input.vvp
iverilog -g2001 -o simulation/tb_ecg_filter.vvp rtl/ecg_filter.v testbench/tb_ecg_filter.v; vvp simulation/tb_ecg_filter.vvp
iverilog -g2001 -o simulation/tb_qrs_detector.vvp rtl/qrs_detector.v testbench/tb_qrs_detector.v; vvp simulation/tb_qrs_detector.vvp
iverilog -g2001 -o simulation/tb_rr_calculator.vvp rtl/rr_calculator.v testbench/tb_rr_calculator.v; vvp simulation/tb_rr_calculator.vvp
iverilog -g2001 -o simulation/tb_hrv_features.vvp rtl/hrv_features.v testbench/tb_hrv_features.v; vvp simulation/tb_hrv_features.vvp
iverilog -g2001 -o simulation/tb_classifier.vvp rtl/apnea_classifier.v testbench/tb_classifier.v; vvp simulation/tb_classifier.vvp
```
