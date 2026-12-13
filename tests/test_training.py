from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.train_qlora import (
    AssistantOnlyCollator,
    TrainingError,
    build_messages,
    encode_training_example,
    load_pairs,
    validate_inputs,
)


@pytest.fixture
def tokenizer(tmp_path):
    """A real local fast tokenizer: no network, pretrained download, or test doubles."""
    tokenizers = pytest.importorskip("tokenizers")
    transformers = pytest.importorskip("transformers")
    words = [
        "<|unk|>", "<|eos|>", "<|system|>", "<|user|>", "<|assistant|>",
        "Ubah", "menjadi", "bahasa", "baku.", "gw", "gak", "ngerti",
        "Saya", "tidak", "memahami", "Anda.",
    ]
    backend = tokenizers.Tokenizer(tokenizers.models.WordLevel(
        vocab={word: index for index, word in enumerate(words)}, unk_token="<|unk|>",
    ))
    backend.pre_tokenizer = tokenizers.pre_tokenizers.WhitespaceSplit()
    local = transformers.PreTrainedTokenizerFast(
        tokenizer_object=backend, unk_token="<|unk|>", eos_token="<|eos|>",
        pad_token="<|eos|>", additional_special_tokens=["<|system|>", "<|user|>", "<|assistant|>"],
    )
    local.chat_template = (
        "{% for message in messages %}"
        "{{ '<|' + message['role'] + '|> ' + message['content'] + ' <|eos|>\\n' }}"
        "{% endfor %}"
        "{% if add_generation_prompt %}{{ '<|assistant|> ' }}{% endif %}"
    )
    directory = tmp_path / "tokenizer"
    local.save_pretrained(directory)
    return transformers.AutoTokenizer.from_pretrained(directory, local_files_only=True)


def _row(identifier="train-1", output="Saya tidak memahami Anda.", split="train"):
    return {"id": identifier, "input": "gw gak ngerti", "output": output, "split": split}


