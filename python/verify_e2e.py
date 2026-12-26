"""Phase 10: Export full 6000-sample windows (Normal, Apnea, Invalid) for end-to-end RTL verification."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import wfdb


def to_hex16(val: int) -> str:
    return f"{int(val) & 0xFFFF:04x}"


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    in_dir = root / "simulation" / "input_vectors"
    in_dir.mkdir(parents=True, exist_ok=True)

    hrv_df = pd.read_csv(proc_dir / "hrv_features.csv")
    win_df = pd.read_csv(proc_dir / "window_index.csv")

    n_row = hrv_df[(hrv_df["split"] == "test") & (hrv_df["label_int"] == 0) & (hrv_df["valid_hrv_flag"] == 1)].iloc[0]
    a_row = hrv_df[(hrv_df["split"] == "test") & (hrv_df["label_int"] == 1) & (hrv_df["valid_hrv_flag"] == 1)].iloc[0]
    i_row = win_df[win_df["flatline_flag"]].iloc[0]

    for cname, rec_id, min_idx in (
        ("normal", n_row["record_id"], int(n_row["minute_idx"])),
        ("apnea", a_row["record_id"], int(a_row["minute_idx"])),
        ("invalid", i_row["record_id"], int(i_row["minute_idx"])),
    ):
        start = min_idx * 6000
        d_sig = wfdb.rdrecord(str(raw_dir / rec_id), sampfrom=start, sampto=start + 6000, physical=False).d_signal[:, 0]
        (in_dir / f"e2e_{cname}_6000.hex").write_text("\n".join(to_hex16(v) for v in d_sig) + "\n", encoding="utf-8")
        print(f"Exported e2e_{cname}_6000.hex ({rec_id} min {min_idx})")


if __name__ == "__main__":
    main()
