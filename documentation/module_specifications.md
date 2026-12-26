# Verilog Module Specifications

## 1. `ecg_input.v`
- **Purpose:** Receives serialized/streamed fixed-point ECG samples and buffers/synchronizes them for the pipeline.
- **Inputs:** `clk`, `rst_n`, `sample_in` (signed fixed-point), `sample_valid`.
- **Outputs:** `ecg_data_out`, `data_valid`, `ready_out`.
- **Processing:** Input handshaking, optional sign-extension, and sample counting (`0` to `5999` per 1-minute window at `100 Hz`).
- **Connections:** Feeds `ecg_filter.v`; monitored by `control_unit.v`.
- **Verification:** Unit testbench feeding known `.hex` ECG samples and checking sample count & `data_valid` timing.

## 2. `ecg_filter.v`
- **Purpose:** Attenuates baseline wander and high-frequency noise using a fixed-point FIR/IIR bandpass filter.
- **Inputs:** `clk`, `rst_n`, `enable`, `ecg_data_in`, `data_valid`.
- **Outputs:** `filtered_ecg`, `filter_valid`.
- **Processing:** Multiply-accumulate (MAC) with quantized filter coefficients, bit-shift scaling, and saturation.
- **Connections:** Receives from `ecg_input.v`; feeds `qrs_detector.v`.
- **Verification:** Compare filtered output against Python fixed-point reference (`fixed_point_reference.py`) using impulse and real ECG test vectors.

## 3. `qrs_detector.v`
- **Purpose:** Detects R-peaks in the filtered ECG signal using derivative, squaring, moving-window integration, and adaptive thresholding.
- **Inputs:** `clk`, `rst_n`, `enable`, `filtered_ecg`, `filter_valid`.
- **Outputs:** `r_peak_pulse` (1-cycle pulse on R-peak), `qrs_valid`.
- **Processing:** Slope calculation, squaring, window accumulation, peak-detection state logic, and refractory period counter.
- **Connections:** Receives from `ecg_filter.v`; feeds `rr_calculator.v`.
- **Verification:** Verify `r_peak_pulse` sample indices against Python `qrs_reference.py` R-peak locations.

## 4. `rr_calculator.v`
- **Purpose:** Measures the number of samples (time) between consecutive `r_peak_pulse` events.
- **Inputs:** `clk`, `rst_n`, `enable`, `r_peak_pulse`, `sample_tick`.
- **Outputs:** `rr_interval` (in samples or ms), `rr_valid`, `invalid_rr_flag`.
- **Processing:** Counter increments on each valid sample; on `r_peak_pulse`, latches count as `rr_interval`, checks physiological bounds (e.g., `300 ms` to `2000 ms`), and resets counter.
- **Connections:** Receives from `qrs_detector.v`; feeds `hrv_features.v`.
- **Verification:** Feed synthetic `r_peak_pulse` trains with known spacing and verify exact `rr_interval` and `invalid_rr_flag`.

## 5. `hrv_features.v`
- **Purpose:** Computes time-domain HRV features over a 1-minute window: `Mean RR`, `SDNN` (or variance proxy), and `RMSSD` (or mean-square successive difference proxy).
- **Inputs:** `clk`, `rst_n`, `calc_en`, `rr_interval`, `rr_valid`, `window_done`.
- **Outputs:** `mean_rr`, `sdnn_val`, `rmssd_val`, `hrv_valid`.
- **Processing:** Accumulates `sum(RR)`, `sum(RR^2)`, `sum((RR[i] - RR[i-1])^2)`, and beat count `N`. At `window_done`, computes averages and integer square roots (or passes variance/mean-square directly if classifier is trained on them).
- **Connections:** Receives from `rr_calculator.v`; feeds `apnea_classifier.v`.
- **Verification:** Compare hardware `mean_rr`, `sdnn_val`, `rmssd_val` against Python fixed-point reference.

## 6. `apnea_classifier.v`
- **Purpose:** Performs genuine hardware classification of the 1-minute window.
- **Inputs:** `clk`, `rst_n`, `classify_en`, `mean_rr`, `sdnn_val`, `rmssd_val`, `hrv_valid`, `invalid_signal`.
- **Outputs:** `class_out` (`2'b00`: Normal, `2'b01`: Possible Apnea, `2'b10`: Invalid Signal), `class_valid`.
- **Processing:** Quantized linear MAC (`w1*MeanRR + w2*SDNN + w3*RMSSD + bias >= 0`) or quantized Decision Tree comparators.
- **Connections:** Receives from `hrv_features.v` and `control_unit.v`.
- **Verification:** Exhaustive feature-vector testbench comparing Verilog `class_out` against Python quantized classifier predictions.

## 7. `control_unit.v`
- **Purpose:** Central FSM coordinating windowing (`6000` samples = 1 minute at `100 Hz`), module enables, and end-of-window feature/classification triggers.
- **Inputs:** `clk`, `rst_n`, `start`, `sample_valid`, `hrv_valid`, `class_valid`.
- **Outputs:** `state`, `enable_pipeline`, `window_done`, `calc_hrv`, `classify_en`, `system_done`.
- **Processing:** States: `IDLE` -> `ACQUIRE_PROCESS` -> `COMPUTE_HRV` -> `CLASSIFY` -> `DONE`.
- **Verification:** FSM state-transition testbench and GTKWave inspection.

## 8. `top_module.v`
- **Purpose:** Top-level wrapper connecting all 7 modules.
- **Verification:** End-to-end simulation with real PhysioNet 1-minute ECG test vectors.
