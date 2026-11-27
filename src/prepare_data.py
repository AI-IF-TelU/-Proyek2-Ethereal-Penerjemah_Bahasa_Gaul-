"""Prepare BAKUIN dataset: raw -> interim -> processed.

Scaffold CLI. Implement extraction/cleaning in task T-002.
"""

from __future__ import annotations

import argparse
from pathlib import Path


EXPECTED_RAW = [
    "stif",
    "parallel",
    "lexicon",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--interim-dir", type=Path, default=Path("data/interim"))
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--dry-run", action="store_true", help="Only validate paths.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    missing = [name for name in EXPECTED_RAW if not (args.raw_dir / name).exists()]

    print(f"raw       : {args.raw_dir}")
    print(f"interim   : {args.interim_dir}")
    print(f"processed : {args.processed_dir}")

    if missing:
        print("Sumber belum tersedia:")
        for name in missing:
            print(f"  - {args.raw_dir / name}")
        print("Lihat data/SOURCES.md dan unduh data terlebih dahulu.")
        return 1

    if args.dry_run:
        print("Dry-run OK. Tidak ada file yang ditulis.")
        return 0

    args.interim_dir.mkdir(parents=True, exist_ok=True)
    args.processed_dir.mkdir(parents=True, exist_ok=True)
    print("Scaffold siap. Implementasi cleaning ada di task T-002.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
