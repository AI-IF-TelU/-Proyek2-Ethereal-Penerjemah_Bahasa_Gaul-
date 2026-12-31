"""Unit tests for BAKUIN Neuro-Symbolic Hybrid Guardrail, multi-backend layer, and FastAPI REST API."""

from __future__ import annotations

from fastapi.testclient import TestClient

from src.api import app
from src.hybrid_normalizer import (
    apply_hybrid_guardrail,
    audit_entities,
    detect_domain,
    estimate_formality_score,
    fix_repetition_loop,
    symbolic_normalize,
)


def test_detect_domain_identifies_gaming_kampus_and_cs() -> None:
    assert detect_domain("ayo mabar skrng, masih min 1 mau push rank nich") == "gaming"
    assert detect_domain("kata dospem besok ada revisi matkul di ruang 304") == "kampus"
    assert detect_domain("min paket saya dengan nomor resi 3 belum sampai") == "customer-service"
    assert detect_domain("besok saya mau makan siang di bandung") == "umum"


def test_hybrid_guardrail_fixes_gaming_domain_shift_min_to_kurang() -> None:
    res = apply_hybrid_guardrail(
        "ayo mabar skrng, masih min 1 mau push rank nich",
        "Ayo mabar sekarang, masih admin 1 mau push rank.",
        domain="gaming",
    )
    assert "kurang 1" in res.final_text.lower()
    assert "admin 1" not in res.final_text.lower()
    assert "bermain bersama" in res.final_text.lower()
    assert "menaikkan peringkat" in res.final_text.lower()
    assert "domain_disambiguation" in res.guardrails_triggered
    assert res.entity_audit.status == "PASS"


def test_hybrid_guardrail_fixes_kampus_unseen_slang_and_enclitic_nya() -> None:
    res = apply_hybrid_guardrail(
        "kata dospem suara asdosnya kurang jelas saat rapat hima bahas proker",
        "Kata dospem suara asdosnya kurang jelas saat rapat hima bahas proker.",
        domain="kampus",
    )
    assert "dosen pembimbing" in res.final_text.lower()
    assert "asisten dosennya" in res.final_text.lower()
    assert "himpunan mahasiswa" in res.final_text.lower()
    assert "program kerja" in res.final_text.lower()


def test_hybrid_guardrail_fixes_repetition_loop_e8() -> None:
    looped = "Kalau sayur asem yang ada sudah baik. " + " ".join(["Kalau tidak ada yang baik."] * 12)
    cleaned, fixed = fix_repetition_loop(looped)
    assert fixed is True
    assert cleaned.count("Kalau tidak ada yang baik.") == 1


def test_hybrid_guardrail_enforces_eyd_v_orthography_and_strict_register() -> None:
    res = apply_hybrid_guardrail(
        "min tolong cek dm paket saya dimana? silahkan di periksa respon nya",
        "Admin tolong cek dm paket saya dimana? Silahkan di periksa respon nya.",
        domain="customer-service",
        register="puebi_ketat",
    )
    assert "di mana" in res.final_text.lower()
    assert "silakan" in res.final_text.lower()
    assert "diperiksa" in res.final_text.lower()
    assert "respons" in res.final_text.lower()
    assert "pesan langsung" in res.final_text.lower()
    assert "eyd_v_orthography" in res.guardrails_triggered
    assert "strict_puebi_codeswitch" in res.guardrails_triggered


def test_entity_audit_detects_preserved_and_missing_entities() -> None:
    ok = audit_entities("sudah 3 x 24 jam paket ke https://bakuin.id belum sampai", "Sudah 3 x 24 jam paket ke https://bakuin.id belum sampai.")
    assert ok.status == "PASS"
    assert ok.missing_entities == []

    warn = audit_entities("masuk ruang 304 jam 10 ya", "Masuk ruangan sekarang ya.")
    assert warn.status == "WARN"
    assert "304" in warn.missing_entities
    assert "10" in warn.missing_entities


def test_symbolic_normalize_raises_formality_score() -> None:
    res = symbolic_normalize("gw gak ngerti maksud lo bro", domain="umum")
    assert res.formality_after > res.formality_before
    assert estimate_formality_score(res.final_text) == res.formality_after


def test_fastapi_endpoints_work_end_to_end() -> None:
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["dataset_version"] == "v1.1-mit-clean"

    norm = client.post(
        "/v1/normalize",
        json={
            "text": "ayo mabar skrng, masih min 1 mau push rank nich",
            "domain": "gaming",
            "register": "cs_natural",
            "backend": "symbolic_hybrid",
        },
    )
    assert norm.status_code == 200
    body = norm.json()
    assert "kurang 1" in body["final_text"].lower()
    assert body["domain_resolved"] == "gaming"
    assert body["entity_audit"]["status"] == "PASS"

    batch = client.post(
        "/v1/batch",
        json={
            "items": [
                "min tolong cek dm saya",
                "rapat hima bahas proker besok",
            ],
            "backend": "symbolic_hybrid",
        },
    )
    assert batch.status_code == 200
    assert batch.json()["count"] == 2
    assert batch.json()["summary"]["entity_pass_rate_pct"] == 100.0

    audit = client.post(
        "/v1/audit",
        json={
            "source_text": "masuk ruang 304 ya",
            "candidate_output": "Masuk ruang 304 ya.",
            "domain": "kampus",
        },
    )
    assert audit.status_code == 200
    assert audit.json()["entity_audit"]["status"] == "PASS"

    bench = client.get("/v1/benchmarks")
    assert bench.status_code == 200
    assert "ablation" in bench.json()


def test_hf_space_deployment_files_exist_and_valid() -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    hf_dir = root / "deploy" / "hf_space"
    readme = (hf_dir / "README.md").read_text(encoding="utf-8")
    dockerfile = (hf_dir / "Dockerfile").read_text(encoding="utf-8")
    start_sh = (hf_dir / "start.sh").read_text(encoding="utf-8")
    assert "sdk: docker" in readme
    assert "app_port: 7860" in readme
    assert "EXPOSE 7860" in dockerfile
    assert "streamlit run src/app.py" in start_sh
    assert "uvicorn src.api:app" in start_sh
