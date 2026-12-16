"""Consumer-boundary regressions; metric tests use a real local tiny BERT."""

import copy
import json
from pathlib import Path

import pytest

from src.evaluate import (
    ERRORS,
    PREDICTION_FIELDS,
    REVIEW_FIELDS,
    EvaluationError,
    align_predictions,
    apply_annotations,
    evaluate,
    load_split,
    make_scorer,
    score_predictions,
    sha256,
    validate_adapter,
    validate_output,
    write_csv,
    write_json,
)


@pytest.fixture
def dataset():
    return [
        {"id": "one", "input": "aku gak bisa", "output": "saya tidak bisa datang hari ini", "split": "valid", "domain": "umum"},
        {"id": "two", "input": "dia udah pergi", "output": "dia sudah pergi ke kampus pagi ini", "split": "valid", "domain": "kampus"},
    ]


def prediction_rows(dataset):
    return [
        {"id": row["id"], "input": row["input"], "reference": row["output"], "base_output": "kata berbeda", "tuned_output": row["output"], "dictionary_output": "", "correct_base": "", "correct_tuned": "", "notes": "", "split": row["split"], "domain": row["domain"]}
        for row in dataset
    ]


def test_import_reorders_to_frozen_ids_without_inventing_human_labels(tmp_path, dataset):
    rows = prediction_rows(dataset)
    rows[0].update(correct_base="1", correct_tuned="1", notes="not an explicit review")
    path = tmp_path / "predictions.csv"
    write_csv(path, PREDICTION_FIELDS, rows[::-1])
    aligned = align_predictions(path, dataset, "valid")
    assert [row["id"] for row in aligned] == ["one", "two"]
    assert aligned[0]["dictionary_output"] == ""
    assert aligned[0]["tuned_output"] == dataset[0]["output"]
    assert all(row[key] == "" for row in aligned for key in ("correct_base", "correct_tuned", "notes"))


@pytest.mark.parametrize("corruption", ["duplicate", "missing", "unknown", "input", "reference", "split", "domain"])
def test_import_rejects_misalignment(tmp_path, dataset, corruption):
    rows = prediction_rows(dataset)
    if corruption == "duplicate":
        rows.append(rows[0].copy())
    elif corruption == "missing":
        rows.pop()
    elif corruption == "unknown":
        rows[0]["id"] = "unknown"
    else:
        rows[0][corruption] += " changed"
    path = tmp_path / "predictions.csv"
    write_csv(path, PREDICTION_FIELDS, rows)
    with pytest.raises(EvaluationError):
        align_predictions(path, dataset, "valid")


@pytest.mark.parametrize("content", [
    "id,id,input\none,one,text\n",
    ",".join(PREDICTION_FIELDS) + "\none,too,few\n",
    ",".join(PREDICTION_FIELDS) + "\n" + ",".join(["x"] * (len(PREDICTION_FIELDS) + 1)) + "\n",
])
def test_import_rejects_malformed_csv(tmp_path, dataset, content):
    path = tmp_path / "bad.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(EvaluationError):
        align_predictions(path, dataset, "valid")


@pytest.mark.parametrize("split", ["train", "test_indomain", "test_ood"])
def test_split_loader_never_accepts_other_split(tmp_path, dataset, split):
    path = tmp_path / "data.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in dataset) + "\n", encoding="utf-8")
    with pytest.raises(EvaluationError):
        load_split(path, split)


def test_split_loader_rejects_duplicate_ids(tmp_path, dataset):
    path = tmp_path / "data.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in [dataset[0], dataset[0]]) + "\n", encoding="utf-8")
    with pytest.raises(EvaluationError, match="Duplicate"):
        load_split(path, "valid")


def test_review_remains_pending_until_real_codes_are_supplied(tmp_path, dataset):
    predictions = prediction_rows(dataset)
    worksheet, review = apply_annotations(predictions, None)
    assert review["reviewed"] == 0 and review["pending"] == 2
    assert all(row["error_codes"] == row["notes"] == "" for row in worksheet)
    worksheet[0].update(error_codes="E1; E7", notes="Human finding")
    path = tmp_path / "review.csv"
    write_csv(path, REVIEW_FIELDS, worksheet)
    output, review = apply_annotations(predictions, path)
    assert output[0]["error_codes"] == "E1;E7"
    assert output[0]["notes"] == "Human finding"
    assert review["reviewed"] == 1 and review["pending"] == 1
    assert review["taxonomy_counts"]["E1"] == review["taxonomy_counts"]["E7"] == 1
    assert predictions[0]["correct_tuned"] == ""
    worksheet[1]["error_codes"] = "OK"
    write_csv(path, REVIEW_FIELDS, worksheet)
    _, review = apply_annotations(predictions, path)
    assert review["pending"] == 0 and review["taxonomy_counts"]["OK"] == 1


