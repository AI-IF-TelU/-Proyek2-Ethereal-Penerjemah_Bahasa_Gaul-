from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from src.export_gguf import (
    build_export_commands,
    gguf_filename,
    inspect_gguf_artifacts,
    sha256_file,
    verify_merged_manifest,
)


ROOT = Path(__file__).resolve().parents[1]


def test_export_gguf_cli_help() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "src" / "export_gguf.py"), "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "usage" in result.stdout.lower()


def test_build_export_commands_uses_llama_quantize_and_canonical_names() -> None:
    cmds = build_export_commands(
        source_dir=Path("models/merged"),
        out_dir=Path("models/gguf"),
        variant="tuned",
        llama_cpp_dir=Path("/opt/llama.cpp"),
        quant="Q4_K_M",
        outtype="bf16",
    )
    assert cmds["convert"][1].endswith("convert_hf_to_gguf.py")
    assert "--outtype" in cmds["convert"]
    assert "bf16" in cmds["convert"]
    assert cmds["quantize"][0].endswith("llama-quantize")
    assert cmds["quantize"][2].endswith("bakuin-tuned-q4_k_m.gguf")
    assert cmds["quantize"][3] == "Q4_K_M"


def test_verify_merged_manifest_detects_ok_missing_and_mismatch(tmp_path: Path) -> None:
    merged_dir = tmp_path / "merged"
    merged_dir.mkdir()
    file_a = merged_dir / "config.json"
    file_b = merged_dir / "LICENSE"
    file_a.write_text('{"ok": true}\n', encoding="utf-8")
    file_b.write_text("qwen license\n", encoding="utf-8")

    manifest_path = tmp_path / "merge_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "files": {
                    "config.json": sha256_file(file_a),
                    "LICENSE": sha256_file(file_b),
                }
            }
        ),
        encoding="utf-8",
    )

    ok_report = verify_merged_manifest(merged_dir, manifest_path)
    assert ok_report["ok"] is True
    assert ok_report["verified_count"] == 2

    file_b.write_text("tampered\n", encoding="utf-8")
    mismatch_report = verify_merged_manifest(merged_dir, manifest_path)
    assert mismatch_report["ok"] is False
    assert len(mismatch_report["mismatched"]) == 1
    assert mismatch_report["mismatched"][0]["file"] == "LICENSE"

    file_a.unlink()
    missing_report = verify_merged_manifest(merged_dir, manifest_path)
    assert missing_report["ok"] is False
    assert missing_report["missing"] == ["config.json"]


def test_inspect_gguf_artifacts(tmp_path: Path) -> None:
    tuned = tmp_path / gguf_filename("tuned", "Q4_K_M")
    tuned.write_bytes(b"GGUF-dummy-content")

    records = inspect_gguf_artifacts(tmp_path, quant="Q4_K_M", variants=("tuned", "base"))
    by_variant = {item["variant"]: item for item in records}
    assert by_variant["tuned"]["exists"] is True
    assert by_variant["tuned"]["size_bytes"] == len(b"GGUF-dummy-content")
    assert by_variant["tuned"]["sha256"] == sha256_file(tuned)
    assert by_variant["base"]["exists"] is False


def test_colab_export_notebook_is_valid_json_without_saved_outputs() -> None:
    nb_path = ROOT / "notebooks" / "03_colab_export_gguf.ipynb"
    data = json.loads(nb_path.read_text(encoding="utf-8"))
    assert data["nbformat"] == 4
    code_cells = [cell for cell in data["cells"] if cell["cell_type"] == "code"]
    assert len(code_cells) >= 5
    for cell in code_cells:
        assert cell.get("outputs") == []
        assert cell.get("execution_count") is None
