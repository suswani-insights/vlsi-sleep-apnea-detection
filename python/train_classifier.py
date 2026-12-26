"""Phase 6 (Part 1): Train & compare hardware-friendly classifiers (strictly train-fitted)."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.preprocessing import StandardScaler

FEATURES = ["mean_rr_ms", "sdnn_ms", "rmssd_ms"]


def compute_metrics(y_true: np.ndarray, y_prob: np.ndarray, thresh: float) -> dict:
    y_pred = (y_prob >= thresh).astype(int)
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    spec = tn / max(tn + fp, 1)
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "sensitivity": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "specificity": round(float(spec), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    proc_dir = root / "dataset" / "processed"
    metrics_dir = root / "results" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(proc_dir / "hrv_features.csv")
    for sp in ("train", "val", "test"):
        tot = int((df["split"] == sp).sum())
        inv = int(((df["split"] == sp) & (df["valid_hrv_flag"] == 0)).sum())
        print(f"Split {sp:5s}: total={tot}, valid={tot - inv}, excluded_invalid={inv}")

    tr = df[(df["split"] == "train") & (df["valid_hrv_flag"] == 1)]
    va = df[(df["split"] == "val") & (df["valid_hrv_flag"] == 1)]
    te = df[(df["split"] == "test") & (df["valid_hrv_flag"] == 1)]

    X_tr, y_tr = tr[FEATURES].to_numpy(), tr["label_int"].to_numpy()
    X_va, y_va = va[FEATURES].to_numpy(), va["label_int"].to_numpy()
    X_te, y_te = te[FEATURES].to_numpy(), te["label_int"].to_numpy()

    # Train-fitted p99 clipping bounds
    p1_bounds = np.percentile(X_tr, 1, axis=0)
    p99_bounds = np.percentile(X_tr, 99, axis=0)
    X_tr_clip = np.clip(X_tr, p1_bounds, p99_bounds)
    X_va_clip = np.clip(X_va, p1_bounds, p99_bounds)
    X_te_clip = np.clip(X_te, p1_bounds, p99_bounds)

    scaler_raw = StandardScaler().fit(X_tr)
    scaler_clip = StandardScaler().fit(X_tr_clip)

    candidates = {
        "LogReg_Unclipped_Balanced": (
            LogisticRegression(class_weight="balanced", random_state=42, max_iter=1000).fit(scaler_raw.transform(X_tr), y_tr),
            scaler_raw,
            False,
        ),
        "LogReg_Clipped_Balanced": (
            LogisticRegression(class_weight="balanced", random_state=42, max_iter=1000).fit(scaler_clip.transform(X_tr_clip), y_tr),
            scaler_clip,
            True,
        ),
        "RandomForest_Ceiling": (
            RandomForestClassifier(n_estimators=100, max_depth=8, class_weight="balanced", random_state=42).fit(X_tr, y_tr),
            None,
            False,
        ),
    }

    rows = []
    best_lr_name = "LogReg_Clipped_Balanced"
    best_thresh = 0.50

    for name, (clf, sc, use_clip) in candidates.items():
        def get_prob(X_in):
            X_use = np.clip(X_in, p1_bounds, p99_bounds) if use_clip else X_in
            X_use = sc.transform(X_use) if sc is not None else X_use
            return clf.predict_proba(X_use)[:, 1]

        p_tr, p_va, p_te = get_prob(X_tr), get_prob(X_va), get_prob(X_te)

        # Tune threshold on val to maximize F1 for the linear models
        thresh = 0.50
        if "LogReg" in name:
            best_f1 = -1.0
            for th in np.linspace(0.30, 0.70, 41):
                f1 = f1_score(y_va, (p_va >= th).astype(int), zero_division=0)
                if f1 > best_f1:
                    best_f1 = f1
                    thresh = float(round(th, 3))
            if name == best_lr_name:
                best_thresh = thresh

        for sp_name, y_s, p_s in (("train", y_tr, p_tr), ("val", y_va, p_va), ("test", y_te, p_te)):
            m = compute_metrics(y_s, p_s, thresh)
            rows.append({"model": name, "split": sp_name, "threshold": thresh, **m})

    comp_df = pd.DataFrame(rows)
    comp_df.to_csv(metrics_dir / "classifier_comparison.csv", index=False)
    print("\n" + comp_df.to_string(index=False))

    # Export selected linear model (LogReg_Clipped_Balanced)
    sel_clf, sel_sc, _ = candidates[best_lr_name]
    ref_out = {
        "selected_model": best_lr_name,
        "features": FEATURES,
        "clip_p1_bounds": [round(float(v), 4) for v in p1_bounds],
        "clip_p99_bounds": [round(float(v), 4) for v in p99_bounds],
        "scaler_mean": [round(float(v), 6) for v in sel_sc.mean_],
        "scaler_scale": [round(float(v), 6) for v in sel_sc.scale_],
        "weights_standardized": [round(float(v), 6) for v in sel_clf.coef_[0]],
        "bias_standardized": round(float(sel_clf.intercept_[0]), 6),
        "prob_threshold": best_thresh,
        "logit_threshold": round(float(np.log(best_thresh / (1.0 - best_thresh))), 6),
    }
    (proc_dir / "classifier_reference.json").write_text(json.dumps(ref_out, indent=2), encoding="utf-8")
    print(f"\nSaved classifier_reference.json ({best_lr_name}, prob_threshold={best_thresh}).")


if __name__ == "__main__":
    main()