@pytest.mark.parametrize("codes", ["OK;E1", "E9", "E1;E1", "okay", "E1,E2"])
def test_invalid_human_codes_are_not_semantic_shortcuts(tmp_path, dataset, codes):
    predictions = prediction_rows(dataset)
    worksheet, _ = apply_annotations(predictions, None)
    worksheet[0]["error_codes"] = codes
    path = tmp_path / "review.csv"
    write_csv(path, REVIEW_FIELDS, worksheet)
    with pytest.raises(EvaluationError, match="Invalid error codes"):
        apply_annotations(predictions, path)


@pytest.mark.parametrize("corruption", ["unknown", "duplicate", "tuned_output", "reference", "input"])
def test_human_review_rejects_unknown_duplicate_or_stale_rows(tmp_path, dataset, corruption):
    predictions = prediction_rows(dataset)
    worksheet, _ = apply_annotations(predictions, None)
    if corruption == "unknown":
        worksheet[0]["id"] = "unknown"
    elif corruption == "duplicate":
        worksheet.append(worksheet[0].copy())
    else:
        worksheet[0][corruption] += " stale"
    path = tmp_path / "review.csv"
    write_csv(path, REVIEW_FIELDS, worksheet)
    with pytest.raises(EvaluationError):
        apply_annotations(predictions, path)


def test_only_explicit_binary_human_correctness_is_carried(tmp_path, dataset):
    predictions = prediction_rows(dataset)
    worksheet, _ = apply_annotations(predictions, None)
    worksheet[0].update(error_codes="OK", correct_base="0", correct_tuned="1")
    path = tmp_path / "review.csv"
    fields = REVIEW_FIELDS + ["correct_base", "correct_tuned"]
    write_csv(path, fields, worksheet)
    apply_annotations(predictions, path)
    assert predictions[0]["correct_base"] == "0"
    assert predictions[0]["correct_tuned"] == "1"
    worksheet[0]["correct_tuned"] = "true"
    write_csv(path, fields, worksheet)
    with pytest.raises(EvaluationError):
        apply_annotations(predictions, path)


@pytest.fixture(scope="module")
def tiny_bert(tmp_path_factory):
    torch = pytest.importorskip("torch")
    transformers = pytest.importorskip("transformers")
    pytest.importorskip("bert_score")
    pytest.importorskip("sacrebleu")
    path = tmp_path_factory.mktemp("local-bert")
    vocab = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "saya", "tidak", "bisa", "datang", "hari", "ini", "dia", "sudah", "pergi", "ke", "kampus", "pagi", "kata", "berbeda"]
    (path / "vocab.txt").write_text("\n".join(vocab) + "\n", encoding="utf-8")
    tokenizer = transformers.BertTokenizer(vocab_file=str(path / "vocab.txt"), do_lower_case=False)
    tokenizer.save_pretrained(path)
    with torch.random.fork_rng():
        torch.manual_seed(42)
        model = transformers.BertModel(transformers.BertConfig(vocab_size=len(vocab), hidden_size=16, num_hidden_layers=1, num_attention_heads=2, intermediate_size=32, max_position_embeddings=128))
        model.save_pretrained(path)
    return path


@pytest.fixture(scope="module")
def scorer(tiny_bert):
    return make_scorer({"bertscore_model": str(tiny_bert), "bertscore_num_layers": 1, "bertscore_batch_size": 2, "bertscore_device": "cpu"})[0]


def test_real_metrics_handle_perfect_wrong_and_empty_predictions(dataset, scorer):
    metrics = score_predictions(prediction_rows(dataset), scorer)
    assert metrics["count"] == 2
    tuned, base, dictionary = [metrics["methods"][key] for key in ("tuned", "base", "dictionary")]
    assert tuned["bleu"] == pytest.approx(100)
    assert tuned["chrf_pp"] == pytest.approx(100)
    assert tuned["exact_match"] == 1
    assert tuned["bertscore_f1"] == pytest.approx(1, abs=1e-5)
    assert base["bleu"] < tuned["bleu"] and base["chrf_pp"] < tuned["chrf_pp"]
    assert base["bertscore_f1"] < tuned["bertscore_f1"]
    assert dictionary["bleu"] == dictionary["chrf_pp"] == dictionary["exact_match"] == 0
    assert dictionary["bertscore_f1"] == 0
    with pytest.raises(EvaluationError, match="empty"):
        score_predictions([], scorer)
    bad = prediction_rows(dataset)
    bad[0]["reference"] = ""
    with pytest.raises(EvaluationError, match="references"):
        score_predictions(bad, scorer)


