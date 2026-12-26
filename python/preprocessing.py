"""Phase 3: Causal, RTL-friendly ECG preprocessing & filter comparison (fs = 100 Hz)."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal
import wfdb

FS = 100


def filter_ma4_hp(x: np.ndarray) -> np.ndarray:
    """Option A: 4-tap Moving Average + shift-add High-Pass (alpha = 1 - 1/32 = 0.96875)."""
    b_ma = np.ones(4) / 4.0
    x_ma = signal.lfilter(b_ma, [1.0], x)
    b_hp = np.array([1.0, -1.0])
    a_hp = np.array([1.0, -0.96875])
    return signal.lfilter(b_hp, a_hp, x_ma)


def get_fir15_coeffs() -> np.ndarray:
    """Option B: 15-tap causal Hamming-windowed FIR bandpass (5-15 Hz @ 100 Hz)."""
    return signal.firwin(15, [5.0, 15.0], pass_zero=False, fs=FS, window="hamming")


def filter_fir15_bp(x: np.ndarray) -> np.ndarray:
    b = get_fir15_coeffs()
    return signal.lfilter(b, [1.0], x)


def filter_pt_int_bp(x: np.ndarray) -> np.ndarray:
    """Option C: Causal Pan-Tompkins-style integer-friendly bandpass."""
    # Low-pass: (1 - z^-6)^2 / (1 - z^-1)^2, DC gain = 36
    b_lp = np.zeros(13)
    b_lp[0], b_lp[6], b_lp[12] = 1.0, -2.0, 1.0
    a_lp = np.array([1.0, -2.0, 1.0])
    x_lp = signal.lfilter(b_lp / 36.0, a_lp, x)
    # High-pass: y[n] = y[n-1] - x[n]/32 + x[n-16] - x[n-17] + x[n-32]/32
    b_hp = np.zeros(33)
    b_hp[0], b_hp[16], b_hp[17], b_hp[32] = -1.0 / 32.0, 1.0, -1.0, 1.0 / 32.0
    a_hp = np.array([1.0, -1.0])
    return signal.lfilter(b_hp, a_hp, x_lp)


def band_power_db(x: np.ndarray, f_low: float, f_high: float) -> float:
    freqs, psd = signal.welch(x, fs=FS, nperseg=min(1024, len(x)))
    mask = (freqs >= f_low) & (freqs <= f_high)
    power = float(np.trapezoid(psd[mask], freqs[mask])) if np.any(mask) else 1e-12
    return 10.0 * np.log10(max(power, 1e-12))


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    plot_dir = root / "results" / "signal_plots"
    metrics_dir = root / "results" / "metrics"
    plot_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir.mkdir(parents=True, exist_ok=True)

    win_df = pd.read_csv(proc_dir / "window_index.csv")
    manifest = json.loads((proc_dir / "split_manifest.json").read_text(encoding="utf-8"))
    eval_records = sorted(manifest["splits"]["train"]["records"][:6] + manifest["splits"]["val"]["records"][:4])

    filters = {
        "Option_A_MA4_HP": {"fn": filter_ma4_hp, "taps": 6, "mults": 1, "latency_samples": 2},
        "Option_B_FIR15_BP": {"fn": filter_fir15_bp, "taps": 15, "mults": 8, "latency_samples": 7},
        "Option_C_PT_INT_BP": {"fn": filter_pt_int_bp, "taps": 45, "mults": 0, "latency_samples": 21},
    }

    # Evaluate on train/val subset (never test!)
    raw_segments = []
    for rec_id in eval_records:
        sig = wfdb.rdrecord(str(raw_dir / rec_id)).p_signal[:, 0]
        sub = win_df[(win_df["record_id"] == rec_id) & (~win_df["flatline_flag"]) & (~win_df["has_nan_or_inf"])].head(15)
        for _, r in sub.iterrows():
            raw_segments.append(sig[int(r["start_sample"]) : int(r["end_sample"])])

    raw_concat = np.concatenate(raw_segments)
    raw_lf = band_power_db(raw_concat, 0.0, 0.5)
    raw_hf = band_power_db(raw_concat, 35.0, 50.0)

    comp_rows = []
    filtered_outputs = {}
    for name, info in filters.items():
        outs = [info["fn"](seg) for seg in raw_segments]
        cat = np.concatenate(outs)
        filtered_outputs[name] = cat
        lf_red = raw_lf - band_power_db(cat, 0.0, 0.5)
        hf_red = raw_hf - band_power_db(cat, 35.0, 50.0)
        qrs_crest = float(np.percentile(np.abs(cat), 99.5) / (np.std(cat) + 1e-9))
        comp_rows.append(
            {
                "filter_name": name,
                "taps": info["taps"],
                "multipliers": info["mults"],
                "latency_samples": info["latency_samples"],
                "latency_ms": info["latency_samples"] * 10,
                "baseline_reduction_dB": round(lf_red, 2),
                "hf_reduction_dB": round(hf_red, 2),
                "qrs_crest_ratio": round(qrs_crest, 2),
                "min_mV": round(float(np.min(cat)), 4),
                "max_mV": round(float(np.max(cat)), 4),
                "mean_mV": round(float(np.mean(cat)), 4),
                "std_mV": round(float(np.std(cat)), 4),
                "p1_mV": round(float(np.percentile(cat, 1)), 4),
                "p99_mV": round(float(np.percentile(cat, 99)), 4),
            }
        )

    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(metrics_dir / "filter_comparison.csv", index=False)
    print(comp_df.to_string(index=False))

    # Save selected filter (Option_B_FIR15_BP) coefficients
    fir15_b = get_fir15_coeffs()
    sel_info = {
        "selected_filter": "Option_B_FIR15_BP",
        "type": "Causal Hamming-windowed FIR Bandpass",
        "fs_Hz": FS,
        "cutoff_Hz": [5.0, 15.0],
        "num_taps": 15,
        "latency_samples": 7,
        "latency_ms": 70,
        "b_coeffs": [round(float(c), 8) for c in fir15_b],
        "a_coeffs": [1.0],
    }
    (proc_dir / "selected_filter_coeffs.json").write_text(json.dumps(sel_info, indent=2), encoding="utf-8")

    # Plots 1-3: Normal, Apnea, Noisy 10s segments
    def plot_10s(seg: np.ndarray, title: str, out_path: Path, all_filters: bool = True) -> None:
        t = np.arange(10 * FS) / FS
        fig, ax = plt.subplots(figsize=(12, 4.5))
        ax.plot(t, seg[: 10 * FS], label="Raw ECG", color="gray", alpha=0.6, linewidth=0.9)
        if all_filters:
            for fname, finfo in filters.items():
                y = finfo["fn"](seg)[: 10 * FS]
                ax.plot(t, y, label=fname, linewidth=1.1)
        else:
            y = filter_fir15_bp(seg)[: 10 * FS]
            ax.plot(t, y, label="Selected (Option_B_FIR15_BP)", color="#d62728", linewidth=1.2)
        ax.set_title(title)
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Amplitude (mV)")
        ax.legend(loc="upper right")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(out_path, dpi=150)
        plt.close(fig)

    n_row = win_df[(win_df["label"] == "N") & (~win_df["flatline_flag"])].iloc[0]
    n_seg = wfdb.rdrecord(str(raw_dir / n_row["record_id"]), sampfrom=int(n_row["start_sample"]), sampto=int(n_row["end_sample"])).p_signal[:, 0]
    plot_10s(n_seg, f"Filter Comparison — Normal (N): {n_row['record_id']} min {n_row['minute_idx']}", plot_dir / "filter_comparison_normal.png", True)

    a_row = win_df[(win_df["label"] == "A") & (~win_df["flatline_flag"])].iloc[0]
    a_seg = wfdb.rdrecord(str(raw_dir / a_row["record_id"]), sampfrom=int(a_row["start_sample"]), sampto=int(a_row["end_sample"])).p_signal[:, 0]
    plot_10s(a_seg, f"Filter Comparison — Apnea (A): {a_row['record_id']} min {a_row['minute_idx']}", plot_dir / "filter_comparison_apnea.png", True)

    # Noisy segment (highest ptp in first 5 train records)
    best_seg = max(raw_segments[:50], key=lambda s: float(np.ptp(s)))
    plot_10s(best_seg, "Selected Filter on High-Amplitude / Noisy Segment", plot_dir / "filter_comparison_noisy.png", False)

    # Plot 4: Frequency response
    fig, ax = plt.subplots(figsize=(10, 4.5))
    w, h_b = signal.freqz(fir15_b, [1.0], worN=512, fs=FS)
    ax.plot(w, 20 * np.log10(np.maximum(np.abs(h_b), 1e-6)), label="Option_B_FIR15_BP (5-15 Hz)", linewidth=1.5)
    w_a, h_a = signal.freqz(np.ones(4) / 4.0, [1.0], worN=512, fs=FS)
    _, h_ahp = signal.freqz([1.0, -1.0], [1.0, -0.96875], worN=512, fs=FS)
    ax.plot(w_a, 20 * np.log10(np.maximum(np.abs(h_a * h_ahp), 1e-6)), label="Option_A_MA4_HP", linewidth=1.2)
    ax.set_title("Causal Filter Magnitude Response (0–50 Hz)")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_ylim(-50, 5)
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    plt.savefig(plot_dir / "filter_frequency_response.png", dpi=150)
    plt.close(fig)

    # Plot 5: Filtered amplitude distribution for selected filter
    sel_out = filtered_outputs["Option_B_FIR15_BP"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(sel_out, bins=100, color="#1f77b4", alpha=0.85)
    ax.set_title(
        f"Post-Filter Amplitude Distribution (Option_B_FIR15_BP)\n"
        f"min={np.min(sel_out):.3f}, max={np.max(sel_out):.3f}, p1={np.percentile(sel_out,1):.3f}, p99={np.percentile(sel_out,99):.3f}, std={np.std(sel_out):.3f} mV"
    )
    ax.set_xlabel("Filtered Amplitude (mV)")
    ax.set_ylabel("Count")
    ax.set_yscale("log")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_dir / "filtered_amplitude_distribution.png", dpi=150)
    plt.close(fig)
    print("Saved filter_comparison.csv, selected_filter_coeffs.json, and all 5 plots.")


if __name__ == "__main__":
    main()
