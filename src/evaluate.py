"""Generate or import aligned predictions and evaluate frozen validation/test splits."""

from __future__ import annotations

import argparse
import csv
import gc
import hashlib
import importlib.metadata
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

if __package__:
    from .baseline_dictionary import load_lexicon, normalize_text
    from .train_qlora import TrainingError, generate_predictions, load_config, load_model_and_tokenizer
else:
    from baseline_dictionary import load_lexicon, normalize_text
    from train_qlora import TrainingError, generate_predictions, load_config, load_model_and_tokenizer

SPLITS = ("valid", "test_indomain", "test_ood")
METHODS = {"dictionary": "dictionary_output", "base": "base_output", "tuned": "tuned_output"}
PREDICTION_FIELDS = ["id", "input", "reference", "base_output", "tuned_output", "dictionary_output", "correct_base", "correct_tuned", "notes", "split", "domain"]
REVIEW_FIELDS = ["id", "input", "reference", "tuned_output", "error_codes", "notes"]
ERRORS = {"E1": "Slang unchanged", "E2": "Meaning shift", "E3": "Overformal", "E4": "Entity changed", "E5": "Code-switching", "E6": "Ambiguity", "E7": "Grammar", "E8": "Hallucination", "OK": "No error identified"}


class EvaluationError(ValueError):
    """Invalid evaluation inputs or provenance."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def file_identity(path: Path) -> dict:
    return {"path": str(path), "sha256": sha256(path)}


def load_split(path: Path, split: str) -> list[dict]:
    if split not in SPLITS:
        raise EvaluationError(f"Unsupported evaluation split: {split}")
    rows, seen = [], set()
    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise EvaluationError(f"Invalid JSON at {path}:{number}") from exc
            if not isinstance(row, dict) or any(not isinstance(row.get(key), str) or not row[key].strip() for key in ("id", "input", "output", "domain")):
                raise EvaluationError(f"Missing nonempty row fields at {path}:{number}")
            if row.get("split") != split:
                raise EvaluationError(f"Wrong split at {path}:{number}: expected {split}")
            if row["id"] in seen:
                raise EvaluationError(f"Duplicate dataset ID: {row['id']}")
            seen.add(row["id"])
            rows.append(row)
    if not rows:
        raise EvaluationError("Evaluation split is empty.")
    return rows


def read_csv(path: Path, required: list[str]) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)) or not set(required) <= set(fields):
            raise EvaluationError(f"{path}: missing or duplicate CSV columns; required {required}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise EvaluationError(f"{path}: malformed CSV row width")
    return rows


def align_predictions(path: Path, dataset: list[dict], split: str) -> list[dict]:
    imported = read_csv(path, PREDICTION_FIELDS)
    indexed = {}
    for row in imported:
        if row["id"] in indexed:
            raise EvaluationError(f"Duplicate prediction ID: {row['id']}")
        indexed[row["id"]] = row
    if set(indexed) != {row["id"] for row in dataset}:
        raise EvaluationError("Prediction IDs do not exactly match the configured frozen split (missing/unknown IDs).")
    result = []
    for source in dataset:
        row = indexed[source["id"]]
        expected = {"input": source["input"], "reference": source["output"], "split": split, "domain": source["domain"]}
        for key, value in expected.items():
            if row[key] != value:
                raise EvaluationError(f"Prediction {source['id']} has mismatched {key}.")
        result.append({**row, "correct_base": "", "correct_tuned": "", "notes": ""})
    return result


def apply_annotations(predictions: list[dict], path: Path | None) -> tuple[list[dict], dict]:
    indexed = {row["id"]: row for row in predictions}
    annotations = {}
    if path is not None:
        for row in read_csv(path, REVIEW_FIELDS):
            identifier = row["id"]
            if identifier in annotations or identifier not in indexed:
                raise EvaluationError(f"Duplicate or unknown annotation ID: {identifier}")
            original = indexed[identifier]
            for key in ("input", "reference", "tuned_output"):
                if row[key] != original[key]:
                    raise EvaluationError(f"Annotation {identifier} has mismatched {key}.")
            codes = [code.strip() for code in row["error_codes"].split(";") if code.strip()]
            if len(codes) != len(set(codes)) or any(code not in ERRORS for code in codes) or ("OK" in codes and len(codes) != 1):
                raise EvaluationError(f"Invalid error codes for {identifier}; use E1..E8 or exclusive OK, separated by semicolons.")
            for key in ("correct_base", "correct_tuned"):
                value = row.get(key, "")
                if value not in ("", "0", "1"):
                    raise EvaluationError(f"{key} for {identifier} must be blank, 0, or 1.")
                original[key] = value
            original["notes"] = row["notes"]
            annotations[identifier] = {**row, "error_codes": ";".join(codes)}
    worksheet, counts = [], Counter()
    reviewed = 0
    for row in predictions:
        annotation = annotations.get(row["id"], {})
        codes = annotation.get("error_codes", "")
        if codes:
            reviewed += 1
            counts.update(codes.split(";"))
        worksheet.append({**{key: row[key] for key in REVIEW_FIELDS if key not in ("error_codes", "notes")}, "error_codes": codes, "notes": annotation.get("notes", "")})
    return worksheet, {"reviewed": reviewed, "pending": len(predictions) - reviewed, "taxonomy_counts": {key: counts[key] for key in ERRORS}}


def validate_adapter(adapter: Path, config: dict) -> dict:
    configuration = adapter / "adapter_config.json"
    metadata = json.loads(configuration.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict) or not isinstance(metadata.get("base_model_name_or_path"), str):
        raise EvaluationError("Adapter configuration must declare a base_model_name_or_path string.")
    actual, expected = metadata.get("base_model_name_or_path"), config["model_name_or_path"]
    if actual != expected and not (actual and Path(actual).exists() and Path(expected).exists() and Path(actual).resolve() == Path(expected).resolve()):
        raise EvaluationError(f"Adapter base identity {actual!r} does not match {expected!r}.")
    if metadata.get("revision") and metadata["revision"] != config.get("model_revision", "main"):
        raise EvaluationError("Adapter base revision does not match configured model revision.")
    weights = [path for name in ("adapter_model.safetensors", "adapter_model.bin") if (path := adapter / name).is_file() and path.stat().st_size]
    if not weights:
        raise EvaluationError(f"No nonempty adapter weights found in {adapter}.")
    return {"configuration": file_identity(configuration), "weights": [file_identity(path) for path in weights], "base_model_name_or_path": actual, "revision": metadata.get("revision")}


def validate_output(output: Path, inputs: list[Path], adapter: Path, config: dict) -> None:
    destination = output.resolve()
    protected = [Path("data").resolve(), Path("prompts").resolve(), adapter.resolve(), Path(config["model_name_or_path"]).resolve()]
    protected.extend(path.resolve() for path in inputs)
    for path in protected:
        if destination == path or path in destination.parents or destination in path.parents:
            raise EvaluationError(f"Output directory overlaps protected input: {path}")
    for name in ("predictions.csv", "metrics.json", "manifest.json", "evaluation_report.md", "error_analysis.csv"):
        if (output / name).exists():
            raise EvaluationError(f"Refusing to overwrite existing evaluation artifact: {output / name}")


def generate_all(config: dict, rows: list[dict], prompt: str, adapter: Path, lexicon: dict) -> tuple[list[dict], dict]:
    from peft import PeftModel
    from transformers import set_seed

    set_seed(config["training"].get("seed", 42))

    model, tokenizer = load_model_and_tokenizer(config, for_training=False)
    resolved = getattr(model.config, "_commit_hash", None)
    base = generate_predictions(model, tokenizer, rows, prompt, config["generation"])
    model = PeftModel.from_pretrained(model, str(adapter), is_trainable=False)
    tuned = generate_predictions(model, tokenizer, rows, prompt, config["generation"])
    predictions = []
    for row, before, after in zip(rows, base, tuned, strict=True):
        if before["id"] != row["id"] or after["id"] != row["id"]:
            raise EvaluationError("Generation returned misaligned IDs.")
        predictions.append({"id": row["id"], "input": row["input"], "reference": row["output"], "base_output": before["prediction"], "tuned_output": after["prediction"], "dictionary_output": normalize_text(row["input"], lexicon), "correct_base": "", "correct_tuned": "", "notes": "", "split": row["split"], "domain": row["domain"]})
    del model, tokenizer
    gc.collect()
    import torch
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return predictions, {"resolved_revision": resolved}


def make_scorer(settings: dict) -> tuple[Any, dict]:
    from bert_score import BERTScorer

    model = settings.get("bertscore_model", "bert-base-multilingual-cased")
    layers = settings.get("bertscore_num_layers", 9)
    batch = settings.get("bertscore_batch_size", 8)
    for name, value in (("bertscore_num_layers", layers), ("bertscore_batch_size", batch)):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise EvaluationError(f"evaluation.{name} must be a positive integer.")
    scorer = BERTScorer(model_type=model, num_layers=layers, batch_size=batch, device=settings.get("bertscore_device", "cpu"), lang="id", idf=False, rescale_with_baseline=False)
    provenance = {"model_name_or_path": model, "num_layers": layers, "batch_size": batch, "device": str(scorer.device), "lang": "id", "idf": False, "rescale_with_baseline": False, "hash": scorer.hash, "resolved_revision": getattr(scorer._model.config, "_commit_hash", None)}
    local = Path(model)
    if local.is_dir():
        provenance["local_files"] = [file_identity(path) for path in sorted(local.rglob("*")) if path.is_file()]
    return scorer, provenance


def score_predictions(predictions: list[dict], scorer: Any) -> dict:
    from sacrebleu.metrics import BLEU, CHRF

    if not predictions:
        raise EvaluationError("Cannot score an empty prediction corpus.")
    references = [row["reference"] for row in predictions]
    if any(not isinstance(value, str) or not value.strip() for value in references):
        raise EvaluationError("Metric references must be nonempty strings.")
    bleu, chrf = BLEU(tokenize="13a"), CHRF(word_order=2)
    methods = {}
    for method, column in METHODS.items():
        candidates = [row[column] for row in predictions]
        if any(not isinstance(value, str) for value in candidates):
            raise EvaluationError("Metric candidates must be strings (empty output is permitted).")
        precision, recall, f1 = scorer.score(candidates, references)
        values = {"bleu": float(bleu.corpus_score(candidates, [references]).score), "chrf_pp": float(chrf.corpus_score(candidates, [references]).score), "exact_match": sum(candidate == reference for candidate, reference in zip(candidates, references, strict=True)) / len(references), "bertscore_precision": float(precision.mean().item()), "bertscore_recall": float(recall.mean().item()), "bertscore_f1": float(f1.mean().item())}
        if not all(math.isfinite(value) for value in values.values()):
            raise EvaluationError(f"Nonfinite metrics for {method}; evaluation cannot be published.")
        methods[method] = values
    return {"count": len(predictions), "methods": methods}


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def evaluation_report(metrics: dict, review: dict) -> str:
    lines = [f"# Evaluation: {metrics['split']}", "", f"Examples: {metrics['count']}", "", "| Method | BLEU | chrF++ | BERTScore P | BERTScore R | BERTScore F1 | Exact match |", "|---|---:|---:|---:|---:|---:|---:|"]
    for method, values in metrics["methods"].items():
        lines.append("| " + method + " | " + " | ".join(f"{values[key]:.6f}" for key in ("bleu", "chrf_pp", "bertscore_precision", "bertscore_recall", "bertscore_f1", "exact_match")) + " |")
    lines += ["", "BLEU/chrF++ use 0–100; BERTScore and exact match use 0–1 (BERTScore can be negative).", "", "## Human review", "", f"Reviewed: {review['reviewed']}; pending: {review['pending']}.", "Review pending; no automatic semantic labels are assigned." if review["pending"] else "All examples have explicit human error codes.", "", "| Code | Definition | Reviewed occurrences |", "|---|---|---:|"]
    lines += [f"| {code} | {meaning} | {review['taxonomy_counts'][code]} |" for code, meaning in ERRORS.items()]
    lines += ["", "Validation review may inform v2 rationale. Test results must not select or tune models.", ""]
    return "\n".join(lines)


def evaluate(config: dict, split: str, adapter: Path, output: Path, *, predictions_file: Path | None = None, annotations_file: Path | None = None, dry_run: bool = False) -> dict:
    if split not in SPLITS:
        raise EvaluationError(f"Unsupported evaluation split: {split}")
    settings = config.get("evaluation", {})
    if not isinstance(settings, dict):
        raise EvaluationError("evaluation must be a mapping.")
    source = Path(config["data"][f"{split}_file"])
    prompt_file = Path(config["prompts"]["system_file"])
    lexicon_file = Path(config["data"]["lexicon_file"])
    inputs = [source, prompt_file, lexicon_file]
    inputs += [path for path in (predictions_file, annotations_file) if path is not None]
    validate_output(output, inputs, adapter, config)
    rows = load_split(source, split)
    identity = file_identity(source)
    expected = settings.get("sha256", {}).get(split, config["data"].get("sha256", {}).get(split))
    if not isinstance(expected, str) or len(expected) != 64 or identity["sha256"] != expected.lower():
        raise EvaluationError(f"SHA256 mismatch or missing configured frozen hash for {split}.")
    prompt = prompt_file.read_text(encoding="utf-8").strip()
    if not prompt:
        raise EvaluationError("System prompt is empty.")
    lexicon = load_lexicon(lexicon_file)
    adapter_identity = validate_adapter(adapter, config)
    predictions = align_predictions(predictions_file, rows, split) if predictions_file else None
    if predictions is not None:
        worksheet, review = apply_annotations(predictions, annotations_file)
    elif annotations_file is not None:
        # Identity checks that depend on generated output are completed after generation.
        read_csv(annotations_file, REVIEW_FIELDS)
    if dry_run:
        return {"split": split, "count": len(rows), "dry_run": True, "evaluation_file": identity}
    generation_provenance = {"resolved_revision": None}
    if predictions is None:
        predictions, generation_provenance = generate_all(config, rows, prompt, adapter, lexicon)
        worksheet, review = apply_annotations(predictions, annotations_file)
    scorer, scorer_provenance = make_scorer(settings)
    metrics = {"split": split, **score_predictions(predictions, scorer)}
    domains = sorted({row["domain"] for row in predictions})
    metrics["domains"] = {domain: score_predictions([row for row in predictions if row["domain"] == domain], scorer) for domain in domains}
    packages = {}
    for name in ("torch", "transformers", "peft", "sacrebleu", "bert-score", "tokenizers", "PyYAML"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    manifest = {
        "dataset_version": config["dataset_version"],
        "split": split,
        "count": len(rows),
        "evaluation_file": identity,
        "system_prompt": file_identity(prompt_file),
        "lexicon": file_identity(lexicon_file),
        "model_name_or_path": config["model_name_or_path"],
        "model_revision": config.get("model_revision", "main"),
        "model_execution": generation_provenance,
        "adapter_dir": str(adapter),
        "adapter": adapter_identity,
        "generation": {
            "do_sample": False,
            "num_beams": 1,
            "max_new_tokens": config["generation"]["max_new_tokens"],
            "prompt_mode": "zero-shot",
            "seed": config["training"].get("seed", 42),
        },
        "runtime": config["runtime"],
        "quantization": config["quantization"],
        "prediction_origin": "imported" if predictions_file else "generated",
        "imported_predictions": file_identity(predictions_file) if predictions_file else None,
        "annotations": file_identity(annotations_file) if annotations_file else None,
        "human_review": review,
        "packages": packages,
        "metric_definitions": {
            "bleu": "sacrebleu corpus BLEU, tokenize=13a, case-sensitive, smooth_method=exp, effective_order=False; 0–100",
            "chrf_pp": "sacrebleu corpus CHRF, char_order=6, word_order=2, beta=2, whitespace=False; 0–100",
            "exact_match": "case-sensitive literal prediction == reference, fraction",
            "bertscore": scorer_provenance,
        },
    }
    manifest["adapter_hashes"] = {Path(item["path"]).name: item["sha256"] for item in [adapter_identity["configuration"], *adapter_identity["weights"]]}
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "predictions.csv", PREDICTION_FIELDS, predictions)
    write_csv(output / "error_analysis.csv", REVIEW_FIELDS, worksheet)
    write_json(output / "metrics.json", metrics)
    manifest["artifacts"] = {name: file_identity(output / name) for name in ("predictions.csv", "metrics.json", "error_analysis.csv")}
    write_json(output / "manifest.json", manifest)
    (output / "evaluation_report.md").write_text(evaluation_report(metrics, review), encoding="utf-8", newline="\n")
    return metrics


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/qlora_qwen3b.yaml"))
    parser.add_argument("--split", choices=SPLITS, default="valid")
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--predictions", type=Path)
    parser.add_argument("--annotations", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = load_config(args.config)
        result = evaluate(config, args.split, args.adapter or Path(config["output"]["adapter_dir"]), args.output_dir or Path("reports/t005") / args.split, predictions_file=args.predictions, annotations_file=args.annotations, dry_run=args.dry_run)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
        return 0
    except (EvaluationError, TrainingError, OSError, ImportError, KeyError, json.JSONDecodeError) as exc:
        print(f"Evaluation failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
