# R-Peak Detection Algorithm Design (`Phase 4`)

## 1. Annotation Availability Note
The PhysioNet Apnea-ECG Database (`v1.0.0`) provides minute-level `.apn` apnea labels (`A`/`N`) but **does not include beat-by-beat `.qrs` or `.atr` ground-truth annotations**. Therefore, all detector metrics below report:
- **Detector-Agreement** against `scipy.signal.find_peaks` on the Phase 3 filtered ECG (`±5` samples = `±50 ms` tolerance), and
- **Physiological RR Plausibility** (`300–2000 ms` RR interval bounds, corresponding to `30–200 BPM`).

## 2. Candidate Causal, RTL-Friendly Variants (`fs = 100 Hz`)
1. **Variant A (`Variant_A_DiffSq`):** Causal first-difference (`d[n] = x[n] - x[n-1]`), squaring (`e[n] = d[n]^2`), leaky adaptive threshold (`thresh = 0.35 * peak_est`), and `25`-sample (`250 ms`) refractory blanking.
2. **Variant B (`Variant_B_MWI10`):** Adds a `10`-sample (`100 ms`) causal moving-window integrator before thresholding (`thresh = 0.40 * peak_est`, `25`-sample refractory).

## 3. Quantitative Comparison (`results/metrics/qrs_detector_comparison.csv`)
| Split | Variant | Agreement Sens (%) | Agreement PPV (%) | Agreement F1 (%) | RR Plausibility (%) | Mean BPM |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `train` | **`Variant_A_DiffSq`** | **50.76** | **78.51** | **61.66** | **82.44** | **76.15** |
| `train` | `Variant_B_MWI10` | 42.06 | 66.25 | 51.45 | 85.17 | 74.78 |
| `val` | **`Variant_A_DiffSq`** | **54.20** | **93.95** | **68.74** | **98.02** | **76.45** |
| `val` | `Variant_B_MWI10` | 43.99 | 77.25 | 56.05 | 98.75 | 75.46 |
| `test` | **`Variant_A_DiffSq`** | **51.05** | **70.38** | **59.17** | **70.51** | **87.55** |
| `test` | `Variant_B_MWI10` | 44.60 | 62.77 | 52.15 | 74.81 | 85.78 |

## 4. Selected Configuration & RTL Mapping (`qrs_detector.v`)
- **Selected:** `Variant_A_DiffSq` (`refractory_samples = 25` = `250 ms`, `thresh_scale = 0.35`, `filter_delay_compensation = 7` samples).
- **Justification:** Higher detector-agreement F1 (`61.66%` train, `68.74%` val) and simpler hardware—no 10-sample MWI shift-register buffer is required in `qrs_detector.v`.
- **Invalid Signal Handling:** The `17` flagged flatline windows (`std < 1e-4 mV`) are excluded from peak statistics and will trigger `Invalid Signal` in hardware.
