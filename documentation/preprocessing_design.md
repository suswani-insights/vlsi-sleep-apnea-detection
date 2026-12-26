# ECG Preprocessing & Filter Design (`Phase 3`)

## 1. Noise Sources in PhysioNet Apnea-ECG (`fs = 100 Hz`)
- **Baseline Wander (`< 0.5 Hz`):** Low-frequency drift caused by respiration and body movement.
- **EMG / Muscle & Motion Artifacts (`> 35 Hz`):** High-frequency noise from muscle activity during sleep.
- **Powerline Interference (`50/60 Hz`):** At `100 Hz` sampling, `50 Hz` sits at Nyquist and `60 Hz` aliases to `40 Hz`—both are attenuated by a bandpass filter targeting the QRS band (`5–15 Hz`).

## 2. Candidate Causal, RTL-Friendly Filters
1. **Option A (`Option_A_MA4_HP`):** 4-tap Moving Average (`>> 2` in Verilog) cascaded with a shift-add first-order high-pass filter (`y[n] = x[n] - x[n-1] + 0.96875 * y[n-1]`).
2. **Option B (`Option_B_FIR15_BP`):** 15-tap causal Hamming-windowed FIR bandpass filter (`5–15 Hz` at `100 Hz`). Because the coefficients are symmetric, it requires only **8 unique multipliers** in folded-FIR Verilog hardware.
3. **Option C (`Option_C_PT_INT_BP`):** Causal integer-coefficient Pan-Tompkins-style bandpass (`45` effective taps, `0` multipliers, `21` samples latency).

## 3. Quantitative Comparison (`train` + `val` subset, 150 windows)
From `results/metrics/filter_comparison.csv`:

| Filter | Taps | Multipliers | Latency (samples / ms) | Baseline Red. (dB) | HF Red. (dB) | QRS Crest Ratio | Post-Filter `p1` / `p99` (mV) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Option_A_MA4_HP` | 6 | 1 | 2 / 20 ms | 7.99 | 21.61 | 5.85 | -0.6226 / 1.4298 |
| **`Option_B_FIR15_BP`** | **15** | **8** | **7 / 70 ms** | **5.94** | **43.64** | **6.05** | **-0.7925 / 1.4783** |
| `Option_C_PT_INT_BP` | 45 | 0 | 21 / 210 ms | 29.97 | 40.98 | 4.85 | -0.3653 / 0.7682 |

## 4. Selected Filter & Justification
- **Selected:** `Option_B_FIR15_BP` (15-tap causal Hamming-windowed FIR, `5–15 Hz`).
- **Justification:** It achieves the highest **high-frequency noise reduction (`43.64 dB`)** and the highest **QRS crest ratio (`6.05`)**, while maintaining a short, deterministic group delay of **`7` samples (`70 ms`)** and requiring only `8` unique multipliers in a symmetric FIR structure—ideal for `ecg_filter.v` without IIR stability or limit-cycle concerns.
- **Post-Filter Dynamic Range:** `min = -8.5769 mV`, `max = 7.8046 mV`, `mean = -0.0032 mV`, `std = 0.3011 mV`, `p1 = -0.7925 mV`, `p99 = 1.4783 mV`.
- **Coefficients:** Saved in `dataset/processed/selected_filter_coeffs.json` for Phase 7 quantization.
