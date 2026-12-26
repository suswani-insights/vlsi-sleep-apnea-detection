# Yosys Synthesis & Hardware Analysis Report (`Phase 11`)

## 1. Synthesis Environment
- **Tool:** `Yosys 0.72+113` (OSS CAD Suite, `D:\oss-cad-suite\oss-cad-suite\bin\yosys.exe`)
- **Command:** `yosys -p "read_verilog rtl/*.v; synth -top top_module; stat" -l results/synthesis/yosys_synth.log`
- **Status:** Clean synthesis (`0` errors, `0` latches, `7` submodules instantiated).

## 2. Module-by-Module Cell Count (`top_module` Hierarchy)
| Module | Total Cells | Role / Area Driver |
| :--- | :---: | :--- |
| `hrv_features` | `24,752` | 32-bit/40-bit dividers, multipliers, and 16-iteration `isqrt32` |
| `ecg_filter` | `5,823` | 15-tap symmetric `Q1.14` FIR MAC |
| `qrs_detector` | `3,095` | 16-bit squarer + leaky peak estimator |
| `apnea_classifier` | `959` | 3-input folded linear MAC + clipping |
| `rr_calculator` | `186` | 12-bit RR counter & bounds check |
| `ecg_input` | `71` | 13-bit sample counter & handshake |
| `control_unit` | `51` | 5-state FSM |
| **`top_module` (Total)** | **`34,937`** | **Full 8-module system** |

## 3. Flip-Flop & Logic Gate Breakdown (`top_module`)
- **Total Wires:** `33,401` (`42,157` wire bits)
- **Total Flip-Flops:** `612` (`598` `$_SDFFE_PN0P_`, `6` `$_SDFFE_PN1P_`, `6` `$_SDFF_PN0_`, `2` `$_SDFF_PP0_`)
- **Combinational Gates:** `10,959` `$_NAND_`, `7,436` `$_AND_`, `4,530` `$_XOR_`, `3,567` `$_XNOR_`, `2,223` `$_OR_`, `1,623` `$_MUX_`, `1,223` `$_ANDNOT_`, `1,216` `$_ORNOT_`, `816` `$_NOR_`, `732` `$_NOT_`

## 4. Note on `a01` Minute 13 (`tb_top_e2e.v`)
In Phase 10, `tb_top_e2e.v` returned `class_out=00` for `a01` min 13 (`label_int=1`). Verification against Python's fixed-point model (`mean_rr=910.6 ms`, `sdnn=85.4 ms`, `rmssd=74.9 ms`) confirmed Python also outputs `score = -38795` (`pred = 0`). Thus, RTL and Python match; it is a linear-model false negative rather than a hardware mismatch.
