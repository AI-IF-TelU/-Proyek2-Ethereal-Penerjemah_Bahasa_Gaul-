"""Evaluation scaffold for base vs fine-tuned vs dictionary outputs.

Expected CSV columns are documented in docs/evaluation.md. Implement metrics
in task T-006.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("reports/evaluation_report.md"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.predictions.exists():
        print(f"File prediksi tidak ditemukan: {args.predictions}")
        print("Buat prediksi base dan tuned terlebih dahulu.")
        return 1

    print(f"Prediksi: {args.predictions}")
    print(f"Output  : {args.output}")
    print("Scaffold siap. Implementasi metrik ada di task T-006.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
