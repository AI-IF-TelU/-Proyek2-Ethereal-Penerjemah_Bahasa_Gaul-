"""Train an assistant-only LoRA adapter on the frozen train/validation splits."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class TrainingError(ValueError):
    """An actionable configuration, data, or runtime prerequisite failure."""


def _positive(value: Any, name: str, *, integer: bool = False) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TrainingError(f"{name} must be a positive {'integer' if integer else 'number'}.")
    if not math.isfinite(value) or value <= 0 or (integer and not isinstance(value, int)):
        raise TrainingError(f"{name} must be a positive {'integer' if integer else 'number'}.")


def load_config(path: Path) -> dict:
    """Read YAML; relative paths deliberately resolve from the working directory."""
    try:
        import yaml
    except ImportError as exc:
        raise TrainingError("Install PyYAML (configs/requirements-training.txt).") from exc
    try:
        with Path(path).open(encoding="utf-8") as handle:
            config = yaml.safe_load(handle)
    except yaml.YAMLError as exc:
        raise TrainingError(f"Invalid YAML in {path}: {exc}") from exc
    if not isinstance(config, dict):
        raise TrainingError("Config must be a YAML mapping.")
    for name in ("dataset_version", "model_name_or_path"):
        if not isinstance(config.get(name), str) or not config[name].strip():
            raise TrainingError(f"Missing nonempty config field: {name}.")
    for section in ("runtime", "quantization", "lora", "training", "data", "prompts", "generation", "output"):
        if not isinstance(config.get(section), dict):
            raise TrainingError(f"Config section {section} must be a mapping.")
    for section, keys in {
        "data": ("train_file", "valid_file"),
        "prompts": ("system_file",),
        "output": ("adapter_dir", "run_dir", "baseline_dir", "training_report"),
    }.items():
        for key in keys:
            if not isinstance(config[section].get(key), str) or not config[section][key].strip():
                raise TrainingError(f"Missing nonempty config field: {section}.{key}.")
    if config["runtime"].get("device", "auto") not in {"auto", "cpu", "cuda"}:
        raise TrainingError("runtime.device must be auto, cpu, or cuda.")
    quant = config["quantization"]
    for key in ("load_in_4bit", "bnb_4bit_use_double_quant"):
        if key in quant and not isinstance(quant[key], bool):
            raise TrainingError(f"quantization.{key} must be a boolean.")
    if "load_in_4bit" not in quant:
        raise TrainingError("quantization.load_in_4bit must be configured explicitly.")
    if quant.get("bnb_4bit_compute_dtype", "auto") not in {"auto", "float16", "bfloat16", "float32"}:
        raise TrainingError("Unsupported quantization.bnb_4bit_compute_dtype.")
    if quant.get("bnb_4bit_quant_type", "nf4") not in {"nf4", "fp4"}:
        raise TrainingError("quantization.bnb_4bit_quant_type must be nf4 or fp4.")
    lora = config["lora"]
    for key in ("r", "alpha"):
        _positive(lora.get(key), f"lora.{key}", integer=True)
    dropout = lora.get("dropout")
    if isinstance(dropout, bool) or not isinstance(dropout, (int, float)) or not 0 <= dropout < 1:
        raise TrainingError("lora.dropout must be in [0, 1).")
    targets = lora.get("target_modules")
    if not isinstance(targets, list) or not targets or not all(isinstance(t, str) and t for t in targets):
        raise TrainingError("lora.target_modules must be a nonempty list of module names.")
    training = config["training"]
    for key in ("learning_rate", "num_train_epochs"):
        _positive(training.get(key), f"training.{key}")
    for key in ("per_device_train_batch_size", "gradient_accumulation_steps", "max_seq_length", "logging_steps"):
        _positive(training.get(key), f"training.{key}", integer=True)
    for key, default in (("per_device_eval_batch_size", 1), ("save_total_limit", 2)):
        _positive(training.get(key, default), f"training.{key}", integer=True)
    max_steps = training.get("max_steps", -1)
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or (max_steps != -1 and max_steps <= 0):
        raise TrainingError("training.max_steps must be -1 or a positive integer.")
    seed = training.get("seed", 42)
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise TrainingError("training.seed must be a nonnegative integer.")
    for key in ("gradient_checkpointing", "load_best_model_at_end"):
        if key in training and not isinstance(training[key], bool):
            raise TrainingError(f"training.{key} must be a boolean.")
    if not training.get("load_best_model_at_end", True):
        raise TrainingError("T-004 requires training.load_best_model_at_end: true.")
    evaluation = training.get("eval_strategy", "steps")
    saving = training.get("save_strategy", "steps")
    if evaluation not in {"steps", "epoch"} or saving != evaluation:
        raise TrainingError("Evaluation and saving must use the same steps/epoch strategy for best validation loss.")
    if evaluation == "steps":
        for key in ("eval_steps", "save_steps"):
            _positive(training.get(key), f"training.{key}", integer=True)
        if training["save_steps"] % training["eval_steps"]:
            raise TrainingError("training.save_steps must be a multiple of training.eval_steps.")
    warmup = training.get("warmup_ratio", 0.03)
    if isinstance(warmup, bool) or not isinstance(warmup, (int, float)) or not 0 <= warmup <= 1:
        raise TrainingError("training.warmup_ratio must be in [0, 1].")
    _positive(config["generation"].get("max_new_tokens"), "generation.max_new_tokens", integer=True)
    hashes = config["data"].get("sha256", {})
    if not isinstance(hashes, dict):
        raise TrainingError("data.sha256 must be a mapping of train/valid hashes.")
    for key, value in hashes.items():
        if key not in {"train", "valid"} or not isinstance(value, str) or len(value) != 64:
            raise TrainingError("data.sha256 accepts only train/valid SHA256 hex digests.")
        try:
            int(value, 16)
        except ValueError as exc:
            raise TrainingError(f"Invalid SHA256 for {key}.") from exc
    _validate_output_paths(config)
    return config


def _validate_output_paths(config: dict) -> None:
    protected = [Path("data/processed").resolve(), Path("prompts").resolve()]
    inputs = [Path(config["data"][f"{split}_file"]).resolve() for split in ("train", "valid")]
    inputs.append(Path(config["prompts"]["system_file"]).resolve())
    for key in ("adapter_dir", "run_dir", "baseline_dir", "training_report"):
        destination = Path(config["output"][key]).resolve()
        if any(destination == path or path in destination.parents for path in protected):
            raise TrainingError(f"output.{key} cannot write to frozen data or prompts.")
        if destination in inputs or any(destination in path.parents for path in inputs):
            raise TrainingError(f"output.{key} overlaps an input path.")
    if Path(config["output"]["adapter_dir"]).resolve() == Path(config["output"]["run_dir"]).resolve():
        raise TrainingError("output.adapter_dir and output.run_dir must be different directories.")


def load_pairs(path: Path, expected_split: str) -> list[dict]:
    """Load only labelled train/valid rows; never accept a test split."""
    if expected_split not in {"train", "valid"}:
        raise TrainingError("T-004 may load only train or valid splits, never test data.")
    rows = []
    seen = set()
    with Path(path).open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise TrainingError(f"{path}:{number}: invalid JSON: {exc.msg}.") from exc
            if not isinstance(row, dict):
                raise TrainingError(f"{path}:{number}: expected a JSON object.")
            for key in ("id", "input", "output"):
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise TrainingError(f"{path}:{number} ({row.get('id', '?')}): empty/missing {key}.")
            if row.get("split") != expected_split:
                raise TrainingError(f"{path}:{number} ({row['id']}): expected split {expected_split}, got {row.get('split')!r}.")
            if row["id"] in seen:
                raise TrainingError(f"{path}:{number}: duplicate id {row['id']}.")
            seen.add(row["id"])
            rows.append(row)
    if not rows:
        raise TrainingError(f"{path}: {expected_split} split is empty.")
    return rows


def build_messages(text: str, system_prompt: str) -> list[dict[str, str]]:
    return [{"role": "system", "content": system_prompt}, {"role": "user", "content": text}]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dataset_manifest(config: dict) -> dict:
    files = {
        split: {"path": str(config["data"][f"{split}_file"]), "sha256": _sha256(Path(config["data"][f"{split}_file"]))}
        for split in ("train", "valid")
    }
    prompt_path = Path(config["prompts"]["system_file"])
    packages = {}
    for name in ("torch", "transformers", "peft", "accelerate", "bitsandbytes", "tokenizers", "PyYAML", "matplotlib"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    return {
        "dataset_version": config["dataset_version"],
        "files": files,
        "system_prompt": {"path": str(prompt_path), "sha256": _sha256(prompt_path)},
        "seed": config["training"].get("seed", 42),
        "model_name_or_path": config["model_name_or_path"],
        "model_revision": config.get("model_revision", "main"),
        "packages": packages,
        "runtime": {"python": platform.python_version(), "platform": platform.platform(), "requested_device": config["runtime"].get("device", "auto")},
    }


def validate_inputs(config: dict) -> tuple[list[dict], list[dict], str, dict]:
    train = load_pairs(Path(config["data"]["train_file"]), "train")
    valid = load_pairs(Path(config["data"]["valid_file"]), "valid")
    overlap = {row["id"] for row in train} & {row["id"] for row in valid}
    if overlap:
        raise TrainingError(f"Train/valid IDs overlap: {', '.join(sorted(overlap)[:5])}.")
    prompt = Path(config["prompts"]["system_file"]).read_text(encoding="utf-8").strip()
    if not prompt:
        raise TrainingError("System prompt is empty.")
    manifest = dataset_manifest(config)
    for split, expected in config["data"].get("sha256", {}).items():
        if manifest["files"][split]["sha256"] != expected.lower():
            raise TrainingError(f"SHA256 mismatch for {split}: frozen input does not match config.")
    return train, valid, prompt, manifest


def _runtime_device(torch: Any, config: dict) -> tuple[str, Any]:
    requested = config["runtime"].get("device", "auto")
    device = "cuda" if requested == "auto" and torch.cuda.is_available() else requested
    if device == "auto":
        device = "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise TrainingError("runtime.device=cuda requires an available CUDA GPU.")
    if config["quantization"]["load_in_4bit"] and device != "cuda":
        raise TrainingError("4-bit QLoRA requires CUDA + bitsandbytes. Use a GPU, or disable load_in_4bit for a small CPU model.")
    dtype = torch.float32
    if device == "cuda":
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    return device, dtype


def load_model_and_tokenizer(config: dict, *, for_training: bool) -> tuple[Any, Any]:
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    except ImportError as exc:
        raise TrainingError("Model execution requires configs/requirements-training.txt: " + str(exc)) from exc
    device, dtype = _runtime_device(torch, config)
    source = config["model_name_or_path"]
    revision = config.get("model_revision", "main")
    tokenizer = AutoTokenizer.from_pretrained(source, revision=revision)
    if not tokenizer.chat_template:
        raise TrainingError("The tokenizer must supply a chat_template supporting system/user/assistant messages.")
    if tokenizer.eos_token_id is None:
        raise TrainingError("The tokenizer must define an EOS token.")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right" if for_training else "left"
    kwargs: dict[str, Any] = {"revision": revision, "dtype": dtype}
    quant = config["quantization"]
    if quant["load_in_4bit"]:
        try:
            import bitsandbytes  # noqa: F401
        except ImportError as exc:
            raise TrainingError("4-bit QLoRA requires bitsandbytes; install configs/requirements-training.txt.") from exc
        compute = quant.get("bnb_4bit_compute_dtype", "auto")
        compute_dtype = dtype if compute == "auto" else getattr(torch, compute)
        if compute_dtype == torch.bfloat16 and not torch.cuda.is_bf16_supported():
            raise TrainingError("Requested bfloat16 compute is unsupported on this GPU; use auto or float16.")
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type=quant.get("bnb_4bit_quant_type", "nf4"),
            bnb_4bit_compute_dtype=compute_dtype,
            bnb_4bit_use_double_quant=quant.get("bnb_4bit_use_double_quant", True),
        )
        kwargs["device_map"] = {"": torch.cuda.current_device()}
    model = AutoModelForCausalLM.from_pretrained(source, **kwargs)
    if not quant["load_in_4bit"]:
        model.to(device)
    model.config.pad_token_id = tokenizer.pad_token_id
    model.config.bos_token_id = tokenizer.bos_token_id
    model.config.eos_token_id = tokenizer.eos_token_id
    model.generation_config.bos_token_id = tokenizer.bos_token_id
    model.generation_config.pad_token_id = tokenizer.pad_token_id
    model.generation_config.eos_token_id = tokenizer.eos_token_id
    if for_training:
        try:
            from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        except ImportError as exc:
            raise TrainingError("LoRA training requires peft; install configs/requirements-training.txt.") from exc
        checkpointing = config["training"].get("gradient_checkpointing", True)
        if quant["load_in_4bit"]:
            model = prepare_model_for_kbit_training(
                model, use_gradient_checkpointing=checkpointing,
                gradient_checkpointing_kwargs={"use_reentrant": False},
            )
        lora = config["lora"]
        model = get_peft_model(model, LoraConfig(
            r=lora["r"], lora_alpha=lora["alpha"], lora_dropout=lora["dropout"],
            target_modules=lora["target_modules"], bias="none", task_type="CAUSAL_LM",
        ))
        model.config.use_cache = False
        model.train()
    else:
        model.eval()
    return model, tokenizer


def encode_training_example(row: dict, tokenizer: Any, system_prompt: str, max_seq_length: int) -> dict:
    """Mask the entire chat prefix, preserving target EOS independently of padding."""
    identifier = row.get("id", "?")
    output = row.get("output")
    if not isinstance(output, str) or not output.strip():
        raise TrainingError(f"{identifier}: no assistant target text.")
    content_ids = tokenizer.encode(output, add_special_tokens=False)
    if not content_ids or all(token in tokenizer.all_special_ids for token in content_ids):
        raise TrainingError(f"{identifier}: no assistant content tokens.")
    messages = build_messages(row["input"], system_prompt)
    prefix = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
    full = tokenizer.apply_chat_template(
        messages + [{"role": "assistant", "content": output}], tokenize=True, add_generation_prompt=False,
    )
    if full[:len(prefix)] != prefix:
        raise TrainingError(f"{identifier}: chat template does not preserve the generation prefix; cannot safely mask assistant tokens.")
    target = full[len(prefix):]
    if not target:
        raise TrainingError(f"{identifier}: chat template produced no assistant target tokens.")
    eos = tokenizer.eos_token_id
    if eos is None:
        raise TrainingError(f"{identifier}: tokenizer lacks EOS.")
    # Chat templates such as Qwen append a newline after EOS; it is not assistant content.
    if eos in target:
        target = target[:len(target) - target[::-1].index(eos)]
    else:
        target = target + [eos]
    if not any(token not in tokenizer.all_special_ids for token in target):
        raise TrainingError(f"{identifier}: no assistant content tokens in rendered chat.")
    input_ids = prefix + target
    if len(input_ids) > max_seq_length:
        raise TrainingError(f"{identifier}: sequence has {len(input_ids)} tokens, exceeding max_seq_length={max_seq_length}; truncation is disabled to preserve the assistant target.")
    return {"input_ids": input_ids, "attention_mask": [1] * len(input_ids), "labels": [-100] * len(prefix) + target}


class AssistantOnlyCollator:
    def __init__(self, tokenizer: Any):
        self.tokenizer = tokenizer

    def __call__(self, features: list[dict]) -> dict:
        import torch

        width = max(len(feature["input_ids"]) for feature in features)
        result = {"input_ids": [], "attention_mask": [], "labels": []}
        for feature in features:
            padding = width - len(feature["input_ids"])
            result["input_ids"].append(feature["input_ids"] + [self.tokenizer.pad_token_id] * padding)
            result["attention_mask"].append(feature["attention_mask"] + [0] * padding)
            result["labels"].append(feature["labels"] + [-100] * padding)
        return {key: torch.tensor(value, dtype=torch.long) for key, value in result.items()}


def generate_predictions(model: Any, tokenizer: Any, rows: list[dict], system_prompt: str, generation: dict) -> list[dict]:
    import torch
    from transformers import GenerationConfig

    limit = generation.get("max_new_tokens")
    _positive(limit, "generation.max_new_tokens", integer=True)
    generation_config = GenerationConfig(
        do_sample=False, max_new_tokens=limit,
        eos_token_id=tokenizer.eos_token_id, pad_token_id=tokenizer.pad_token_id,
    )
    was_training = model.training
    old_cache = model.config.use_cache
    predictions = []
    try:
        model.eval()
        model.config.use_cache = True
        with torch.inference_mode():
            for row in rows:
                prompt = tokenizer.apply_chat_template(build_messages(row["input"], system_prompt), tokenize=False, add_generation_prompt=True)
                encoded = tokenizer(prompt, add_special_tokens=False, return_tensors="pt", return_token_type_ids=False)
                encoded = {key: value.to(model.device) for key, value in encoded.items()}
                generated = model.generate(
                    **encoded, generation_config=generation_config, use_model_defaults=False,
                )
                text = tokenizer.decode(generated[0, encoded["input_ids"].shape[1]:], skip_special_tokens=True).strip()
                predictions.append({"id": row["id"], "input": row["input"], "reference": row["output"], "prediction": text})
    finally:
        model.config.use_cache = old_cache
        model.train(was_training)
    return predictions


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def _plot_loss(history: list[dict], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    figure, axis = plt.subplots()
    for key, label in (("loss", "Train (logged batches)"), ("eval_loss", "Validation"), ("initial_loss", "Validation before training")):
        points = [(entry["step"], entry[key]) for entry in history if key in entry]
        if points:
            axis.plot([p[0] for p in points], [p[1] for p in points], marker="o", label=label)
    axis.set(xlabel="Optimizer step", ylabel="Assistant-token causal loss", title="BAKUIN training and validation loss")
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def _write_training_report(config: dict, metrics: dict, manifest: dict) -> None:
    path = Path(config["output"]["training_report"])
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# T-004: hasil training yang dijalankan",
        "",
        f"- Model: `{config['model_name_or_path']}`",
        f"- Revisi model: `{manifest['resolved_model_revision']}`",
        f"- Dataset: `{config['dataset_version']}`",
        f"- Perangkat: `{manifest['runtime']['device']}`; dtype: `{manifest['runtime']['dtype']}`",
        f"- Seed: `{manifest['seed']}`; optimizer steps: `{manifest['global_step']}`",
        f"- Checkpoint terpilih: `{manifest['best_model_checkpoint']}`",
        f"- Adapter: `{config['output']['adapter_dir']}`",
        "",
        "| Pengukuran | Loss |",
        "|---|---:|",
        f"| Valid sebelum training | {metrics['initial']['initial_loss']:.6f} |",
        f"| Train (rata-rata yang dilaporkan Trainer) | {metrics['train']['train_loss']:.6f} |",
        f"| Valid setelah checkpoint terbaik dimuat | {metrics['validation']['eval_loss']:.6f} |",
        "",
        "## Baseline pada valid",
        "",
        "| Metode | Contoh | BLEU | chrF++ | Exact match |",
        "|---|---:|---:|---:|---:|",
    ]
    for method in ("dictionary", "base"):
        baseline_dir = Path(config["output"]["baseline_dir"]) / method
        baseline_path = baseline_dir / "metrics.json"
        baseline_manifest_path = baseline_dir / "manifest.json"
        if baseline_path.is_file() and baseline_manifest_path.is_file():
            provenance = json.loads(baseline_manifest_path.read_text(encoding="utf-8"))
            comparable = (
                provenance.get("files", {}).get("valid", {}).get("sha256") == manifest["files"]["valid"]["sha256"]
                and provenance.get("system_prompt", {}).get("sha256") == manifest["system_prompt"]["sha256"]
            )
            if method == "base":
                comparable = comparable and (
                    provenance.get("model_name_or_path") == config["model_name_or_path"]
                    and provenance.get("method_details", {}).get("model_resolved_revision") == manifest["resolved_model_revision"]
                )
            if not comparable:
                lines.append(f"| {method} | Provenance tidak cocok dengan run ini | - | - | - |")
                continue
            baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
            lines.append(
                f"| {method} | {baseline['num_examples']} | {baseline['bleu']:.4f} | "
                f"{baseline['chrf_pp']:.4f} | {baseline['exact_match']:.4f} |"
            )
        else:
            lines.append(f"| {method} | Belum dijalankan pada direktori run ini | - | - | - |")
    lines.extend([
        "",
        "## Konfigurasi training",
        "",
        "```json",
        json.dumps(config["training"], ensure_ascii=False, indent=2),
        "```",
        "",
        "SHA-256 input/prompt, versi paket, konfigurasi lengkap, dan perangkat dicatat pada "
        f"`{Path(config['output']['run_dir']) / 'manifest.json'}`. Kurva dan log memakai hasil aktual.",
        "",
        "Laporan ini tidak menyatakan G1 otomatis lulus. Review trajectory loss dan kedua baseline "
        "tetap diperlukan; test in-domain/OOD tidak dievaluasi dalam T-004.",
        "",
    ])
    path.write_text("\n".join(lines), encoding="utf-8")


def train(config: dict, *, resume_from_checkpoint: Path | None = None) -> dict:
    train_rows, valid_rows, system_prompt, manifest = validate_inputs(config)
    try:
        import torch
        import matplotlib  # noqa: F401
        from transformers import Trainer, TrainerCallback, TrainingArguments, set_seed
    except ImportError as exc:
        raise TrainingError("Training requires configs/requirements-training.txt: " + str(exc)) from exc
    training = config["training"]
    set_seed(training.get("seed", 42))
    device, dtype = _runtime_device(torch, config)
    if resume_from_checkpoint is not None and not Path(resume_from_checkpoint).is_dir():
        raise TrainingError(f"Resume checkpoint directory not found: {resume_from_checkpoint}.")
    model, tokenizer = load_model_and_tokenizer(config, for_training=True)
    train_data = [encode_training_example(row, tokenizer, system_prompt, training["max_seq_length"]) for row in train_rows]
    valid_data = [encode_training_example(row, tokenizer, system_prompt, training["max_seq_length"]) for row in valid_rows]
    run_dir = Path(config["output"]["run_dir"])
    adapter_dir = Path(config["output"]["adapter_dir"])
    arguments = TrainingArguments(
        output_dir=str(run_dir),
        learning_rate=training["learning_rate"], num_train_epochs=training["num_train_epochs"],
        per_device_train_batch_size=training["per_device_train_batch_size"],
        per_device_eval_batch_size=training.get("per_device_eval_batch_size", 1),
        gradient_accumulation_steps=training["gradient_accumulation_steps"],
        gradient_checkpointing=training.get("gradient_checkpointing", True),
        gradient_checkpointing_kwargs={"use_reentrant": False},
        warmup_ratio=training.get("warmup_ratio", 0.03), lr_scheduler_type=training.get("lr_scheduler_type", "cosine"),
        logging_strategy="steps", logging_steps=training["logging_steps"], logging_first_step=True,
        eval_strategy=training.get("eval_strategy", "steps"), eval_steps=training.get("eval_steps"),
        save_strategy=training.get("save_strategy", "steps"), save_steps=training.get("save_steps", 500),
        save_total_limit=training.get("save_total_limit", 2),
        load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False,
        max_steps=training.get("max_steps", -1), optim=training.get("optim", "adamw_torch"),
        seed=training.get("seed", 42), data_seed=training.get("seed", 42),
        fp16=device == "cuda" and dtype == torch.float16,
        bf16=device == "cuda" and dtype == torch.bfloat16,
        use_cpu=device == "cpu", report_to="none", remove_unused_columns=False,
    )

    class SaveFinalValidation(TrainerCallback):
        def on_step_end(self, args, state, control, **kwargs):
            # Limited-step runs must still have a real candidate for best-checkpoint reload.
            if state.global_step >= state.max_steps:
                control.should_evaluate = True
                control.should_save = True
                control.should_log = True
            return control

    trainer = Trainer(
        model=model, args=arguments, train_dataset=train_data, eval_dataset=valid_data,
        data_collator=AssistantOnlyCollator(tokenizer), processing_class=tokenizer,
        callbacks=[SaveFinalValidation()],
    )
    initial_metrics = trainer.evaluate(metric_key_prefix="initial")
    result = trainer.train(resume_from_checkpoint=str(resume_from_checkpoint) if resume_from_checkpoint else None)
    if not trainer.state.best_model_checkpoint:
        raise TrainingError("Trainer did not produce a best validation checkpoint; adapter was not saved.")
    final_metrics = trainer.evaluate()
    adapter_dir.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(adapter_dir))
    tokenizer.save_pretrained(adapter_dir)
    trainer.save_state()
    metrics = {"initial": initial_metrics, "train": result.metrics, "validation": final_metrics}
    _write_json(run_dir / "metrics.json", metrics)
    _write_json(run_dir / "log_history.json", trainer.state.log_history)
    _plot_loss(trainer.state.log_history, run_dir / "loss.png")
    manifest.update({
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "completed", "config": config,
        "split_counts": {"train": len(train_rows), "valid": len(valid_rows)},
        "resolved_model_revision": getattr(model.config, "_commit_hash", None),
        "best_model_checkpoint": trainer.state.best_model_checkpoint,
        "best_validation_loss": trainer.state.best_metric,
        "global_step": trainer.state.global_step,
        "resume_from_checkpoint": str(resume_from_checkpoint) if resume_from_checkpoint else None,
        "metrics": metrics,
        "artifacts": {"adapter_dir": str(adapter_dir), "trainer_state": str(run_dir / "trainer_state.json"), "logs": str(run_dir / "log_history.json"), "metrics": str(run_dir / "metrics.json"), "loss_plot": str(run_dir / "loss.png")},
    })
    manifest["source_sha256"] = _sha256(Path(__file__))
    manifest["runtime"].update({
        "device": device, "dtype": str(dtype), "cuda_version": torch.version.cuda,
        "gpu": torch.cuda.get_device_name() if device == "cuda" else None,
        "gpu_memory_bytes": torch.cuda.get_device_properties(torch.cuda.current_device()).total_memory if device == "cuda" else None,
    })
    _write_json(run_dir / "manifest.json", manifest)
    _write_training_report(config, metrics, manifest)
    return metrics


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true", help="Validate config, train/valid labels, input hashes, and prompt without loading a model or writing files.")
    parser.add_argument("--resume-from-checkpoint", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = load_config(args.config)
        if args.dry_run:
            train_rows, valid_rows, _, manifest = validate_inputs(config)
            print(f"Dry-run OK: {len(train_rows)} train, {len(valid_rows)} valid; dataset {config['dataset_version']}.")
            print(json.dumps({"files": manifest["files"], "system_prompt": manifest["system_prompt"]}, indent=2))
            print("No model loaded. Token lengths, CUDA, and training dependencies are checked when training starts.")
        else:
            metrics = train(config, resume_from_checkpoint=args.resume_from_checkpoint)
            print(json.dumps(metrics, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (TrainingError, OSError, ImportError, RuntimeError, ValueError) as exc:
        print(f"Training failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
