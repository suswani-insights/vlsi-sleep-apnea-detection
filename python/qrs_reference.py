"""Phase 4: Causal, RTL-friendly R-peak detection (fs = 100 Hz)."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal
import wfdb

FS = 100
FILTER_DELAY_SAMPLES = 7  # From Phase 3 Option_B_FIR15_BP


def load_selected_filter(proc_dir: Path) -> np.ndarray:
    info = json.loads((proc_dir / "selected_filter_coeffs.json").read_text(encoding="utf-8"))
    return np.array(info["b_coeffs"], dtype=np.float64)


def detect_variant_a(filt_sig: np.ndarray, refr_samples: int = 25, thresh_scale: float = 0.35) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Variant A: Causal first-difference + squaring + leaky adaptive threshold + refractory."""
    diff = np.diff(filt_sig, prepend=filt_sig[0])
    env = diff * diff
    n = len(env)
    thresh = np.zeros(n, dtype=np.float64)
    peaks = []
    # Initialize threshold from first 2 seconds
    cur_peak_est = float(np.max(env[: min(200, n)]))
    last_peak = -refr_samples
    for i in range(n):
        val = env[i]
        cur_peak_est = 0.992 * cur_peak_est + 0.008 * val if val < cur_peak_est else 0.875 * cur_peak_est + 0.125 * val
        th = max(thresh_scale * cur_peak_est, 1e-4)
        thresh[i] = th
        if i - last_peak >= refr_samples and val > th:
            # Local peak check over 3-sample causal-ish neighborhood (i-1 was peak)
            if 1 <= i < n - 1 and env[i] >= env[i - 1] and env[i] >= env[i + 1]:
                peaks.append(i)
                last_peak = i
    return np.array(peaks, dtype=int), env, thresh


