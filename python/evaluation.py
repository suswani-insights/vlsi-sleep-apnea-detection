"""Phase 6 (Part 2): Locked test evaluation, per-record error analysis, and plots."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, f1_score, precision_recall_curve, roc_curve


def predict_from_ref(X: np.ndarray, ref: dict) -> tuple[np.ndarray, np.ndarray]:
    X_clip = np.clip(X, ref["clip_p1_bounds"], ref["clip_p99_bounds"])
    X_std = (X_clip - np.array(ref["scaler_mean"])) / np.array(ref["scaler_scale"])
    logits = X_std @ np.array(ref["weights_standardized"]) + ref["bias_standardized"]
    probs = 1.0 / (1.0 + np.exp(-logits))
    preds = (probs >= ref["prob_threshold"]).astype(int)
    return probs, preds


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    proc_dir = root / "dataset" / "processed"
    metrics_dir = root / "results" / "metrics"
    plot_dir = root / "results" / "signal_plots"
    plot_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(proc_dir / "hrv_features.csv")
    ref = json.loads((proc_dir / "classifier_reference.json").read_text(encoding="utf-8"))
    feats = ref["features"]

    va = df[(df["split"] == "val") & (df["valid_hrv_flag"] == 1)]
    te = df[(df["split"] == "test") & (df["valid_hrv_flag"] == 1)].copy()

    p_va, _ = predict_from_ref(va[feats].to_numpy(), ref)
    p_te, pred_te = predict_from_ref(te[feats].to_numpy(), ref)
    y_va = va["label_int"].to_numpy()
    y_te = te["label_int"].to_numpy()
    te["pred"] = pred_te

    cm = confusion_matrix(y_te, pred_te)
    cm_dict = {"tn": int(cm[0, 0]), "fp": int(cm[0, 1]), "fn": int(cm[1, 0]), "tp": int(cm[1, 1])}
    (metrics_dir / "test_confusion_matrix.json").write_text(json.dumps(cm_dict, indent=2), encoding="utf-8")
    print(f"Test Confusion Matrix: {cm_dict}")

    # Per-record F1 on test
    rec_rows = []
    for rec_id, grp in te.groupby("record_id", sort=True):
        f1 = f1_score(grp["label_int"], grp["pred"], zero_division=0)
        acc = float(np.mean(grp["label_int"] == grp["pred"]))
        rec_rows.append({"record_id": rec_id, "windows": len(grp), "accuracy": round(acc, 4), "f1": round(float(f1), 4)})
    rec_df = pd.DataFrame(rec_rows)
    print("\nPer-Record Test Performance:\n" + rec_df.to_string(index=False))

    # Plot 1: ROC & PR curves (val vs test)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for name, y_s, p_s in (("Val", y_va, p_va), ("Test", y_te, p_te)):
        fpr, tpr, _ = roc_curve(y_s, p_s)
        prec, rec, _ = precision_recall_curve(y_s, p_s)
        axes[0].plot(fpr, tpr, label=name)
        axes[1].plot(rec, prec, label=name)
    axes[0].plot([0, 1], [0, 1], "k--", alpha=0.4)
    axes[0].set_title("ROC Curve (LogReg_Clipped_Balanced)")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].set_title("Precision-Recall Curve")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_dir / "classifier_roc_pr_val.png", dpi=150)
    plt.close(fig)

    # Plot 2: Confusion matrix heatmap
    fig, ax = plt.subplots(figsize=(5, 4.5))
    ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["Normal (N)", "Apnea (A)"]).plot(ax=ax, cmap="Blues")
    ax.set_title("Test Confusion Matrix (Locked LogReg)")
    plt.tight_layout()
    plt.savefig(plot_dir / "confusion_matrix_test.png", dpi=150)
    plt.close(fig)

    # Plot 3: Per-record F1 on test
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(rec_df["record_id"], rec_df["f1"], color="#1f77b4")
    ax.set_title("Per-Record F1 Score on Locked Test Set")
    ax.set_ylabel("F1 Score")
    ax.set_ylim(0, 1.0)
    ax.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_dir / "per_record_f1_test.png", dpi=150)
    plt.close(fig)
    print("Saved test_confusion_matrix.json and all 3 classifier plots.")


if __name__ == "__main__":
    main()
