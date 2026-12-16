from __future__ import annotations

from unittest.mock import MagicMock, patch

from src.app import DEFAULT_NUM_PREDICT, build_word_diff_html, generate, load_system_prompt


def test_load_system_prompt_reads_frozen_file() -> None:
    prompt = load_system_prompt()
    assert "bahasa indonesia baku" in prompt.lower()
    assert "jangan menambah" in prompt.lower()


def test_build_word_diff_html_escapes_html_and_marks_changes() -> None:
    rendered = build_word_diff_html("gw <script> gak tau", "Saya tidak tahu")
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert "diff-del" in rendered
    assert "diff-add" in rendered
    assert "Saya" in rendered


def test_generate_parses_ollama_chat_response() -> None:
    fake_response = MagicMock()
    fake_response.json.return_value = {
        "message": {"content": "Saya tadi tidak sengaja melihat cerita kamu."},
        "eval_count": 12,
        "eval_duration": 500_000_000,
    }
    fake_response.raise_for_status.return_value = None

    with patch("src.app.requests.post", return_value=fake_response) as mock_post:
        result = generate("bakuin-tuned", "gw tadi gak sengaja liat story lo", system_prompt="SYS")

    assert result.text == "Saya tadi tidak sengaja melihat cerita kamu."
    assert result.eval_count == 12
    assert result.tokens_per_second == 24.0
    sent_json = mock_post.call_args.kwargs["json"]
    assert sent_json["model"] == "bakuin-tuned"
    assert sent_json["options"]["temperature"] == 0
    assert sent_json["options"]["num_predict"] == DEFAULT_NUM_PREDICT

