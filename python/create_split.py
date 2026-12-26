"""Create a deterministic, strict patient/record-wise train/val/test split."""

from __future__ import annotations

import json
from pathlib import Path
import random
import pandas as pd

SEED = 42


def split_group(records: list[str], rng: random.Random) -> tuple[list[str], list[str], list[str]]:
    """Split a group of record IDs into ~70% train, ~15% val, ~15% test."""
    items = list(records)
    rng.shuffle(items)
    n = len(items)
    n_val = max(1, round(0.15 * n))
    n_test = max(1, round(0.15 * n))
    n_train = n - n_val - n_test
    return items[:n_train], items[n_train : n_train + n_val], items[n_train + n_val :]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    proc_dir = root / "dataset" / "processed"
    raw_dir = root / "dataset" / "raw"

    win_df = pd.read_csv(proc_dir / "window_index.csv")
    all_raw = sorted(p.stem for p in raw_dir.glob("*.hea"))

    rng = random.Random(SEED)
    groups = {
        "a": [r for r in all_raw if r.startswith("a")],
        "b": [r for r in all_raw if r.startswith("b")],
        "c": [r for r in all_raw if r.startswith("c")],
    }

    train_recs, val_recs, test_recs = [], [], []
    for g_recs in groups.values():
        if not g_recs:
            continue
        tr, va, te = split_group(g_recs, rng)
        train_recs.extend(tr)
        val_recs.extend(va)
        test_recs.extend(te)

    train_recs.sort()
    val_recs.sort()
    test_recs.sort()

    # Automated leakage & completeness assertions
    assert set(train_recs).isdisjoint(set(val_recs)), "Train/Val overlap!"
    assert set(train_recs).isdisjoint(set(test_recs)), "Train/Test overlap!"
    assert set(val_recs).isdisjoint(set(test_recs)), "Val/Test overlap!"
    assert set(train_recs) | set(val_recs) | set(test_recs) == set(all_raw), "Missing records in split!"

    def stats_for(recs: list[str]) -> dict:
        sub = win_df[win_df["record_id"].isin(recs)]
        total = len(sub)
        a_cnt = int((sub["label_int"] == 1).sum())
        n_cnt = int((sub["label_int"] == 0).sum())
        return {
            "records": recs,
            "num_records": len(recs),
            "total_windows": total,
            "N_count": n_cnt,
            "A_count": a_cnt,
            "apnea_pct": round(100.0 * a_cnt / total, 2) if total else 0.0,
        }

    manifest = {
        "seed": SEED,
        "split_rule": "Stratified by record group (a/b/c), ~70% train / ~15% val / ~15% test, strict record-wise",
        "splits": {
            "train": stats_for(train_recs),
            "val": stats_for(val_recs),
            "test": stats_for(test_recs),
        },
    }

    out_path = proc_dir / "split_manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Saved {out_path}")
    for name, s in manifest["splits"].items():
        print(f"  {name:5s}: {s['num_records']} records, {s['total_windows']} windows (N={s['N_count']}, A={s['A_count']}, {s['apnea_pct']}% A)")
    print("Leakage assertions passed: zero record overlap across train/val/test.")


if __name__ == "__main__":
    main()
