# Python Classification Model & Reference Evaluation (`Phase 6`)

## 1. Feature Scaling & Leakage-Free Pipeline
All preprocessing parameters were fit **strictly on `train`** (`valid_hrv_flag == 1`, `11,169` windows; `39` invalid excluded):
- **Features:** `mean_rr_ms`, `sdnn_ms`, `rmssd_ms`
- **Outlier Clipping (`p1`–`p99`):** `[664.6832, 13.8104, 10.2004]` to `[1218.6086, 234.2356, 209.6480]` ms
- **StandardScaler:** `mean = [920.234737, 69.293939, 49.987634]`, `scale = [121.693299, 46.170608, 40.234736]`
- **Threshold Selection:** Operating probability threshold tuned on `val` to maximize F1 (`0.58`, corresponding to `logit >= 0.322773`).

## 2. Model Comparison (`results/metrics/classifier_comparison.csv`)
| Model | Split | Thresh | Acc | Prec | Sens | Spec | F1 | ROC-AUC |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `LogReg_Unclipped_Balanced` | `train` | 0.61 | 0.7062 | 0.7037 | 0.4557 | 0.8726 | 0.5532 | 0.7641 |
| `LogReg_Unclipped_Balanced` | `val` | 0.61 | 0.8359 | 0.6321 | 0.7399 | 0.8658 | 0.6818 | 0.8757 |
| `LogReg_Unclipped_Balanced` | `test` | 0.61 | 0.7158 | 0.8232 | 0.5062 | 0.9029 | 0.6269 | 0.8399 |
| **`LogReg_Clipped_Balanced`** | `train` | 0.58 | 0.7091 | 0.6843 | 0.5033 | 0.8458 | 0.5800 | 0.7569 |
| **`LogReg_Clipped_Balanced`** | `val` | 0.58 | 0.8252 | 0.6022 | 0.7789 | 0.8396 | 0.6793 | 0.8709 |
| **`LogReg_Clipped_Balanced`** | **`test`** | **0.58** | **0.6527** | **0.6570** | **0.5518** | **0.7428** | **0.5998** | **0.7467** |
| `RandomForest_Ceiling` (non-RTL) | `test` | 0.50 | 0.7539 | 0.7234 | 0.7744 | 0.7356 | 0.7480 | 0.8003 |

## 3. Selected Hardware-Friendly Model (`classifier_reference.json`)
- **Model:** `LogReg_Clipped_Balanced`
- **Standardized Weights:** `w = [-0.208636, 1.596989, -1.283182]`, `bias = -0.035904`
- **Hardware Decision Rule (`apnea_classifier.v`):** In Phase 7, the standardization + linear MAC + logit threshold (`0.322773`) will be folded into a single 3-input fixed-point dot product: `W1*mean_rr + W2*sdnn + W3*rmssd + B_eff >= 0` (no `exp()` or division needed in Verilog!).

## 4. Test Error & Inter-Patient Variability
- **Test Confusion Matrix (`2,885` valid windows; `17` invalid excluded):** `TN = 1132`, `FP = 392`, `FN = 610`, `TP = 751`.
- **Per-Record Test F1:** `a01` (`0.8619`), `a04` (`0.8083`), `a09` (`0.3151`), `b05` (`0.1373`), `c04` (`0.0000`), `c08` (`0.0000`). Records `c04` and `c08` have very few or zero positive apnea windows, illustrating inter-patient variability.
