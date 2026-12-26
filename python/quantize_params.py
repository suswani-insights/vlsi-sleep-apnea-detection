"""Phase 7: Fixed-point quantization & bit-accurate float-vs-fixed agreement check."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    proc_dir = root / "dataset" / "processed"

    filt_info = json.loads((proc_dir / "selected_filter_coeffs.json").read_text(encoding="utf-8"))
    clf_info = json.loads((proc_dir / "classifier_reference.json").read_text(encoding="utf-8"))
    df = pd.read_csv(proc_dir / "hrv_features.csv")

    # 1. Quantize 15-tap FIR coefficients to Q1.14 (signed 16-bit, scale = 2^14 = 16384)
    fir_scale = 1 << 14
    b_float = np.array(filt_info["b_coeffs"], dtype=np.float64)
    b_q14 = np.round(b_float * fir_scale).astype(int)

    # 2. Fold StandardScaler + LogReg weights + logit_threshold into raw ms features:
    #    z_i = (x_i - mean_i) / scale_i
    #    score = sum(w_i * z_i) + bias - logit_threshold >= 0
    #    => w_eff_i = w_i / scale_i
    #    => b_eff = bias - logit_threshold - sum(w_i * mean_i / scale_i)
    means = np.array(clf_info["scaler_mean"], dtype=np.float64)
    scales = np.array(clf_info["scaler_scale"], dtype=np.float64)
    w_std = np.array(clf_info["weights_standardized"], dtype=np.float64)
    bias_std = float(clf_info["bias_standardized"])
    logit_th = float(clf_info["logit_threshold"])

    w_eff = w_std / scales
    b_eff = bias_std - logit_th - float(np.sum(w_std * means / scales))

    # Quantize folded weights to Q0.16 (scale = 2^16 = 65536) and bias to Q15.16
    clf_scale = 1 << 16
    w_eff_q16 = np.round(w_eff * clf_scale).astype(int)
    b_eff_q16 = int(round(b_eff * clf_scale))

    # 3. Bit-accurate check on val and test
    p1_bounds = np.array(clf_info["clip_p1_bounds"], dtype=np.float64)
    p99_bounds = np.array(clf_info["clip_p99_bounds"], dtype=np.float64)

    agreement_stats = {}
    for sp in ("val", "test"):
        sub = df[(df["split"] == sp) & (df["valid_hrv_flag"] == 1)]
        X = np.clip(sub[clf_info["features"]].to_numpy(), p1_bounds, p99_bounds)
        # Float prediction
        score_float = X @ w_eff + b_eff
        pred_float = (score_float >= 0.0).astype(int)
        # Fixed-point integer prediction (features rounded to integer ms)
        X_int = np.round(X).astype(np.int64)
        score_fixed = X_int @ w_eff_q16 + b_eff_q16
        pred_fixed = (score_fixed >= 0).astype(int)

        agree = float(np.mean(pred_float == pred_fixed)) * 100.0
        flips = int(np.sum(pred_float != pred_fixed))
        agreement_stats[sp] = {"total": len(sub), "agreement_pct": round(agree, 4), "flips": flips}
        print(f"Split {sp:4s}: float-vs-fixed agreement = {agree:.4f}% ({flips} flips out of {len(sub)})")

    out = {
        "fir_q_format": "Q1.14 (signed 16-bit, scale=16384)",
        "fir_coeffs_q14": b_q14.tolist(),
        "classifier_q_format": "w_eff: Q0.16 (scale=65536), b_eff: Q15.16, features: unsigned 12-bit integer ms",
        "w_eff_float": [round(float(v), 8) for v in w_eff],
        "b_eff_float": round(b_eff, 8),
        "w_eff_q16": w_eff_q16.tolist(),
        "b_eff_q16": b_eff_q16,
        "clip_p1_int_ms": np.round(p1_bounds).astype(int).tolist(),
        "clip_p99_int_ms": np.round(p99_bounds).astype(int).tolist(),
        "float_vs_fixed_agreement": agreement_stats,
    }
    (proc_dir / "fixed_point_params.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Saved dataset/processed/fixed_point_params.json")


if __name__ == "__main__":
    main()
