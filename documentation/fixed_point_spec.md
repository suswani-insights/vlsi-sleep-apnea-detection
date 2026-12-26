# Fixed-Point Specification (`Phase 7`)

## 1. Bit-Width & Q-Format Summary
| Module | Signal / Parameter | Format | Bit Width | Range / Justification |
| :--- | :--- | :--- | :---: | :--- |
| `ecg_input.v` | `sample_in` / `ecg_data_out` | Signed integer | 16-bit (`[15:0]`) | PhysioNet ADC `[-2048, 2047]` fits 12-bit; 16-bit container |
| `ecg_filter.v` | `b_coeffs` | Signed `Q1.14` | 16-bit (`[15:0]`) | `[-45 .. 4925]` (`scale = 16384`) |
| `ecg_filter.v` | MAC accumulator | Signed integer | 36-bit (`[35:0]`) | `15` taps × `16b × 16b` -> 4 guard bits, shift `>>> 14` |
| `qrs_detector.v` | `diff`, `env`, `thresh` | Signed `16b` / Unsigned `32b` | 16-bit / 32-bit | `diff^2` fits 32-bit unsigned; `25`-sample refractory |
| `rr_calculator.v` | `rr_interval` | Unsigned integer (samples/ms) | 12-bit (`[11:0]`) | `30–200` samples (`300–2000 ms`) fits 12-bit |
| `hrv_features.v` | `mean_rr`, `sdnn`, `rmssd` | Unsigned integer (ms) | 12-bit (`[11:0]`) | `train` max `1425 ms`; `32b`/`40b` accumulators |
| `apnea_classifier.v` | `w_eff`, `b_eff`, `score` | Signed `Q0.16` / `Q15.16` / `32b` | 16-bit / 32-bit | Folded MAC: `w1*x1 + w2*x2 + w3*x3 + b_eff >= 0` |

## 2. Folded Classifier Constants (`fixed_point_params.json`)
- **Folded Equation:** `score = (-112 * mean_rr_ms) + (2267 * sdnn_ms) + (-2090 * rmssd_ms) + 27292 >= 0`
- **Feature Clipping (`p1`–`p99`):** `mean_rr: [665, 1219]`, `sdnn: [14, 234]`, `rmssd: [10, 210]` ms.
- **Float vs. Fixed-Point Agreement:**
  - `val`: **99.5536%** (`13` flips / `2912` windows)
  - `test`: **99.5147%** (`14` flips / `2885` windows)

## 3. Overflow & Saturation Rules
- All signed datapath outputs saturate to `[-32768, 32767]` rather than wrapping.
- `hrv_features.v` checks `valid_rr_count >= 5` and `invalid_signal == 0` before division/sqrt; otherwise outputs `Invalid Signal` (`2'b10`).