def _write_rows(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def test_assistant_content_and_eos_only_are_supervised(tokenizer):
    row = _row()
    prompt = "Ubah menjadi bahasa baku."
    encoded = encode_training_example(row, tokenizer, prompt, 128)
    prefix = tokenizer.apply_chat_template(build_messages(row["input"], prompt), tokenize=True, add_generation_prompt=True)
    expected_target = tokenizer.encode(row["output"], add_special_tokens=False) + [tokenizer.eos_token_id]

    assert encoded["input_ids"] == prefix + expected_target
    assert encoded["labels"] == [-100] * len(prefix) + expected_target
    assert encoded["attention_mask"] == [1] * len(encoded["input_ids"])
    assert tokenizer.eos_token_id in prefix
    assert all(encoded["labels"][index] == -100 for index in range(len(prefix)))


def test_dynamic_padding_masks_pads_but_not_real_eos(tokenizer):
    torch = pytest.importorskip("torch")
    short = encode_training_example(_row(output="Saya"), tokenizer, "Ubah menjadi bahasa baku.", 128)
    long = encode_training_example(_row(identifier="train-2"), tokenizer, "Ubah menjadi bahasa baku.", 128)
    batch = AssistantOnlyCollator(tokenizer)([short, long])
    length = len(short["input_ids"])

    assert tokenizer.pad_token_id == tokenizer.eos_token_id
    assert batch["input_ids"].shape == (2, len(long["input_ids"]))
    assert batch["labels"].dtype == torch.long
    assert batch["input_ids"][0, length - 1].item() == tokenizer.eos_token_id
    assert batch["labels"][0, length - 1].item() == tokenizer.eos_token_id
    assert batch["attention_mask"][0, length - 1].item() == 1
    assert batch["input_ids"][0, length:].tolist() == [tokenizer.eos_token_id] * (len(long["input_ids"]) - length)
    assert batch["labels"][0, length:].tolist() == [-100] * (len(long["input_ids"]) - length)
    assert batch["attention_mask"][0, length:].tolist() == [0] * (len(long["input_ids"]) - length)


@pytest.mark.parametrize("output", ["", "   ", "<|eos|>"])
def test_missing_assistant_content_is_rejected_with_id(tokenizer, output):
    with pytest.raises(TrainingError, match="train-empty: no assistant"):
        encode_training_example(_row(identifier="train-empty", output=output), tokenizer, "Ubah menjadi bahasa baku.", 128)


def test_overlength_sequence_rejected_instead_of_truncating_target(tokenizer):
    row = _row(identifier="train-long")
    encoded = encode_training_example(row, tokenizer, "Ubah menjadi bahasa baku.", 128)
    exact_length = len(encoded["input_ids"])
    assert encode_training_example(row, tokenizer, "Ubah menjadi bahasa baku.", exact_length) == encoded
    with pytest.raises(TrainingError, match=r"train-long: sequence has .*truncation is disabled"):
        encode_training_example(row, tokenizer, "Ubah menjadi bahasa baku.", exact_length - 1)


def test_chat_template_cannot_silently_omit_assistant_target(tokenizer):
    tokenizer.chat_template = (
        "{% for message in messages if message['role'] != 'assistant' %}"
        "{{ '<|' + message['role'] + '|> ' + message['content'] + ' <|eos|> ' }}"
        "{% endfor %}{{ '<|assistant|> ' }}"
    )
    with pytest.raises(TrainingError, match="train-1: chat template produced no assistant target"):
        encode_training_example(_row(), tokenizer, "Ubah menjadi bahasa baku.", 128)


@pytest.mark.parametrize("expected_split", ["test_indomain", "test_ood"])
def test_test_splits_are_rejected_before_opening_a_file(tmp_path, expected_split):
    with pytest.raises(TrainingError, match="never test data"):
        load_pairs(tmp_path / "must-not-be-opened.jsonl", expected_split)


@pytest.mark.parametrize("actual_split", ["valid", "test_indomain", "test_ood"])
def test_mislabelled_train_rows_are_rejected(tmp_path, actual_split):
    path = tmp_path / "train.jsonl"
    _write_rows(path, [_row(split=actual_split)])
    with pytest.raises(TrainingError, match=f"expected split train, got '{actual_split}'"):
        load_pairs(path, "train")


def test_load_pairs_preserves_pair_fields_and_rejects_duplicate_ids(tmp_path):
    path = tmp_path / "train.jsonl"
    rows = [_row()]
    _write_rows(path, rows)
    assert load_pairs(path, "train") == rows
    _write_rows(path, rows + rows)
    with pytest.raises(TrainingError, match="duplicate id train-1"):
        load_pairs(path, "train")


def test_validation_preflight_never_reads_configured_test_paths(tmp_path):
    train = tmp_path / "train.jsonl"
    valid = tmp_path / "valid.jsonl"
    prompt = tmp_path / "system.txt"
    _write_rows(train, [_row()])
    _write_rows(valid, [_row(identifier="valid-1", split="valid")])
    prompt.write_text("Ubah menjadi bahasa baku.", encoding="utf-8")
    config = {
        "dataset_version": "local-test", "model_name_or_path": "local-model",
        "data": {"train_file": str(train), "valid_file": str(valid),
                 "test_indomain_file": str(tmp_path / "absent-test.jsonl"),
                 "test_ood_file": str(tmp_path / "absent-ood.jsonl")},
        "prompts": {"system_file": str(prompt)}, "training": {"seed": 42},
        "runtime": {"device": "cpu"},
    }
    train_rows, valid_rows, system, manifest = validate_inputs(config)
    assert [row["id"] for row in train_rows] == ["train-1"]
    assert [row["id"] for row in valid_rows] == ["valid-1"]
    assert system == prompt.read_text(encoding="utf-8")
    assert set(manifest["files"]) == {"train", "valid"}
    assert all(len(entry["sha256"]) == 64 for entry in manifest["files"].values())

    _write_rows(valid, [_row(split="valid")])
    with pytest.raises(TrainingError, match="Train/valid IDs overlap: train-1"):
        validate_inputs(config)


def test_greedy_generation_does_not_inherit_sampling_or_consume_rng(tokenizer):
    torch = pytest.importorskip("torch")
    from transformers import Qwen2Config, Qwen2ForCausalLM
    from src.train_qlora import generate_predictions

    model = Qwen2ForCausalLM(Qwen2Config(
        vocab_size=len(tokenizer), hidden_size=8, intermediate_size=16,
        num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=1,
        head_dim=4, max_position_embeddings=128,
        eos_token_id=tokenizer.eos_token_id, pad_token_id=tokenizer.pad_token_id,
        bos_token_id=None,
    ))
    model.generation_config.do_sample = True
    model.generation_config.temperature = 0.7
    model.generation_config.top_k = 3
    model.generation_config.top_p = 0.8
    model.config.use_cache = False
    model.train()
    predictions = []
    for seed in (42, 99):
        torch.manual_seed(seed)
        before = torch.random.get_rng_state().clone()
        rows = generate_predictions(
            model, tokenizer, [_row()], "Ubah menjadi bahasa baku.",
            {"max_new_tokens": 4},
        )
        assert torch.equal(torch.random.get_rng_state(), before)
        assert model.training
        assert model.config.use_cache is False
        predictions.append(rows[0]["prediction"])
    assert predictions[0] == predictions[1]


def test_baseline_artifact_hashes_match_lf_published_files(tmp_path):
    import hashlib
    pytest.importorskip("sacrebleu")
    from src.run_baselines import run_method

    train_path = tmp_path / "train.jsonl"
    valid_path = tmp_path / "valid.jsonl"
    lexicon_path = tmp_path / "lexicon.json"
    prompt_path = tmp_path / "system.txt"
    row = {"id": "valid-1", "input": "gw gak ngerti", "output": "saya tidak ngerti", "split": "valid"}
    _write_rows(train_path, [_row()])
    _write_rows(valid_path, [row])
    lexicon_path.write_text(json.dumps({"gw": "saya", "gak": "tidak"}), encoding="utf-8")
    prompt_path.write_text("Ubah menjadi bahasa baku.", encoding="utf-8")
    config = {
        "dataset_version": "local-test", "model_name_or_path": "dictionary-only",
        "data": {"train_file": str(train_path), "valid_file": str(valid_path), "lexicon_file": str(lexicon_path)},
        "prompts": {"system_file": str(prompt_path)}, "training": {"seed": 42},
        "runtime": {"device": "cpu"}, "output": {"baseline_dir": str(tmp_path / "baseline")},
    }
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    metrics = run_method(config, config_path, "dictionary", [row])
    assert metrics["exact_match"] == 1.0
    manifest = json.loads((tmp_path / "baseline/dictionary/manifest.json").read_text(encoding="utf-8"))
    for artifact in manifest["artifacts"].values():
        published_bytes = Path(artifact["path"]).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(published_bytes).hexdigest() == artifact["sha256"]
