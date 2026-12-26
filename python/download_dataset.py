"""Download labeled PhysioNet Apnea-ECG records (a01-a20, b01-b05, c01-c10) into dataset/raw/."""

from __future__ import annotations

import argparse
from pathlib import Path
import time
import urllib.request

BASE_URL = "https://physionet.org/files/apnea-ecg/1.0.0"
PILOT_RECORDS = ["a01", "a02", "b01", "c01"]
ALL_LABELED_RECORDS = (
    [f"a{i:02d}" for i in range(1, 21)]
    + [f"b{i:02d}" for i in range(1, 6)]
    + [f"c{i:02d}" for i in range(1, 11)]
)
EXTENSIONS = (".dat", ".hea", ".apn")


def download_file(url: str, dest: Path, retries: int = 3) -> bool:
    """Download a single file with simple retries; skip if already non-empty."""
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, retries + 1):
        try:
            urllib.request.urlretrieve(url, dest)
            if dest.exists() and dest.stat().st_size > 0:
                return True
        except Exception as exc:
            print(f"  [Attempt {attempt}/{retries}] Failed {url}: {exc}")
            time.sleep(1.5 * attempt)
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Download PhysioNet Apnea-ECG labeled records.")
    parser.add_argument("--pilot", action="store_true", help="Download only 4 pilot records (a01, a02, b01, c01).")
    args = parser.parse_args()

    raw_dir = Path(__file__).resolve().parents[1] / "dataset" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    records = PILOT_RECORDS if args.pilot else ALL_LABELED_RECORDS
    print(f"Downloading {len(records)} labeled records to {raw_dir} ...")

    failed: list[str] = []
    for rec in records:
        for ext in EXTENSIONS:
            fname = f"{rec}{ext}"
            url = f"{BASE_URL}/{fname}"
            dest = raw_dir / fname
            ok = download_file(url, dest)
            if not ok:
                failed.append(fname)
        print(f"  Completed {rec}")

    total_bytes = sum(p.stat().st_size for p in raw_dir.iterdir() if p.is_file())
    print(f"\nDone. Total files in dataset/raw: {len(list(raw_dir.iterdir()))}, Total size: {total_bytes / (1024 * 1024):.2f} MB")
    if failed:
        print(f"Failed files ({len(failed)}): {failed}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