def detect_variant_b(filt_sig: np.ndarray, mwi_len: int = 10, refr_samples: int = 25, thresh_scale: float = 0.40) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Variant B: Causal moving-window integration (100 ms = 10 samples) + adaptive threshold + refractory."""
    diff = np.diff(filt_sig, prepend=filt_sig[0])
    sq = diff * diff
    env = signal.lfilter(np.ones(mwi_len) / mwi_len, [1.0], sq)
    n = len(env)
    thresh = np.zeros(n, dtype=np.float64)
    peaks = []
    cur_peak_est = float(np.max(env[: min(200, n)]))
    last_peak = -refr_samples
    for i in range(n):
        val = env[i]
        cur_peak_est = 0.992 * cur_peak_est + 0.008 * val if val < cur_peak_est else 0.875 * cur_peak_est + 0.125 * val
        th = max(thresh_scale * cur_peak_est, 1e-4)
        thresh[i] = th
        if i - last_peak >= refr_samples and val > th:
            if 1 <= i < n - 1 and env[i] >= env[i - 1] and env[i] >= env[i + 1]:
                peaks.append(i)
                last_peak = i
    return np.array(peaks, dtype=int), env, thresh


def baseline_find_peaks(filt_sig: np.ndarray) -> np.ndarray:
    """Reference Python detector (scipy.signal.find_peaks) for detector-agreement check."""
    prom = max(0.5 * float(np.std(filt_sig)), 0.05)
    peaks, _ = signal.find_peaks(filt_sig, distance=25, prominence=prom)
    return peaks


def score_peaks(det: np.ndarray, ref: np.ndarray, tol: int = 5) -> tuple[int, int, int]:
    """Match detected peaks to reference peaks within +/- tol samples."""
    tp = 0
    used = set()
    for p in det:
        for idx, r in enumerate(ref):
            if idx not in used and abs(int(p) - int(r)) <= tol:
                tp += 1
                used.add(idx)
                break
    fp = len(det) - tp
    fn = len(ref) - tp
    return tp, fp, fn


def evaluate_split(records: list[str], win_df: pd.DataFrame, raw_dir: Path, b_filt: np.ndarray, split_name: str) -> list[dict]:
    variants = {
        "Variant_A_DiffSq": lambda s: detect_variant_a(s, refr_samples=25, thresh_scale=0.35)[0],
        "Variant_B_MWI10": lambda s: detect_variant_b(s, mwi_len=10, refr_samples=25, thresh_scale=0.40)[0],
    }
    rows = []
    # Sample up to 20 windows per record for fast, representative evaluation
    for vname, vfn in variants.items():
        tp_tot = fp_tot = fn_tot = 0
        valid_rr = total_rr = 0
        bpm_list = []
        for rec_id in records:
            sig = wfdb.rdrecord(str(raw_dir / rec_id)).p_signal[:, 0]
            sub = win_df[(win_df["record_id"] == rec_id) & (~win_df["flatline_flag"]) & (~win_df["has_nan_or_inf"])].head(20)
            for _, r in sub.iterrows():
                w = sig[int(r["start_sample"]) : int(r["end_sample"])]
                filt = signal.lfilter(b_filt, [1.0], w)
                ref = baseline_find_peaks(filt)
                det = vfn(filt)
                tp, fp, fn = score_peaks(det, ref, tol=5)
                tp_tot += tp
                fp_tot += fp
                fn_tot += fn
                if len(det) >= 2:
                    rr_ms = np.diff(det) * 10.0
                    total_rr += len(rr_ms)
                    valid_rr += int(np.sum((rr_ms >= 300.0) & (rr_ms <= 2000.0)))
                    bpm_list.append(len(det))  # 60s window -> count == BPM
        sens = 100.0 * tp_tot / max(tp_tot + fn_tot, 1)
        ppv = 100.0 * tp_tot / max(tp_tot + fp_tot, 1)
        f1 = 2 * sens * ppv / max(sens + ppv, 1e-9)
        plaus = 100.0 * valid_rr / max(total_rr, 1)
        rows.append(
            {
                "split": split_name,
                "variant": vname,
                "agreement_sens_pct": round(sens, 2),
                "agreement_ppv_pct": round(ppv, 2),
                "agreement_f1_pct": round(f1, 2),
                "rr_plausibility_pct": round(plaus, 2),
                "mean_bpm": round(float(np.mean(bpm_list)) if bpm_list else 0.0, 2),
            }
        )
    return rows


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    plot_dir = root / "results" / "signal_plots"
    metrics_dir = root / "results" / "metrics"
    plot_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir.mkdir(parents=True, exist_ok=True)

    b_filt = load_selected_filter(proc_dir)
    win_df = pd.read_csv(proc_dir / "window_index.csv")
    manifest = json.loads((proc_dir / "split_manifest.json").read_text(encoding="utf-8"))

    all_rows = []
    for sp in ("train", "val", "test"):
        all_rows.extend(evaluate_split(manifest["splits"][sp]["records"], win_df, raw_dir, b_filt, sp))

    comp_df = pd.DataFrame(all_rows)
    comp_df.to_csv(metrics_dir / "qrs_detector_comparison.csv", index=False)
    print(comp_df.to_string(index=False))

    # Save selected config (Variant_A_DiffSq: simpler for RTL, no MWI buffer needed)
    qrs_cfg = {
        "selected_variant": "Variant_A_DiffSq",
        "fs_Hz": FS,
        "refractory_samples": 25,
        "refractory_ms": 250,
        "thresh_scale": 0.35,
        "filter_delay_compensation_samples": FILTER_DELAY_SAMPLES,
        "note": "No beat-by-beat .qrs annotations in PhysioNet apnea-ecg; metrics reflect agreement with scipy.signal.find_peaks and physiological RR plausibility (300-2000 ms).",
    }
    (proc_dir / "qrs_config.json").write_text(json.dumps(qrs_cfg, indent=2), encoding="utf-8")

    # Diagnostic plots
    def plot_qrs(rec_id: str, start: int, end: int, title: str, out_path: Path, zoom_sec: tuple[float, float] = (0.0, 10.0)) -> None:
        raw = wfdb.rdrecord(str(raw_dir / rec_id), sampfrom=start, sampto=end).p_signal[:, 0]
        filt = signal.lfilter(b_filt, [1.0], raw)
        peaks, env, thresh = detect_variant_a(filt)
        s0, s1 = int(zoom_sec[0] * FS), int(zoom_sec[1] * FS)
        t = np.arange(s0, s1) / FS
        p_in = peaks[(peaks >= s0) & (peaks < s1)]

        fig, axes = plt.subplots(2, 1, figsize=(12, 5.5), sharex=True)
        axes[0].plot(t, filt[s0:s1], label="Filtered ECG", color="#1f77b4", linewidth=1.0)
        axes[0].scatter(p_in / FS, filt[p_in], color="#d62728", zorder=5, label=f"Detected R-Peaks ({len(p_in)})")
        axes[0].set_title(title)
        axes[0].set_ylabel("Amplitude (mV)")
        axes[0].legend(loc="upper right")
        axes[0].grid(True, alpha=0.3)

        axes[1].plot(t, env[s0:s1], label="Squared Diff Envelope", color="#2ca02c", linewidth=1.0)
        axes[1].plot(t, thresh[s0:s1], label="Adaptive Threshold", color="#ff7f0e", linestyle="--", linewidth=1.1)
        axes[1].set_xlabel("Time (s)")
        axes[1].set_ylabel("Energy")
        axes[1].legend(loc="upper right")
        axes[1].grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(out_path, dpi=150)
        plt.close(fig)

    n_row = win_df[(win_df["label"] == "N") & (~win_df["flatline_flag"])].iloc[0]
    plot_qrs(n_row["record_id"], int(n_row["start_sample"]), int(n_row["end_sample"]),
             f"QRS Detection — Normal (N): {n_row['record_id']} min {n_row['minute_idx']}",
             plot_dir / "qrs_detection_normal.png", (0.0, 10.0))

    a_row = win_df[(win_df["label"] == "A") & (~win_df["flatline_flag"])].iloc[0]
    plot_qrs(a_row["record_id"], int(a_row["start_sample"]), int(a_row["end_sample"]),
             f"QRS Detection — Apnea (A): {a_row['record_id']} min {a_row['minute_idx']}",
             plot_dir / "qrs_detection_apnea.png", (0.0, 10.0))

    plot_qrs(n_row["record_id"], int(n_row["start_sample"]), int(n_row["end_sample"]),
             f"Refractory Period Zoom (250 ms): {n_row['record_id']} min {n_row['minute_idx']}",
             plot_dir / "qrs_refractory_zoom.png", (0.0, 4.0))

    flat_rows = win_df[win_df["flatline_flag"]]
    if not flat_rows.empty:
        f_row = flat_rows.iloc[0]
        plot_qrs(f_row["record_id"], int(f_row["start_sample"]), int(f_row["end_sample"]),
                 f"Invalid / Flatline Signal Handling: {f_row['record_id']} min {f_row['minute_idx']}",
                 plot_dir / "qrs_invalid_signal.png", (0.0, 10.0))
    print("Saved qrs_detector_comparison.csv, qrs_config.json, and diagnostic plots.")


if __name__ == "__main__":
    main()
