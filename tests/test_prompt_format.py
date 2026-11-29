from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_system_prompt_exists() -> None:
    text = (ROOT / "prompts" / "system_id.txt").read_text(encoding="utf-8")
    assert "baku" in text.lower()
    assert "jangan menambah" in text.lower()


def test_few_shot_is_valid_json() -> None:
    examples = json.loads((ROOT / "prompts" / "few_shot.json").read_text(encoding="utf-8"))
    assert isinstance(examples, list)
    assert len(examples) >= 2
    for item in examples:
        assert set(item) == {"input", "output"}
        assert item["input"].strip()
        assert item["output"].strip()


def test_prompt_has_no_placeholder() -> None:
    text = (ROOT / "prompts" / "system_id.txt").read_text(encoding="utf-8")
    assert "TODO" not in text
    assert "TBD" not in text


def test_modelfiles_match_system_prompt_and_stop_token() -> None:
    system_prompt = (ROOT / "prompts" / "system_id.txt").read_text(encoding="utf-8").strip()
    for name in ("Modelfile.base", "Modelfile.tuned"):
        modelfile = (ROOT / "demo" / name).read_text(encoding="utf-8")
        assert system_prompt in modelfile
        assert 'PARAMETER stop "<|im_end|>"' in modelfile
