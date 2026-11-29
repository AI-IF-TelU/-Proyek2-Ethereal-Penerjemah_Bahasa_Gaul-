from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import validate


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "dataset.schema.json"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def test_schema_loads() -> None:
    schema = load_schema()
    assert schema["title"] == "BAKUIN parallel example"


def test_valid_example() -> None:
    example = {
        "id": "slang-0001",
        "input": "gw gak ngerti maksud lo",
        "output": "Saya tidak memahami maksud Anda.",
        "slang_terms": ["gw", "gak", "lo"],
        "formal_terms": ["saya", "tidak", "anda"],
        "domain": "media-sosial",
        "source": "parallel-corpus",
        "license": "research-only",
        "split": "train",
        "notes": "",
    }
    validate(example, load_schema())


def test_invalid_split_rejected() -> None:
    example = {
        "id": "slang-0002",
        "input": "test",
        "output": "tes",
        "slang_terms": [],
        "formal_terms": [],
        "domain": "umum",
        "source": "test",
        "license": "MIT",
        "split": "unknown",
    }
    with pytest.raises(Exception):
        validate(example, load_schema())


def test_valid_example_without_optional_terms() -> None:
    example = {
        "id": "slang-0003",
        "input": "gw gak ngerti",
        "output": "Saya tidak mengerti.",
        "domain": "media-sosial",
        "source": "stif",
        "license": "MIT",
        "split": "train",
    }
    validate(example, load_schema())


def test_duplicate_formal_terms_allowed() -> None:
    example = {
        "id": "slang-0004",
        "input": "gw sama aku mau makan",
        "output": "Saya dan saya ingin makan.",
        "slang_terms": ["gw", "aku"],
        "formal_terms": ["saya", "saya"],
        "domain": "umum",
        "source": "manual",
        "license": "MIT",
        "split": "test_ood",
    }
    validate(example, load_schema())


@pytest.mark.parametrize(
    "path",
    sorted((ROOT / "data" / "processed").glob("*.jsonl")),
)
def test_processed_jsonl(path: Path) -> None:
    schema = load_schema()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        record = json.loads(line)
        validate(record, schema)
