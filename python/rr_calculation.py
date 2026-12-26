"""Phase 5 (Part 1): RR interval calculation across all 17,023 windows."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import signal
import wfdb

from qrs_reference import detect_variant_a, load_selected_filter

FS = 100
MIN_RR_SAMPLES = 30   # 300 ms
MAX_RR_SAMPLES = 200  # 2000 ms


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"

    b_filt = load_selected_filter(proc_dir)
    win_df = pd.read_csv(proc_dir / "window_index.csv")
    manifest = json.loads((proc_dir / "split_manifest.json").read_text(encoding="utf-8"))

    rec_to_split = {}
    for sp, info in manifest["splits"].items():
        for r in info["records"]:
            rec_to_split[r] = sp

    rows = []
    for rec_id, grp in win_df.groupby("record_id", sort=True):
        sig = wfdb.rdrecord(str(raw_dir / rec_id)).p_signal[:, 0]
        sp = rec_to_split.get(rec_id, "unknown")
        for _, r in grp.iterrows():
            invalid_sig = bool(r["flatline_flag"] or r["has_nan_or_inf"])
            if invalid_sig:
                rows.append(
                    {
                        "record_id": rec_id,
                        "minute_idx": int(r["minute_idx"]),
                        "split": sp,
                        "label_int": int(r["label_int"]),
                        "invalid_signal": True,
                        "total_beats": 0,
                        "valid_rr_count": 0,
                        "rejected_rr_count": 0,
                        "min_rr_ms": np.nan,
                        "max_rr_ms": np.nan,
                        "median_rr_ms": np.nan,
                    }
                )
                continue

            w = sig[int(r["start_sample"]) : int(r["end_sample"])]
            filt = signal.lfilter(b_filt, [1.0], w)
            peaks, _, _ = detect_variant_a(filt, refr_samples=25, thresh_scale=0.35)

            if len(peaks) < 2:
                rows.append(
                    {
                        "record_id": rec_id,
                        "minute_idx": int(r["minute_idx"]),
                        "split": sp,
                        "label_int": int(r["label_int"]),
                        "invalid_signal": False,
                        "total_beats": int(len(peaks)),
                        "valid_rr_count": 0,
                        "rejected_rr_count": 0,
                        "min_rr_ms": np.nan,
                        "max_rr_ms": np.nan,
                        "median_rr_ms": np.nan,
                    }
                )
                continue

            drr = np.diff(peaks)
            valid_mask = (drr >= MIN_RR_SAMPLES) & (drr <= MAX_RR_SAMPLES)
            valid_rr_ms = drr[valid_mask] * 10.0
            rejected = int(np.sum(~valid_mask))

            rows.append(
                {
                    "record_id": rec_id,
                    "minute_idx": int(r["minute_idx"]),
                    "split": sp,
                    "label_int": int(r["label_int"]),
                    "invalid_signal": False,
                    "total_beats": int(len(peaks)),
                    "valid_rr_count": int(len(valid_rr_ms)),
                    "rejected_rr_count": rejected,
                    "min_rr_ms": round(float(np.min(valid_rr_ms)), 2) if len(valid_rr_ms) else np.nan,
                    "max_rr_ms": round(float(np.max(valid_rr_ms)), 2) if len(valid_rr_ms) else np.nan,
                    "median_rr_ms": round(float(np.median(valid_rr_ms)), 2) if len(valid_rr_ms) else np.nan,
                }
            )

    out_df = pd.DataFrame(rows)
    out_df.to_csv(proc_dir / "rr_intervals_summary.csv", index=False)
    print(f"Saved rr_intervals_summary.csv ({len(out_df)} windows).")
    print(f"Total valid RR intervals: {int(out_df['valid_rr_count'].sum())}, Rejected: {int(out_df['rejected_rr_count'].sum())}")


if __name__ == "__main__":
    main()
