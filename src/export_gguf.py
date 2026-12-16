"""GGUF conversion, quantization, and artifact verification helper for BAKUIN (T-006).

Uses llama.cpp (convert_hf_to_gguf.py + llama-quantize) for both the G2 merged
HuggingFace safetensors model and the pinned Qwen2.5-3B-Instruct base model.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any


BASE_MODEL_ID = "Qwen/Qwen2.5-3B-Instruct"
BASE_MODEL_REVISION = "aa8e72537993ba99e69dfaafa59ed015b17504d1"
DEFAULT_MERGED_DIR = Path("models/merged")
DEFAULT_BASE_DIR = Path("models/base-hf")
DEFAULT_OUT_DIR = Path("models/gguf")
DEFAULT_MANIFEST_PATH = Path("reports/t005-final/merged/merge_manifest.json")
DEFAULT_QUANT = "Q4_K_M"
DEFAULT_OUTTYPE = "bf16"
HASH_CHUNK_SIZE = 8 * 1024 * 1024


def sha256_file(path: Path) -> str:
    """Compute the SHA-256 hex digest of a file using streaming reads."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(HASH_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def gguf_filename(variant: str, quant: str = DEFAULT_QUANT) -> str:
    """Return canonical GGUF filename, e.g. bakuin-tuned-q4_k_m.gguf."""
    return f"bakuin-{variant}-{quant.lower()}.gguf"


