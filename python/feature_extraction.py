"""Phase 5 (Part 2): Time-domain HRV feature extraction & exploratory plots."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal
import wfdb

from qrs_reference import detect_variant_a, load_selected_filter

MIN_RR_SAMPLES = 30
MAX_RR_SAMPLES = 200
MIN_VALID_RR_FOR_HRV = 5


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    plot_dir = root / "results" / "signal_plots"
    plot_dir.mkdir(parents=True, exist_ok=True)

    b_filt = load_selected_filter(proc_dir)
    win_df = pd.read_csv(proc_dir / "window_index.csv")
    manifest = json.loads((proc_dir / "split_manifest.json").read_text(encoding="utf-8"))

    rec_to_split = {r: sp for sp, info in manifest["splits"].items() for r in info["records"]}

    hrv_rows = []
    rr_norm_sample = []
    rr_apnea_sample = []

    for rec_id, grp in win_df.groupby("record_id", sort=True):
        sig = wfdb.rdrecord(str(raw_dir / rec_id)).p_signal[:, 0]
        sp = rec_to_split.get(rec_id, "unknown")
        for _, r in grp.iterrows():
            invalid_sig = bool(r["flatline_flag"] or r["has_nan_or_inf"])
            if invalid_sig:
                hrv_rows.append(
                    {
                        "record_id": rec_id,
                        "minute_idx": int(r["minute_idx"]),
                        "split": sp,
                        "label_int": int(r["label_int"]),
                        "valid_hrv_flag": 0,
                        "valid_rr_count": 0,
                        "mean_rr_ms": np.nan,
                        "sdnn_ms": np.nan,
                        "rmssd_ms": np.nan,
                    }
                )
                continue

            w = sig[int(r["start_sample"]) : int(r["end_sample"])]
            filt = signal.lfilter(b_filt, [1.0], w)
            peaks, _, _ = detect_variant_a(filt, refr_samples=25, thresh_scale=0.35)
            if len(peaks) < 2:
                hrv_rows.append(
                    {
                        "record_id": rec_id,
                        "minute_idx": int(r["minute_idx"]),
                        "split": sp,
                        "label_int": int(r["label_int"]),
                        "valid_hrv_flag": 0,
                        "valid_rr_count": 0,
                        "mean_rr_ms": np.nan,
                        "sdnn_ms": np.nan,
                        "rmssd_ms": np.nan,
                    }
                )
                continue

            drr = np.diff(peaks)
            valid_rr_ms = drr[(drr >= MIN_RR_SAMPLES) & (drr <= MAX_RR_SAMPLES)] * 10.0
            if len(valid_rr_ms) < MIN_VALID_RR_FOR_HRV:
                hrv_rows.append(
                    {
                        "record_id": rec_id,
                        "minute_idx": int(r["minute_idx"]),
                        "split": sp,
                        "label_int": int(r["label_int"]),
                        "valid_hrv_flag": 0,
                        "valid_rr_count": int(len(valid_rr_ms)),
                        "mean_rr_ms": np.nan,
                        "sdnn_ms": np.nan,
                        "rmssd_ms": np.nan,
                    }
                )
                continue

            if len(rr_norm_sample) < 20000 and int(r["label_int"]) == 0:
                rr_norm_sample.extend(valid_rr_ms.tolist())
            elif len(rr_apnea_sample) < 20000 and int(r["label_int"]) == 1:
                rr_apnea_sample.extend(valid_rr_ms.tolist())

            mean_rr = float(np.mean(valid_rr_ms))
            sdnn = float(np.std(valid_rr_ms, ddof=1))
            rmssd = float(np.sqrt(np.mean(np.diff(valid_rr_ms) ** 2)))

            hrv_rows.append(
                {
                    "record_id": rec_id,
                    "minute_idx": int(r["minute_idx"]),
                    "split": sp,
                    "label_int": int(r["label_int"]),
                    "valid_hrv_flag": 1,
                    "valid_rr_count": int(len(valid_rr_ms)),
                    "mean_rr_ms": round(mean_rr, 3),
                    "sdnn_ms": round(sdnn, 3),
                    "rmssd_ms": round(rmssd, 3),
                }
            )

    hrv_df = pd.DataFrame(hrv_rows)
    hrv_df.to_csv(proc_dir / "hrv_features.csv", index=False)

    # Train-only dynamic range stats for Phase 7
    train_valid = hrv_df[(hrv_df["split"] == "train") & (hrv_df["valid_hrv_flag"] == 1)]
    stats = {}
    for col in ("mean_rr_ms", "sdnn_ms", "rmssd_ms"):
        vals = train_valid[col].dropna().to_numpy()
        stats[col] = {
            "min": round(float(np.min(vals)), 3),
            "max": round(float(np.max(vals)), 3),
            "mean": round(float(np.mean(vals)), 3),
            "std": round(float(np.std(vals)), 3),
            "p1": round(float(np.percentile(vals, 1)), 3),
            "p99": round(float(np.percentile(vals, 99)), 3),
        }
    (proc_dir / "hrv_feature_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    # Summary print
    for sp in ("train", "val", "test"):
        sub = hrv_df[hrv_df["split"] == sp]
        val_cnt = int((sub["valid_hrv_flag"] == 1).sum())
        inv_cnt = int((sub["valid_hrv_flag"] == 0).sum())
        print(f"Split {sp:5s}: valid={val_cnt}, invalid/low-beat={inv_cnt}")
    for lbl, name in ((0, "Normal (N)"), (1, "Apnea (A)")):
        sub = hrv_df[(hrv_df["label_int"] == lbl) & (hrv_df["valid_hrv_flag"] == 1)]
        print(f"{name}: MeanRR={sub['mean_rr_ms'].mean():.2f} ms, SDNN={sub['sdnn_ms'].mean():.2f} ms, RMSSD={sub['rmssd_ms'].mean():.2f} ms")

    # Plot 1: RR distribution N vs A
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(rr_norm_sample, bins=50, alpha=0.6, label="Normal (N)", density=True)
    ax.hist(rr_apnea_sample, bins=50, alpha=0.6, label="Apnea (A)", density=True)
    ax.set_title("RR Interval Distribution: Normal vs Apnea")
    ax.set_xlabel("RR Interval (ms)")
    ax.set_ylabel("Density")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_dir / "rr_distribution_normal_vs_apnea.png", dpi=150)
    plt.close(fig)

    # Plot 2: HRV features comparison (N vs A)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    valid_all = hrv_df[hrv_df["valid_hrv_flag"] == 1]
    for ax, col, title in zip(axes, ("mean_rr_ms", "sdnn_ms", "rmssd_ms"), ("Mean RR (ms)", "SDNN (ms)", "RMSSD (ms)")):
        n_vals = valid_all[valid_all["label_int"] == 0][col].dropna()
        a_vals = valid_all[valid_all["label_int"] == 1][col].dropna()
        ax.boxplot([n_vals, a_vals], tick_labels=["Normal (N)", "Apnea (A)"], showfliers=False)
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_dir / "hrv_features_comparison.png", dpi=150)
    plt.close(fig)

    # Plot 3: HRV validity summary per split
    splits = ["train", "val", "test"]
    v_counts = [int(((hrv_df["split"] == s) & (hrv_df["valid_hrv_flag"] == 1)).sum()) for s in splits]
    i_counts = [int(((hrv_df["split"] == s) & (hrv_df["valid_hrv_flag"] == 0)).sum()) for s in splits]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(splits, v_counts, label="Valid HRV", color="#2ca02c")
    ax.bar(splits, i_counts, bottom=v_counts, label="Invalid / Low-Beat", color="#d62728")
    ax.set_title("HRV Window Validity Summary per Split")
    ax.set_ylabel("60 s Windows")
    ax.legend()
    plt.tight_layout()
    plt.savefig(plot_dir / "hrv_validity_summary.png", dpi=150)
    plt.close(fig)
    print("Saved hrv_features.csv, hrv_feature_stats.json, and all 3 plots.")


if __name__ == "__main__":
    main()
