# Dataset Analysis: PhysioNet Apnea-ECG Database (v1.0.0)

## 1. Official Source & Technical Metadata
- **Source:** PhysioNet Apnea-ECG Database v1.0.0 (`https://physionet.org/content/apnea-ecg/1.0.0/`).
- **Citation:** Penzel, T., Moody, G. B., Mark, R. G., Goldberger, A. L., & Peter, J. H. (2000). *The Apnea-ECG Database.* Computers in Cardiology 2000, 27, 255–258.
- **Sampling Rate (`fs`):** `100 Hz`
- **Resolution / Gain:** 16-bit signed (`fmt = 16`), `adc_gain = 200.0` A/D units per mV, `baseline = 0`.
- **Annotation Format:** Minute-level `.apn` files (`A` = Apnea, `N` = Normal).
- **Why `x01`–`x35` are excluded:** The 35 `x` records are unlabeled competition test records without `.apn` ground-truth files, so they cannot be used for supervised training or labeled evaluation.

## 2. Downloaded & Aligned Counts
- **Labeled Records Downloaded:** `35` records (`a01`–`a20`, `b01`–`b05`, `c01`–`c10`), `105` files total (`195.60 MB` in `dataset/raw/`).
- **Aligned 60-Second Windows (`6000` samples each):** `17,023` windows total.
  - **Normal (`N`):** `10,512` windows (`61.75%`)
  - **Apnea (`A`):** `6,511` windows (`38.25%`)
- **Data Quality Checks:**
  - `NaN` / `Inf` windows: `0`
  - Flatline windows (`std < 1e-4 mV`): `17` (flagged in `window_index.csv` for future `Invalid Signal` handling).

## 3. Signal Dynamic Range (Fixed-Point Profiling)
Measured across all 35 records (10x strided sampling):

| Metric | Raw ADC (16-bit signed) | Physical (mV) |
| :--- | :---: | :---: |
| **Min** | `-2048` | `-10.2400` |
| **Max** | `2047` | `10.2350` |
| **Mean** | `-1.48` | `-0.0074` |
| **Std** | `111.80` | `0.5590` |
| **1st Percentile (`p1`)** | `-211.0` | `-1.0550` |
| **99th Percentile (`p99`)** | `343.0` | `1.7150` |

**Implication for Phase 7 Fixed-Point Design:** The raw ADC values span `[-2048, 2047]` (12-bit signed effective range inside 16-bit containers), and 98% of samples (`p1` to `p99`) lie within `[-1.055, 1.715] mV`. This confirms that a 16-bit signed fixed-point datapath with extended 32-bit/40-bit accumulators will comfortably avoid saturation for normal QRS complexes while clipping extreme spikes.

## 4. Patient-Wise Split Summary (`seed = 42`)
Strict record-wise split stratified by group (`a`, `b`, `c`) with **zero record overlap** (`train ∩ val = ∅`, `train ∩ test = ∅`, `val ∩ test = ∅`):

| Split | Records | Total Windows | Normal (`N`) | Apnea (`A`) | Apnea % |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Train** | 23 (`a02, a05-a07, a10-a16, a18-a20, b01, b03-b04, c01-c03, c06, c09-c10`) | 11,208 | 6,751 | 4,457 | 39.77% |
| **Val** | 6 (`a03, a08, a17, b02, c05, c07`) | 2,913 | 2,220 | 693 | 23.79% |
| **Test** | 6 (`a01, a04, a09, b05, c04, c08`) | 2,902 | 1,541 | 1,361 | 46.90% |

## 5. Reproducibility Commands
```powershell
python python/download_dataset.py
python python/load_ecg.py
python python/create_split.py
python python/visualize_ecg.py
```
