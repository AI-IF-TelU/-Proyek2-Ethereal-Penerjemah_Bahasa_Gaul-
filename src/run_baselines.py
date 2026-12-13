"""Run dictionary and/or greedy, zero-shot base-model baselines on validation only."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

if __package__:
    from .baseline_dictionary import load_lexicon, normalize_text
    from .train_qlora import (
        dataset_manifest,
        generate_predictions,
        load_config,
        load_model_and_tokenizer,
        load_pairs,
    )
else:
    from baseline_dictionary import load_lexicon, normalize_text
    from train_qlora import (
        dataset_manifest,
        generate_predictions,
        load_config,
        load_model_and_tokenizer,
        load_pairs,
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_metrics(predictions: list[dict]) -> dict:
    """Case-sensitive corpus metrics; exact match compares unmodified strings."""
    from sacrebleu.metrics import BLEU, CHRF

    if not predictions:
        raise ValueError("Validation predictions must not be empty")
    hypotheses = [row["prediction"] for row in predictions]
    references = [[row["reference"] for row in predictions]]
    bleu = BLEU(tokenize="13a", lowercase=False, smooth_method="exp")
    chrf = CHRF(char_order=6, word_order=2, beta=2)
    bleu_score = bleu.corpus_score(hypotheses, references)
    chrf_score = chrf.corpus_score(hypotheses, references)
    exact_count = sum(
        row["prediction"] == row["reference"] for row in predictions
    )
    return {
        "split": "valid",
        "num_examples": len(predictions),
        "bleu": bleu_score.score,
        "chrf_pp": chrf_score.score,
        "exact_match": exact_count / len(predictions),
        "exact_match_count": exact_count,
        "metric_definitions": {
            "bleu": {"scale": "0-100", "signature": str(bleu.get_signature())},
            "chrf_pp": {"scale": "0-100", "signature": str(chrf.get_signature())},
            "exact_match": {
                "scale": "0-1",
                "normalization": "none; case-sensitive literal string equality",
            },
        },
    }


def check_alignment(rows: list[dict], predictions: list[dict]) -> None:
    if len(rows) != len(predictions):
        raise ValueError("Prediction count does not match the validation split")
    for row, prediction in zip(rows, predictions, strict=True):
        expected = (row["id"], row["input"], row["output"])
        actual = (
            prediction.get("id"),
            prediction.get("input"),
            prediction.get("reference"),
        )
        if expected != actual or not isinstance(prediction.get("prediction"), str):
            raise ValueError(f"Invalid or misaligned prediction for {row['id']}")


def package_versions() -> dict:
    packages = (
        "torch", "transformers", "tokenizers", "peft", "accelerate",
        "bitsandbytes", "safetensors", "PyYAML", "sacrebleu",
    )
    result = {}
    for package in packages:
        try:
            result[package] = version(package)
        except PackageNotFoundError:
            result[package] = None
    return result


def source_revision() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def write_json(path: Path, value: dict) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8", newline="\n",
    )


def run_method(config: dict, config_path: Path, method: str, rows: list[dict]) -> dict:
    started_at = datetime.now(timezone.utc).isoformat()
    started = time.perf_counter()
    provenance = dataset_manifest(config)
    method_details: dict = {}
    if method == "dictionary":
        lexicon_path = Path(config["data"]["lexicon_file"])
        lexicon = load_lexicon(lexicon_path)
        predictions = [
            {
                "id": row["id"],
                "input": row["input"],
                "reference": row["output"],
                "prediction": normalize_text(row["input"], lexicon),
            }
            for row in rows
        ]
        method_details = {
            "lexicon": {
                "path": str(lexicon_path),
                "sha256": sha256_file(lexicon_path),
                "entries": len(lexicon),
            },
            "normalizer": "baseline_dictionary.normalize_text",
            "model_loaded": False,
        }
    else:
        # Importing model packages is restricted to this path; dictionary is CPU-only.
        from transformers import set_seed

        set_seed(int(config["training"]["seed"]))
        system_prompt = Path(config["prompts"]["system_file"]).read_text(encoding="utf-8").strip()
        model, tokenizer = load_model_and_tokenizer(config, for_training=False)
        predictions = generate_predictions(
            model, tokenizer, rows, system_prompt, config["generation"]
        )
        method_details = {
            "model_loaded": True,
            "adapter_loaded": False,
            "prompt_format": "system+user, zero-shot",
            "generation": {**config["generation"], "do_sample": False},
            "model_class": type(model).__name__,
            "device": str(model.device),
            "dtype": str(model.dtype),
            "model_resolved_revision": getattr(model.config, "_commit_hash", None),
            "tokenizer_resolved_revision": tokenizer.init_kwargs.get("_commit_hash"),
        }

    check_alignment(rows, predictions)
    metrics = compute_metrics(predictions)
    output_dir = Path(config["output"]["baseline_dir"]) / method
    output_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = output_dir / "predictions.jsonl"
    metrics_path = output_dir / "metrics.json"
    with predictions_path.open("w", encoding="utf-8", newline="\n") as stream:
        for prediction in predictions:
            stream.write(json.dumps(prediction, ensure_ascii=False, allow_nan=False) + "\n")
    write_json(metrics_path, metrics)
    manifest = {
        **provenance,
        "task": "T-004",
        "method": method,
        "split": "valid",
        "num_examples": len(rows),
        "started_at_utc": started_at,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": time.perf_counter() - started,
        "source_revision": source_revision(),
        "source_sha256": {
            name: sha256_file(Path(__file__).with_name(name))
            for name in ("run_baselines.py", "train_qlora.py", "baseline_dictionary.py")
        },
        "config_file": {"path": str(config_path), "sha256": sha256_file(config_path)},
        "config": config,
        "python": sys.version,
        "platform": platform.platform(),
        "package_versions": package_versions(),
        "method_details": method_details,
        "artifacts": {
            "predictions": {
                "path": str(predictions_path), "sha256": sha256_file(predictions_path)
            },
            "metrics": {"path": str(metrics_path), "sha256": sha256_file(metrics_path)},
        },
    }
    write_json(output_dir / "manifest.json", manifest)
    print(json.dumps({"method": method, "output_dir": str(output_dir), **metrics}))
    return metrics


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/qlora_qwen3b.yaml"))
    parser.add_argument("--method", choices=("dictionary", "base", "all"), default="all")
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
        valid_path = Path(config["data"]["valid_file"])
        expected_hash = config["data"].get("sha256", {}).get("valid")
        if expected_hash and sha256_file(valid_path) != expected_hash:
            raise ValueError(f"Frozen validation SHA256 mismatch: {valid_path}")
        rows = load_pairs(valid_path, expected_split="valid")
        methods = ("dictionary", "base") if args.method == "all" else (args.method,)
        for method in methods:
            run_method(config, args.config, method, rows)
    except (OSError, ValueError, RuntimeError, ImportError, KeyError, TypeError) as exc:
        parser.exit(1, f"Baseline error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
