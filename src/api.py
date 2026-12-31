"""FastAPI REST API for BAKUIN (Neuro-Symbolic Indonesian Slang -> Formal Normalizer)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

if __package__:
    from .hybrid_normalizer import (
        apply_hybrid_guardrail,
        load_slang_lexicon,
    )
    from .llm_backend import detect_active_backend, run_full_pipeline
else:
    from hybrid_normalizer import (
        apply_hybrid_guardrail,
        load_slang_lexicon,
    )
    from llm_backend import detect_active_backend, run_full_pipeline

ROOT = Path(__file__).resolve().parents[1]
ABLATION_METRICS_PATH = ROOT / "reports" / "hybrid_ablation_metrics.json"

DomainLiteral = Literal["auto", "customer-service", "kampus", "gaming", "umum"]
RegisterLiteral = Literal["cs_natural", "puebi_ketat"]


class NormalizeRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    text: str = Field(..., min_length=1, max_length=2000, description="Kalimat informal/bahasa gaul Indonesia.")
    domain: DomainLiteral = Field("auto", description="Domain target atau 'auto' untuk deteksi otomatis.")
    register_mode: RegisterLiteral = Field(
        "cs_natural",
        alias="register",
        description="Kebijakan campur kode: 'cs_natural' (baku natural) atau 'puebi_ketat' (Indonesiakan istilah asing).",
    )
    apply_guardrail: bool = Field(True, description="Aktifkan Neuro-Symbolic Hybrid Guardrail (E1/E4/E6/E7/E8).")
    backend: str | None = Field(None, description="Opsional: paksa backend ('ollama', 'llama_cpp', 'symbolic_hybrid').")


class BatchNormalizeRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[str] = Field(..., min_length=1, max_length=200, description="Daftar kalimat informal (maks 200 per request).")
    domain: DomainLiteral = Field("auto")
    register_mode: RegisterLiteral = Field("cs_natural", alias="register")
    apply_guardrail: bool = Field(True)
    backend: str | None = Field(None)


class AuditRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    source_text: str = Field(..., min_length=1, max_length=2000)
    candidate_output: str = Field(..., min_length=1, max_length=4000)
    domain: DomainLiteral = Field("auto")
    register_mode: RegisterLiteral = Field("cs_natural", alias="register")


app = FastAPI(
    title="BAKUIN API — Kelompok Ethereal",
    description=(
        "REST API Normalisasi & Audit Kebahasaan Indonesia (Neuro-Symbolic: "
        "Qwen2.5-3B-Instruct QLoRA + Domain-Aware Hybrid Guardrail + Entity Audit)."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, Any]:
    status = detect_active_backend()
    lexicon = load_slang_lexicon()
    return {
        "status": "ok",
        "project": "BAKUIN",
        "version": "2.0.0",
        "dataset_version": "v1.1-mit-clean",
        "lexicon_entries": len(lexicon),
        "backend": {
            "name": status.backend,
            "label": status.label,
            "model_name": status.model_name,
            "is_neural_llm": status.is_neural_llm,
            "details": status.details,
        },
    }


@app.post("/v1/normalize")
def normalize_single(payload: NormalizeRequest) -> dict[str, Any]:
    cleaned = payload.text.strip()
    if not cleaned:
        raise HTTPException(status_code=422, detail="Teks input tidak boleh kosong.")
    try:
        gen, hybrid = run_full_pipeline(
            cleaned,
            domain=payload.domain,
            register=payload.register_mode,
            apply_guardrail=payload.apply_guardrail,
            backend_override=payload.backend,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"Gagal memproses inferensi: {exc}") from exc

    data = hybrid.to_dict()
    data.update(
        {
            "raw_output": gen.text,
            "backend": gen.backend,
            "model_name": gen.model_name,
            "is_neural_llm": gen.is_neural_llm,
            "elapsed_seconds": round(gen.elapsed_seconds, 4),
            "tokens_per_second": round(gen.tokens_per_second, 2),
        }
    )
    return data


@app.post("/v1/batch")
def normalize_batch(payload: BatchNormalizeRequest) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    domain_counter: Counter[str] = Counter()
    entity_passes = 0
    loops_fixed = 0
    formality_before_sum = 0.0
    formality_after_sum = 0.0
    active_backend = ""

    for raw_item in payload.items:
        item = raw_item.strip()
        if not item:
            continue
        gen, hybrid = run_full_pipeline(
            item,
            domain=payload.domain,
            register=payload.register_mode,
            apply_guardrail=payload.apply_guardrail,
            backend_override=payload.backend,
        )
        active_backend = gen.backend
        domain_counter[hybrid.domain_resolved] += 1
        if hybrid.entity_audit.status == "PASS":
            entity_passes += 1
        if hybrid.repetition_loop_fixed:
            loops_fixed += 1
        formality_before_sum += hybrid.formality_before
        formality_after_sum += hybrid.formality_after

        entry = hybrid.to_dict()
        entry.update(
            {
                "raw_output": gen.text,
                "backend": gen.backend,
                "model_name": gen.model_name,
                "is_neural_llm": gen.is_neural_llm,
                "elapsed_seconds": round(gen.elapsed_seconds, 4),
            }
        )
        results.append(entry)

    if not results:
        raise HTTPException(status_code=422, detail="Semua item kosong.")

    n = len(results)
    return {
        "count": n,
        "backend": active_backend,
        "summary": {
            "avg_formality_before": round(formality_before_sum / n, 2),
            "avg_formality_after": round(formality_after_sum / n, 2),
            "avg_formality_gain": round((formality_after_sum - formality_before_sum) / n, 2),
            "entity_pass_rate_pct": round(entity_passes / n * 100.0, 2),
            "repetition_loops_fixed": loops_fixed,
            "domain_distribution": dict(domain_counter),
        },
        "results": results,
    }


@app.post("/v1/audit")
def audit_pair(payload: AuditRequest) -> dict[str, Any]:
    hybrid = apply_hybrid_guardrail(
        payload.source_text.strip(),
        payload.candidate_output.strip(),
        domain=payload.domain,
        register=payload.register_mode,
        lexicon=load_slang_lexicon(),
    )
    return hybrid.to_dict()


@app.get("/v1/benchmarks")
def benchmarks() -> dict[str, Any]:
    if not ABLATION_METRICS_PATH.exists():
        raise HTTPException(status_code=404, detail="reports/hybrid_ablation_metrics.json belum tersedia.")
    data = json.loads(ABLATION_METRICS_PATH.read_text(encoding="utf-8"))
    return {
        "dataset_version": "v1.1-mit-clean",
        "canonical_model": "Qwen2.5-3B-Instruct QLoRA v1 (checkpoint-200)",
        "ablation": data,
    }
