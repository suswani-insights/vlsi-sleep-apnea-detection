# Fixed-Point and Hardware Design Plan

## 1. ECG Sample Representation
- PhysioNet Apnea-ECG samples are 16-bit signed integers (`200 A/D units per mV`).
- In Verilog, samples will be represented as **signed 16-bit** (`signed [15:0]`) or scaled Q-format (e.g., `Q1.14` or `Q4.12`—exact fractional bits to be finalized in Phase 7 after observing signal dynamic range in Phase 2–3).

## 2. Arithmetic, Bit Widths, and Accumulators
- **Signed vs. Unsigned:** ECG samples, filter coefficients, and classifier weights are **signed** (two's complement). RR intervals, beat counts, and squared values are **unsigned**.
- **Accumulator Widths:** To prevent intermediate overflow during FIR filtering or HRV summation (`N <= ~200` beats per minute), accumulators will use extended bit widths (e.g., `32-bit` or `40-bit` registers) before scaling/truncation.
- **Overflow Handling & Saturation:** Combinational saturation logic will clamp results to `MAX_VAL` / `MIN_VAL` rather than wrapping around.

## 3. Control, Timing, and Handshaking
- **Clock & Reset:** Single synchronous clock (`clk`) with active-low asynchronous or synchronous reset (`rst_n`).
- **Valid / Ready Handshaking:** `sample_valid` and `ready_out` signals ensure clean data flow without dropping samples.
- **Pipeline Latency:** Each stage (`ecg_filter`, `qrs_detector`, `rr_calculator`) will have deterministic, documented cycle latency.
- **FSM Control:** `control_unit.v` manages the 6000-sample (`60 s * 100 Hz`) window boundary.

## 4. Classifier Coefficient Quantization (Pending)
- **Important:** Classifier weights, bias, and decision thresholds are **NOT** arbitrarily chosen in Phase 1. They will be derived in **Phase 6** from the validated Python ML model trained on the PhysioNet dataset, and quantized to fixed-point in **Phase 7**.