@pytest.fixture
def evaluation_inputs(tmp_path, dataset):
    source = tmp_path / "valid.jsonl"
    source.write_text("\n".join(json.dumps(row) for row in dataset) + "\n", encoding="utf-8")
    prompt = tmp_path / "system.txt"
    prompt.write_text("Normalize Indonesian.", encoding="utf-8")
    lexicon = tmp_path / "lexicon.json"
    lexicon.write_text('{"gak": "tidak"}', encoding="utf-8")
    # Imported-scoring validation needs adapter identity/files, not executable weights.
    adapter = tmp_path / "adapter"
    adapter.mkdir()
    write_json(adapter / "adapter_config.json", {"base_model_name_or_path": "unloaded-qwen", "revision": "pinned"})
    (adapter / "adapter_model.safetensors").write_bytes(b"presence-only fixture; never loaded")
    config = {"dataset_version": "fixture", "model_name_or_path": "unloaded-qwen", "model_revision": "pinned", "data": {"valid_file": str(source), "lexicon_file": str(lexicon), "sha256": {"valid": sha256(source)}}, "prompts": {"system_file": str(prompt)}, "training": {"seed": 42}, "generation": {"max_new_tokens": 8}, "runtime": {"device": "cpu"}, "quantization": {"load_in_4bit": False}}
    predictions = tmp_path / "input.csv"
    write_csv(predictions, PREDICTION_FIELDS, prediction_rows(dataset))
    return config, adapter, predictions


def test_imported_scoring_writes_real_metrics_and_lf_provenance_without_qwen(tmp_path, evaluation_inputs, tiny_bert):
    config, adapter, predictions = evaluation_inputs
    config["evaluation"] = {"bertscore_model": str(tiny_bert), "bertscore_num_layers": 1, "bertscore_batch_size": 2}
    output = tmp_path / "evaluation"
    result = evaluate(config, "valid", adapter, output, predictions_file=predictions)
    assert result["methods"]["tuned"]["chrf_pp"] == pytest.approx(100)
    assert set(result["domains"]) == {"umum", "kampus"}
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["prediction_origin"] == "imported"
    assert manifest["human_review"]["pending"] == 2
    assert manifest["metric_definitions"]["bertscore"]["hash"]
    assert manifest["metric_definitions"]["bertscore"]["local_files"]
    assert manifest["adapter_hashes"]["adapter_model.safetensors"] == sha256(adapter / "adapter_model.safetensors")
    for name in ("predictions.csv", "metrics.json", "manifest.json", "evaluation_report.md", "error_analysis.csv"):
        contents = (output / name).read_bytes()
        assert b"\r\n" not in contents and contents.endswith(b"\n")
    for name, identity in manifest["artifacts"].items():
        assert identity["sha256"] == sha256(output / name)
    with pytest.raises(EvaluationError, match="overwrite"):
        evaluate(config, "valid", adapter, output, predictions_file=predictions)


def test_dry_run_checks_inputs_without_outputs_or_model(tmp_path, evaluation_inputs):
    config, adapter, predictions = evaluation_inputs
    output = tmp_path / "dry-run"
    result = evaluate(config, "valid", adapter, output, predictions_file=predictions, dry_run=True)
    assert result["dry_run"] and result["count"] == 2
    assert not output.exists()
    config["data"]["sha256"]["valid"] = "0" * 64
    with pytest.raises(EvaluationError, match="SHA256"):
        evaluate(config, "valid", adapter, output, predictions_file=predictions, dry_run=True)


def test_adapter_identity_and_revision_are_not_interchangeable(evaluation_inputs):
    config, adapter, _ = evaluation_inputs
    wrong = copy.deepcopy(config)
    wrong["model_name_or_path"] = "another-model"
    with pytest.raises(EvaluationError, match="identity"):
        validate_adapter(adapter, wrong)
    wrong = copy.deepcopy(config)
    wrong["model_revision"] = "another-revision"
    with pytest.raises(EvaluationError, match="revision"):
        validate_adapter(adapter, wrong)
    (adapter / "adapter_model.safetensors").write_bytes(b"")
    with pytest.raises(EvaluationError, match="weights"):
        validate_adapter(adapter, config)


@pytest.mark.parametrize("destination", ["data/processed/eval", "prompts/eval", "data", "prompts"])
def test_frozen_output_paths_are_protected(destination, evaluation_inputs):
    config, adapter, predictions = evaluation_inputs
    with pytest.raises(EvaluationError, match="protected"):
        validate_output(Path(destination), [predictions], adapter, config)


