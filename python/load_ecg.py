"""Load PhysioNet Apnea-ECG records, align 60s windows with minute-level .apn labels, and save summaries."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import wfdb

WINDOW_SAMPLES = 6000  # 60 seconds * 100 Hz


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)

    record_ids = sorted(p.stem for p in raw_dir.glob("*.hea"))
    if not record_ids:
        raise FileNotFoundError(f"No .hea files found in {raw_dir}")

    record_rows: list[dict] = []
    window_rows: list[dict] = []

    for rec_id in record_ids:
        rec_path = str(raw_dir / rec_id)
        rec_phys = wfdb.rdrecord(rec_path)
        rec_dig = wfdb.rdrecord(rec_path, physical=False)
        ann = wfdb.rdann(rec_path, "apn")

        p_sig = rec_phys.p_signal[:, 0]
        d_sig = rec_dig.d_signal[:, 0]
        fs = int(rec_phys.fs)
        sig_len = int(rec_phys.sig_len)

        a_count = 0
        n_count = 0
        other_count = 0

        for idx, sym in enumerate(ann.symbol):
            sample_pos = int(ann.sample[idx])
            minute_idx = sample_pos // WINDOW_SAMPLES
            start = minute_idx * WINDOW_SAMPLES
            end = start + WINDOW_SAMPLES
            if end > sig_len:
                continue  # skip trailing partial minute

            if sym == "A":
                label_int = 1
                a_count += 1
            elif sym == "N":
                label_int = 0
                n_count += 1
            else:
                other_count += 1
                continue

            win_p = p_sig[start:end]
            has_nan_or_inf = bool(not np.all(np.isfinite(win_p)))
            flatline_flag = bool(np.std(win_p) < 1e-4)

            window_rows.append(
                {
                    "record_id": rec_id,
                    "minute_idx": minute_idx,
                    "start_sample": start,
                    "end_sample": end,
                    "label": sym,
                    "label_int": label_int,
                    "has_nan_or_inf": has_nan_or_inf,
                    "flatline_flag": flatline_flag,
                }
            )

        total_labeled = a_count + n_count
        apnea_pct = (100.0 * a_count / total_labeled) if total_labeled > 0 else 0.0
        record_rows.append(
            {
                "record_id": rec_id,
                "fs": fs,
                "sig_len": sig_len,
                "duration_min": round(sig_len / (fs * 60.0), 2),
                "sig_name": rec_phys.sig_name[0],
                "units": rec_phys.units[0],
                "adc_gain": float(rec_phys.adc_gain[0]),
                "baseline": int(rec_phys.baseline[0]),
                "fmt": rec_phys.fmt[0],
                "labeled_minutes": total_labeled,
                "A_count": a_count,
                "N_count": n_count,
                "other_symbols": other_count,
                "apnea_pct": round(apnea_pct, 2),
                "adc_min": int(np.min(d_sig)),
                "adc_max": int(np.max(d_sig)),
                "phys_min_mV": round(float(np.min(p_sig)), 4),
                "phys_max_mV": round(float(np.max(p_sig)), 4),
            }
        )

    rec_df = pd.DataFrame(record_rows)
    win_df = pd.DataFrame(window_rows)

    rec_df.to_csv(proc_dir / "record_summary.csv", index=False)
    win_df.to_csv(proc_dir / "window_index.csv", index=False)

    print(f"Processed {len(rec_df)} records and {len(win_df)} aligned 60s windows.")
    print(f"Total A windows: {int((win_df['label_int'] == 1).sum())}, Total N windows: {int((win_df['label_int'] == 0).sum())}")
    print(f"NaN/Inf windows: {int(win_df['has_nan_or_inf'].sum())}, Flatline windows: {int(win_df['flatline_flag'].sum())}")


if __name__ == "__main__":
    main()