def verify_merged_manifest(
    merged_dir: Path,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
) -> dict[str, Any]:
    """Verify every file listed in merge_manifest.json against merged_dir."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected_files: dict[str, str] = manifest.get("files", {})
    if not expected_files:
        raise ValueError(f"Manifest tidak memiliki daftar 'files': {manifest_path}")

    missing: list[str] = []
    mismatched: list[dict[str, str]] = []
    verified: list[str] = []

    for filename, expected_hash in sorted(expected_files.items()):
        target = merged_dir / filename
        if not target.is_file():
            missing.append(filename)
            continue
        actual_hash = sha256_file(target)
        if actual_hash != expected_hash:
            mismatched.append(
                {
                    "file": filename,
                    "expected": expected_hash,
                    "actual": actual_hash,
                }
            )
        else:
            verified.append(filename)

    return {
        "ok": not missing and not mismatched,
        "manifest": str(manifest_path),
        "merged_dir": str(merged_dir),
        "total_expected": len(expected_files),
        "verified_count": len(verified),
        "missing": missing,
        "mismatched": mismatched,
    }


def build_export_commands(
    source_dir: Path,
    out_dir: Path,
    variant: str,
    llama_cpp_dir: Path | None = None,
    quant: str = DEFAULT_QUANT,
    outtype: str = DEFAULT_OUTTYPE,
    quantize_bin: Path | None = None,
) -> dict[str, list[str]]:
    """Build llama.cpp convert_hf_to_gguf.py and llama-quantize commands."""
    convert_script = (
        llama_cpp_dir / "convert_hf_to_gguf.py"
        if llama_cpp_dir is not None
        else Path("llama.cpp/convert_hf_to_gguf.py")
    )
    if quantize_bin is None:
        quantize_bin = (
            llama_cpp_dir / "build" / "bin" / "llama-quantize"
            if llama_cpp_dir is not None
            else Path("llama-quantize")
        )

    intermediate = out_dir / f"bakuin-{variant}-{outtype.lower()}.gguf"
    quantized = out_dir / gguf_filename(variant, quant)

    return {
        "convert": [
            sys.executable,
            str(convert_script),
            str(source_dir),
            "--outfile",
            str(intermediate),
            "--outtype",
            outtype,
        ],
        "quantize": [
            str(quantize_bin),
            str(intermediate),
            str(quantized),
            quant,
        ],
        "intermediate": [str(intermediate)],
        "quantized": [str(quantized)],
    }


def inspect_gguf_artifacts(
    out_dir: Path,
    quant: str = DEFAULT_QUANT,
    variants: tuple[str, ...] = ("tuned", "base"),
) -> list[dict[str, Any]]:
    """Inspect generated GGUF files and compute sizes + SHA-256 digests."""
    records: list[dict[str, Any]] = []
    for variant in variants:
        filename = gguf_filename(variant, quant)
        path = out_dir / filename
        if not path.is_file():
            records.append(
                {
                    "variant": variant,
                    "filename": filename,
                    "path": str(path),
                    "exists": False,
                    "quantization": quant,
                }
            )
            continue

        size_bytes = path.stat().st_size
        records.append(
            {
                "variant": variant,
                "filename": filename,
                "path": str(path),
                "exists": True,
                "quantization": quant,
                "size_bytes": size_bytes,
                "size_mib": round(size_bytes / (1024 * 1024), 2),
                "size_gib": round(size_bytes / (1024 * 1024 * 1024), 3),
                "sha256": sha256_file(path),
            }
        )
    return records


def format_command(cmd: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in cmd)


def print_plan(args: argparse.Namespace) -> int:
    variants = ["tuned", "base"] if args.variant == "both" else [args.variant]
    print("Langkah konversi & kuantisasi GGUF (llama.cpp — T-006):")
    print(f"- Base model referensi : {BASE_MODEL_ID} (rev {BASE_MODEL_REVISION})")
    print(f"- Kuantisasi target    : {args.quant} (intermediate: {args.outtype})")
    print(f"- Direktori output     : {args.out_dir}")
    print()

    for idx, variant in enumerate(variants, start=1):
        source_dir = args.merged_dir if variant == "tuned" else args.base_dir
        cmds = build_export_commands(
            source_dir=source_dir,
            out_dir=args.out_dir,
            variant=variant,
            llama_cpp_dir=args.llama_cpp_dir,
            quant=args.quant,
            outtype=args.outtype,
            quantize_bin=args.quantize_bin,
        )
        print(f"[{idx}] Variant: {variant} ({source_dir} -> {cmds['quantized'][0]})")
        print(f"    Convert : {format_command(cmds['convert'])}")
        print(f"    Quantize: {format_command(cmds['quantize'])}")
        print()

    print("Verifikasi pasca-unduh/konversi:")
    print(f"  python src/export_gguf.py --inspect-gguf --out-dir {args.out_dir}")
    print("Import ke Ollama (T-007):")
    print("  ollama create bakuin-base -f demo/Modelfile.base")
    print("  ollama create bakuin-tuned -f demo/Modelfile.tuned")
    return 0


def run_local_export(args: argparse.Namespace) -> int:
    if args.llama_cpp_dir is None:
        print("Error: --llama-cpp-dir wajib diisi saat menggunakan --run.", file=sys.stderr)
        return 2

    convert_script = args.llama_cpp_dir / "convert_hf_to_gguf.py"
    if not convert_script.is_file():
        print(f"Error: convert_hf_to_gguf.py tidak ditemukan di {convert_script}", file=sys.stderr)
        return 2

    args.out_dir.mkdir(parents=True, exist_ok=True)
    variants = ["tuned", "base"] if args.variant == "both" else [args.variant]

    for variant in variants:
        source_dir = args.merged_dir if variant == "tuned" else args.base_dir
        if not source_dir.is_dir():
            print(f"Error: direktori sumber tidak ditemukan: {source_dir}", file=sys.stderr)
            return 1

        cmds = build_export_commands(
            source_dir=source_dir,
            out_dir=args.out_dir,
            variant=variant,
            llama_cpp_dir=args.llama_cpp_dir,
            quant=args.quant,
            outtype=args.outtype,
            quantize_bin=args.quantize_bin,
        )
        for step in ("convert", "quantize"):
            print(f"Menjalankan ({variant}/{step}): {format_command(cmds[step])}")
            result = subprocess.run(cmds[step], check=False)
            if result.returncode != 0:
                print(f"Gagal pada tahap {variant}/{step} (exit {result.returncode})", file=sys.stderr)
                return result.returncode

        if not args.keep_intermediate:
            intermediate_path = Path(cmds["intermediate"][0])
            if intermediate_path.is_file():
                intermediate_path.unlink()

    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merged-dir", type=Path, default=DEFAULT_MERGED_DIR)
    parser.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    parser.add_argument("--llama-cpp-dir", type=Path, default=None)
    parser.add_argument("--quantize-bin", type=Path, default=None)
    parser.add_argument("--variant", choices=("tuned", "base", "both"), default="both")
    parser.add_argument("--quant", type=str, default=DEFAULT_QUANT)
    parser.add_argument("--outtype", choices=("bf16", "f16"), default=DEFAULT_OUTTYPE)
    parser.add_argument(
        "--verify-merged",
        action="store_true",
        help="Verifikasi integritas seluruh berkas di --merged-dir terhadap merge_manifest.json.",
    )
    parser.add_argument(
        "--inspect-gguf",
        action="store_true",
        help="Periksa ukuran dan SHA-256 berkas GGUF di --out-dir.",
    )
    parser.add_argument(
        "--write-manifest",
        type=Path,
        default=None,
        help="Simpan hasil --inspect-gguf ke berkas JSON.",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Jalankan convert_hf_to_gguf.py dan llama-quantize secara lokal.",
    )
    parser.add_argument(
        "--keep-intermediate",
        action="store_true",
        help="Pertahankan berkas GGUF intermediate (bf16/f16) setelah kuantisasi.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.verify_merged:
        report = verify_merged_manifest(args.merged_dir, args.manifest)
        print(json.dumps(report, indent=2))
        return 0 if report["ok"] else 1

    if args.inspect_gguf:
        variants = ("tuned", "base") if args.variant == "both" else (args.variant,)
        records = inspect_gguf_artifacts(args.out_dir, quant=args.quant, variants=variants)
        print(json.dumps(records, indent=2))
        if args.write_manifest is not None:
            args.write_manifest.parent.mkdir(parents=True, exist_ok=True)
            args.write_manifest.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
        return 0 if all(item["exists"] for item in records) else 1

    if args.run:
        return run_local_export(args)

    return print_plan(args)


if __name__ == "__main__":
    raise SystemExit(main())
