# Verilog RTL Architecture

## 1. Design Philosophy
The Verilog RTL design implements a **synchronous, pipelined, fixed-point** biomedical signal-processing datapath controlled by a central Finite State Machine (`control_unit.v`). All arithmetic uses integer/fixed-point operations—no floating-point IP is required. The final apnea classification is genuinely computed inside `apnea_classifier.v`.

## 2. Verilog Module Interconnection Diagram

```mermaid
flowchart LR
    CTRL["control_unit.v\n(FSM & Handshaking)"]
    IN["ecg_input.v\n(Sample Interface)"] --> FLT["ecg_filter.v\n(Fixed-Point Bandpass)"]
    FLT --> QRS["qrs_detector.v\n(R-Peak Detection)"]
    QRS --> RR["rr_calculator.v\n(RR Interval Counter)"]
    RR --> HRV["hrv_features.v\n(Mean RR, SDNN, RMSSD)"]
    HRV --> CLF["apnea_classifier.v\n(Hardware Classifier)"]

    CTRL -.->|"enable / reset_window"| IN
    CTRL -.->|"enable"| FLT
    CTRL -.->|"enable"| QRS
    CTRL -.->|"enable"| RR
    CTRL -.->|"calc_hrv"| HRV
    CTRL -.->|"classify_en"| CLF
```

## 3. Top-Level Integration (`top_module.v`)
`top_module.v` instantiates all 7 sub-modules, routes `clk`, `rst_n`, `valid`/`ready` handshakes, and exposes the final classification output (`class_out`: `00` = Normal, `01` = Possible Apnea, `10` = Invalid Signal) along with `done_flag` and optional debug/HRV outputs for testbench verification.
