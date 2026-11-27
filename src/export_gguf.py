"""Print the GGUF export steps.

Requires llama.cpp's convert_hf_to_gguf.py and quantize binary on the machine.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merged-dir", type=Path, default=Path("models/merged"))
    parser.add_argument("--out-dir", type=Path, default=Path("models/gguf"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    print("Langkah export:")
    print(f"1. Pastikan model merged ada di: {args.merged_dir}")
    print("2. Convert ke GGUF f16:")
    print(f"   python convert_hf_to_gguf.py {args.merged_dir} --outfile {args.out_dir}/bakuin-f16.gguf --outtype f16")
    print("3. Quantize:")
    print(f"   ./quantize {args.out_dir}/bakuin-f16.gguf {args.out_dir}/bakuin-q4_k_m.gguf Q4_K_M")
    print("4. Buat model Ollama dari demo/Modelfile.tuned.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
