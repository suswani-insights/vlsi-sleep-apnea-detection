"""Generate exploratory ECG signal plots and fixed-point profiling histograms."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import wfdb

WINDOW_SAMPLES = 6000
FS = 100


def plot_window_with_zoom(sig: np.ndarray, title: str, out_path: Path) -> None:
    t_full = np.arange(len(sig)) / FS
    t_zoom = np.arange(10 * FS) / FS
    fig, axes = plt.subplots(2, 1, figsize=(12, 6))
    axes[0].plot(t_full, sig, linewidth=0.7, color="#1f77b4")
    axes[0].set_title(f"{title} — Full 60 s Window")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude (mV)")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(t_zoom, sig[: 10 * FS], linewidth=1.0, color="#d62728")
    axes[1].set_title("Zoomed First 10 s (QRS Complexes)")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("Amplitude (mV)")
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    plot_dir = root / "results" / "signal_plots"
    plot_dir.mkdir(parents=True, exist_ok=True)

    win_df = pd.read_csv(proc_dir / "window_index.csv")
    rec_df = pd.read_csv(proc_dir / "record_summary.csv")
    manifest = json.loads((proc_dir / "split_manifest.json").read_text(encoding="utf-8"))

    # 1. Normal window example
    n_row = win_df[(win_df["label"] == "N") & (~win_df["flatline_flag"]) & (~win_df["has_nan_or_inf"])].iloc[0]
    n_sig = wfdb.rdrecord(str(raw_dir / n_row["record_id"]), sampfrom=int(n_row["start_sample"]), sampto=int(n_row["end_sample"])).p_signal[:, 0]
    plot_window_with_zoom(n_sig, f"Normal (N) Window: {n_row['record_id']} min {n_row['minute_idx']}", plot_dir / "normal_window_example.png")

    # 2. Apnea window example
    a_row = win_df[(win_df["label"] == "A") & (~win_df["flatline_flag"]) & (~win_df["has_nan_or_inf"])].iloc[0]
    a_sig = wfdb.rdrecord(str(raw_dir / a_row["record_id"]), sampfrom=int(a_row["start_sample"]), sampto=int(a_row["end_sample"])).p_signal[:, 0]
    plot_window_with_zoom(a_sig, f"Apnea (A) Window: {a_row['record_id']} min {a_row['minute_idx']}", plot_dir / "apnea_window_example.png")

    # 3. Noisy / artifact example (pick window with highest peak-to-peak amplitude among a sample of records)
    best_ptp = -1.0
    best_sig = n_sig
    best_desc = ""
    for rec_id in rec_df["record_id"].iloc[:10]:
        rec = wfdb.rdrecord(str(raw_dir / rec_id)).p_signal[:, 0]
        sub = win_df[win_df["record_id"] == rec_id]
        for _, r in sub.iterrows():
            w = rec[int(r["start_sample"]) : int(r["end_sample"])]
            ptp = float(np.ptp(w))
            if ptp > best_ptp:
                best_ptp = ptp
                best_sig = w
                best_desc = f"{rec_id} min {int(r['minute_idx'])} (ptp={ptp:.2f} mV)"
    plot_window_with_zoom(best_sig, f"High-Amplitude / Artifact Window: {best_desc}", plot_dir / "noisy_or_artifact_example.png")

    # 4. Amplitude distribution (raw ADC & physical mV across all records, strided for speed)
    adc_samples = []
    phys_samples = []
    for rec_id in rec_df["record_id"]:
        d = wfdb.rdrecord(str(raw_dir / rec_id), physical=False).d_signal[::10, 0]
        p = wfdb.rdrecord(str(raw_dir / rec_id)).p_signal[::10, 0]
        adc_samples.append(d)
        phys_samples.append(p)
    adc_all = np.concatenate(adc_samples)
    phys_all = np.concatenate(phys_samples)

    stats = {
        "adc": {
            "min": int(np.min(adc_all)),
            "max": int(np.max(adc_all)),
            "mean": round(float(np.mean(adc_all)), 2),
            "std": round(float(np.std(adc_all)), 2),
            "p1": round(float(np.percentile(adc_all, 1)), 2),
            "p99": round(float(np.percentile(adc_all, 99)), 2),
        },
        "phys_mV": {
            "min": round(float(np.min(phys_all)), 4),
            "max": round(float(np.max(phys_all)), 4),
            "mean": round(float(np.mean(phys_all)), 4),
            "std": round(float(np.std(phys_all)), 4),
            "p1": round(float(np.percentile(phys_all, 1)), 4),
            "p99": round(float(np.percentile(phys_all, 99)), 4),
        },
    }
    (proc_dir / "dynamic_range_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].hist(adc_all, bins=100, color="#2ca02c", alpha=0.8)
    axes[0].set_title(f"Raw ADC Distribution\nmin={stats['adc']['min']}, max={stats['adc']['max']}, p1={stats['adc']['p1']}, p99={stats['adc']['p99']}")
    axes[0].set_xlabel("ADC Value (16-bit signed)")
    axes[0].set_ylabel("Count")
    axes[0].set_yscale("log")

    axes[1].hist(phys_all, bins=100, color="#9467bd", alpha=0.8)
    axes[1].set_title(f"Physical mV Distribution\nmin={stats['phys_mV']['min']}, max={stats['phys_mV']['max']}, p1={stats['phys_mV']['p1']}, p99={stats['phys_mV']['p99']}")
    axes[1].set_xlabel("Amplitude (mV)")
    axes[1].set_ylabel("Count")
    axes[1].set_yscale("log")

    plt.tight_layout()
    plt.savefig(plot_dir / "amplitude_distribution.png", dpi=150)
    plt.close(fig)

    # 5. Class distribution per record and per split
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={"width_ratios": [3, 1]})
    axes[0].bar(rec_df["record_id"], rec_df["N_count"], label="Normal (N)", color="#1f77b4")
    axes[0].bar(rec_df["record_id"], rec_df["A_count"], bottom=rec_df["N_count"], label="Apnea (A)", color="#ff7f0e")
    axes[0].set_title("Minute-Level Class Distribution per Record")
    axes[0].set_ylabel("60 s Windows")
    axes[0].tick_params(axis="x", rotation=90)
    axes[0].legend()

    splits = ["train", "val", "test"]
    n_vals = [manifest["splits"][s]["N_count"] for s in splits]
    a_vals = [manifest["splits"][s]["A_count"] for s in splits]
    axes[1].bar(splits, n_vals, label="Normal (N)", color="#1f77b4")
    axes[1].bar(splits, a_vals, bottom=n_vals, label="Apnea (A)", color="#ff7f0e")
    axes[1].set_title("Class Distribution per Split")
    axes[1].set_ylabel("60 s Windows")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(plot_dir / "class_distribution.png", dpi=150)
    plt.close(fig)
    print("Generated all 5 plots in results/signal_plots/ and saved dynamic_range_stats.json.")


if __name__ == "__main__":
    main()
