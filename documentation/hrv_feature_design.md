# RR Interval & HRV Feature Extraction Design (`Phase 5`)

## 1. RR Interval Filtering Rules (`rr_calculator.v` Reference)
- **Sample-to-ms Conversion:** At `fs = 100 Hz`, `RR_ms = dRR_samples * 10`.
- **Physiological Bounds:** Only intervals within `300–2000 ms` (`30–200` samples, corresponding to `30–200 BPM`) are accepted.
- **Measured Counts (all `17,023` windows):**
  - Valid RR intervals: `1,108,063`
  - Rejected out-of-bounds intervals: `13,873` (`1.24%`)

## 2. Time-Domain HRV Equations (`hrv_features.v` Reference)
For a 60-second window with `N >= 5` valid RR intervals:
- **Mean RR:** $\text{MeanRR} = \frac{1}{N} \sum_{i=1}^{N} RR_i$
- **SDNN:** $\text{SDNN} = \sqrt{\frac{1}{N-1} \sum_{i=1}^{N} (RR_i - \text{MeanRR})^2}$ (`ddof = 1`)
- **RMSSD:** $\text{RMSSD} = \sqrt{\frac{1}{N-1} \sum_{i=1}^{N-1} (RR_{i+1} - RR_i)^2}$

## 3. Edge-Case & Invalid Window Policy
- Windows flagged as `flatline_flag` (`17` windows) or `has_nan_or_inf` (`0`), or having `< 5` valid RR intervals, are marked `valid_hrv_flag = 0` (`Invalid Signal`) to prevent division-by-zero or corrupted HRV features.
- **Valid vs. Invalid/Low-Beat Windows:**
  - `train`: `11,169` valid, `39` invalid/low-beat
  - `val`: `2,912` valid, `1` invalid/low-beat
  - `test`: `2,885` valid, `17` invalid/low-beat

## 4. Normal (`N`) vs. Apnea (`A`) Mean HRV
- **Normal (`N`):** `Mean RR = 918.08 ms`, `SDNN = 69.59 ms`, `RMSSD = 66.60 ms`
- **Apnea (`A`):** `Mean RR = 914.93 ms`, `SDNN = 86.14 ms`, `RMSSD = 51.50 ms`

## 5. `train`-Only Feature Dynamic Range (`hrv_feature_stats.json`, for Phase 7)
| Feature | Min (ms) | Max (ms) | Mean (ms) | Std (ms) | `p1` (ms) | `p99` (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `mean_rr_ms` | 437.083 | 1424.524 | 920.231 | 123.482 | 664.683 | 1218.609 |
| `sdnn_ms` | 7.284 | 544.001 | 69.654 | 47.858 | 13.810 | 234.236 |
| `rmssd_ms` | 7.025 | 902.807 | 50.996 | 46.296 | 10.200 | 209.648 |
