"""Phase 8: Export bit-accurate fixed-point test vectors & expected outputs for Verilog."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import wfdb


def to_hex16(val: int) -> str:
    return f"{int(val) & 0xFFFF:04x}"


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    raw_dir = root / "dataset" / "raw"
    proc_dir = root / "dataset" / "processed"
    in_dir = root / "simulation" / "input_vectors"
    exp_dir = root / "simulation" / "expected_outputs"
    in_dir.mkdir(parents=True, exist_ok=True)
    exp_dir.mkdir(parents=True, exist_ok=True)

    fp = json.loads((proc_dir / "fixed_point_params.json").read_text(encoding="utf-8"))
    hrv_df = pd.read_csv(proc_dir / "hrv_features.csv")
    win_df = pd.read_csv(proc_dir / "window_index.csv")

    b_q14 = np.array(fp["fir_coeffs_q14"], dtype=np.int64)
    w_q16 = np.array(fp["w_eff_q16"], dtype=np.int64)
    b_clf_q16 = int(fp["b_eff_q16"])
    p1_int = np.array(fp["clip_p1_int_ms"], dtype=np.int64)
    p99_int = np.array(fp["clip_p99_int_ms"], dtype=np.int64)

    # Pick 1 Normal, 1 Apnea, 1 Invalid/Flatline window
    n_row = hrv_df[(hrv_df["split"] == "test") & (hrv_df["label_int"] == 0) & (hrv_df["valid_hrv_flag"] == 1)].iloc[0]
    a_row = hrv_df[(hrv_df["split"] == "test") & (hrv_df["label_int"] == 1) & (hrv_df["valid_hrv_flag"] == 1)].iloc[0]
    i_row = win_df[win_df["flatline_flag"]].iloc[0]

    cases = [
        ("normal", n_row["record_id"], int(n_row["minute_idx"]), 0),
        ("apnea", a_row["record_id"], int(a_row["minute_idx"]), 1),
        ("invalid", i_row["record_id"], int(i_row["minute_idx"]), 2),
    ]

    # Export 256-sample ECG stimulus (first 2.56 s) + bit-accurate FIR expected output for normal case
    for cname, rec_id, min_idx, _ in cases:
        start = min_idx * 6000
        d_sig = wfdb.rdrecord(str(raw_dir / rec_id), sampfrom=start, sampto=start + 256, physical=False).d_signal[:, 0]
        (in_dir / f"ecg_{cname}_256.hex").write_text("\n".join(to_hex16(v) for v in d_sig) + "\n", encoding="utf-8")

        if cname == "normal":
            # Bit-accurate 15-tap FIR with Q1.14 coeffs, arithmetic right shift by 14, saturate 16-bit
            shift_reg = np.zeros(15, dtype=np.int64)
            fir_out = []
            for s in d_sig:
                shift_reg[1:] = shift_reg[:-1]
                shift_reg[0] = int(s)
                acc = int(np.sum(shift_reg * b_q14))
                y = acc >> 14
                y = max(-32768, min(32767, y))
                fir_out.append(y)
            (exp_dir / "fir_normal_256.hex").write_text("\n".join(to_hex16(v) for v in fir_out) + "\n", encoding="utf-8")

    # Export classifier test vectors (10 normal, 10 apnea, 2 invalid)
    clf_lines = []
    for sub_df in (
        hrv_df[(hrv_df["split"] == "test") & (hrv_df["label_int"] == 0) & (hrv_df["valid_hrv_flag"] == 1)].head(10),
        hrv_df[(hrv_df["split"] == "test") & (hrv_df["label_int"] == 1) & (hrv_df["valid_hrv_flag"] == 1)].head(10),
    ):
        for _, r in sub_df.iterrows():
            x = np.array([round(r["mean_rr_ms"]), round(r["sdnn_ms"]), round(r["rmssd_ms"])], dtype=np.int64)
            x_clip = np.clip(x, p1_int, p99_int)
            score = int(np.sum(x_clip * w_q16) + b_clf_q16)
            pred = 1 if score >= 0 else 0
            clf_lines.append(f"{int(x[0]):03x}_{int(x[1]):03x}_{int(x[2]):03x}_0_{pred:01x}")

    # 2 invalid signal cases -> class_out = 2 (2'b10)
    clf_lines.append("000_000_000_1_2")
    clf_lines.append("320_032_028_1_2")
    (in_dir / "classifier_vectors.hex").write_text("\n".join(clf_lines) + "\n", encoding="utf-8")
    print(f"Exported test vectors to {in_dir} and expected outputs to {exp_dir}.")


if __name__ == "__main__":
    main()
