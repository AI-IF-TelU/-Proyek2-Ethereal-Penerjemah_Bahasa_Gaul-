"""QLoRA training scaffold.

The full training loop is implemented in task T-004. This CLI validates the
config and fails clearly if the training dependencies are not installed.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate config and environment without training.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.config.exists():
        print(f"Config tidak ditemukan: {args.config}")
        return 1

    print(f"Config: {args.config}")
    print(args.config.read_text(encoding="utf-8"))

    if args.dry_run:
        print("Dry-run OK.")
        return 0

    try:
        import torch  # noqa: F401
        import transformers  # noqa: F401
        import peft  # noqa: F401
        import trl  # noqa: F401
    except ImportError as exc:
        print(f"Dependency belum terpasang: {exc}")
        print("Jalankan: pip install -r requirements.txt")
        return 2

    print("Scaffold siap. Implementasi training ada di task T-004.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
