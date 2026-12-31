"""Multi-backend inference layer for BAKUIN (Ollama local, GGUF llama-cpp CPU/GPU, remote API, or transparent symbolic fallback)."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import requests

if __package__:
    from .hybrid_normalizer import (
        HybridResult,
        apply_hybrid_guardrail,
        load_slang_lexicon,
        symbolic_normalize,
    )
else:
    from hybrid_normalizer import (
        HybridResult,
        apply_hybrid_guardrail,
        load_slang_lexicon,
        symbolic_normalize,
    )

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "system_id.txt"
DEFAULT_NUM_PREDICT = 128


def normalize_ollama_host(raw_host: str | None) -> str:
    """Normalize OLLAMA_HOST values such as '0.0.0.0' into a valid client URL."""
    value = (raw_host or "").strip()
    if not value:
        return "http://127.0.0.1:11434"
    if "://" not in value:
        value = f"http://{value}"
    parsed = urlsplit(value)
    scheme = parsed.scheme or "http"
    hostname = parsed.hostname or "127.0.0.1"
    if hostname in {"0.0.0.0", "::"}:
        hostname = "127.0.0.1"
    port = parsed.port or 11434
    path = parsed.path.rstrip("/")
    return f"{scheme}://{hostname}:{port}{path}"


def load_system_prompt(path: Path = SYSTEM_PROMPT_PATH) -> str:
    return path.read_text(encoding="utf-8").strip()


@dataclass(frozen=True)
class BackendStatus:
    backend: str  # "ollama" | "llama_cpp" | "openai_compat" | "symbolic_hybrid"
    label: str
    model_name: str
    is_neural_llm: bool
    details: str


@dataclass(frozen=True)
class GenerationOutput:
    text: str
    elapsed_seconds: float
    eval_count: int
    tokens_per_second: float
    backend: str
    model_name: str
    is_neural_llm: bool


def _is_ollama_reachable(ollama_host: str, timeout: float = 1.5) -> bool:
    try:
        resp = requests.get(f"{normalize_ollama_host(ollama_host)}/api/tags", timeout=timeout)
        return resp.status_code == 200
    except Exception:  # noqa: BLE001
        return False


def _resolve_gguf_path() -> Path | None:
    explicit = os.getenv("GGUF_MODEL_PATH", "").strip()
    if explicit and Path(explicit).is_file():
        return Path(explicit)

    default_local = Path(__file__).resolve().parents[1] / "models" / "gguf" / "bakuin-tuned-q4_k_m.gguf"
    if default_local.is_file():
        return default_local

    hf_repo = os.getenv("HF_MODEL_REPO", "").strip()
    hf_file = os.getenv("HF_MODEL_FILE", "bakuin-tuned-q4_k_m.gguf").strip()
    if hf_repo:
        try:
            from huggingface_hub import hf_hub_download

            downloaded = hf_hub_download(
                repo_id=hf_repo,
                filename=hf_file,
                token=os.getenv("HF_TOKEN") or None,
            )
            return Path(downloaded)
        except Exception:  # noqa: BLE001
            return None
    return None


@lru_cache(maxsize=2)
def _load_llama_cpp_model(model_path: str) -> Any:
    from llama_cpp import Llama

    n_threads = int(os.getenv("LLAMA_THREADS", str(max(2, (os.cpu_count() or 2)))))
    n_ctx = int(os.getenv("LLAMA_N_CTX", "1024"))
    return Llama(
        model_path=model_path,
        n_ctx=n_ctx,
        n_threads=n_threads,
        verbose=False,
    )


def _llama_cpp_installed() -> bool:
    try:
        import llama_cpp  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


def detect_active_backend() -> BackendStatus:
    """Detect the highest-priority live inference backend available in this environment."""
    forced = os.getenv("BAKUIN_BACKEND", "").strip().lower()
    ollama_host = normalize_ollama_host(os.getenv("OLLAMA_HOST"))
    model_tuned = os.getenv("MODEL_TUNED", "bakuin-tuned")

    if forced in ("", "ollama") and _is_ollama_reachable(ollama_host):
        return BackendStatus(
            backend="ollama",
            label="Ollama Lokal (GGUF Q4_K_M)",
            model_name=model_tuned,
            is_neural_llm=True,
            details=f"Connected to {ollama_host}",
        )

    if forced in ("", "llama_cpp") and _llama_cpp_installed():
        gguf_path = _resolve_gguf_path()
        if gguf_path is not None:
            return BackendStatus(
                backend="llama_cpp",
                label="Fine-Tuned GGUF Q4_K_M (llama.cpp Live)",
                model_name=gguf_path.name,
                is_neural_llm=True,
                details=f"Loaded GGUF: {gguf_path.name}",
            )

    api_url = os.getenv("BAKUIN_API_URL", "").strip()
    if forced in ("", "openai_compat") and api_url:
        return BackendStatus(
            backend="openai_compat",
            label="Remote LLM API",
            model_name=os.getenv("BAKUIN_API_MODEL", model_tuned),
            is_neural_llm=True,
            details=f"Endpoint: {api_url}",
        )

    return BackendStatus(
        backend="symbolic_hybrid",
        label="Mode Simbolik (MIT Lexicon 3.506 + Hybrid Guardrail)",
        model_name="bakuin-symbolic-guardrail",
        is_neural_llm=False,
        details="Server Ollama/GGUF tidak aktif; menjalankan mode deterministik simbolik + guardrail.",
    )


def generate_with_backend(
    text: str,
    *,
    model: str | None = None,
    backend_override: str | None = None,
    domain: str = "auto",
    register: str = "cs_natural",
    system_prompt: str | None = None,
    timeout: int = 120,
) -> GenerationOutput:
    """Run raw inference on the active backend without fabricating LLM outputs."""
    prompt = system_prompt if system_prompt is not None else load_system_prompt()
    status = detect_active_backend()
    active_backend = backend_override or status.backend
    target_model = model or status.model_name

    if active_backend == "ollama":
        ollama_host = normalize_ollama_host(os.getenv("OLLAMA_HOST"))
        start = time.perf_counter()
        response = requests.post(
            f"{ollama_host}/api/chat",
            json={
                "model": target_model,
                "messages": [
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text},
                ],
                "stream": False,
                "options": {"temperature": 0, "num_predict": DEFAULT_NUM_PREDICT},
            },
            timeout=timeout,
        )
        response.raise_for_status()
        elapsed = time.perf_counter() - start
        payload: dict[str, Any] = response.json()
        content = str(payload.get("message", {}).get("content", "")).strip()
        eval_count = int(payload.get("eval_count") or 0)
        eval_duration_ns = int(payload.get("eval_duration") or 0)
        tps = (eval_count / (eval_duration_ns / 1e9)) if eval_count > 0 and eval_duration_ns > 0 else 0.0
        return GenerationOutput(
            text=content,
            elapsed_seconds=elapsed,
            eval_count=eval_count,
            tokens_per_second=tps,
            backend="ollama",
            model_name=target_model,
            is_neural_llm=True,
        )

    if active_backend == "llama_cpp":
        gguf_path = _resolve_gguf_path()
        if gguf_path is None:
            raise RuntimeError("GGUF model not found. Set GGUF_MODEL_PATH or HF_MODEL_REPO.")
        llm = _load_llama_cpp_model(str(gguf_path))
        start = time.perf_counter()
        result = llm.create_chat_completion(
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
            temperature=0.0,
            max_tokens=DEFAULT_NUM_PREDICT,
            stop=["<|im_end|>"],
        )
        elapsed = time.perf_counter() - start
        content = str(result["choices"][0]["message"]["content"]).strip()
        eval_count = int(result.get("usage", {}).get("completion_tokens") or len(content.split()))
        tps = eval_count / elapsed if elapsed > 0 else 0.0
        return GenerationOutput(
            text=content,
            elapsed_seconds=elapsed,
            eval_count=eval_count,
            tokens_per_second=tps,
            backend="llama_cpp",
            model_name=gguf_path.name,
            is_neural_llm=True,
        )

    if active_backend == "openai_compat":
        api_url = os.getenv("BAKUIN_API_URL", "").rstrip("/")
        api_key = os.getenv("BAKUIN_API_KEY", "").strip()
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        start = time.perf_counter()
        response = requests.post(
            f"{api_url}/chat/completions",
            headers=headers,
            json={
                "model": target_model,
                "messages": [
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text},
                ],
                "temperature": 0,
                "max_tokens": DEFAULT_NUM_PREDICT,
            },
            timeout=timeout,
        )
        response.raise_for_status()
        elapsed = time.perf_counter() - start
        payload = response.json()
        content = str(payload["choices"][0]["message"]["content"]).strip()
        eval_count = int(payload.get("usage", {}).get("completion_tokens") or len(content.split()))
        tps = eval_count / elapsed if elapsed > 0 else 0.0
        return GenerationOutput(
            text=content,
            elapsed_seconds=elapsed,
            eval_count=eval_count,
            tokens_per_second=tps,
            backend="openai_compat",
            model_name=target_model,
            is_neural_llm=True,
        )

    # Transparent deterministic symbolic fallback (never claims to be an LLM).
    start = time.perf_counter()
    symbolic = symbolic_normalize(text, domain=domain, register=register, lexicon=load_slang_lexicon())
    elapsed = time.perf_counter() - start
    return GenerationOutput(
        text=symbolic.final_text,
        elapsed_seconds=elapsed,
        eval_count=len(symbolic.final_text.split()),
        tokens_per_second=0.0,
        backend="symbolic_hybrid",
        model_name="bakuin-symbolic-guardrail",
        is_neural_llm=False,
    )


def run_full_pipeline(
    text: str,
    *,
    domain: str = "auto",
    register: str = "cs_natural",
    apply_guardrail: bool = True,
    backend_override: str | None = None,
    model: str | None = None,
) -> tuple[GenerationOutput, HybridResult]:
    """Run neural/symbolic generation followed by optional Neuro-Symbolic Hybrid Guardrail."""
    gen = generate_with_backend(
        text,
        model=model,
        backend_override=backend_override,
        domain=domain,
        register=register,
    )
    if apply_guardrail:
        hybrid = apply_hybrid_guardrail(
            text,
            gen.text,
            domain=domain,
            register=register,
            lexicon=load_slang_lexicon(),
        )
    else:
        hybrid = apply_hybrid_guardrail(
            text,
            gen.text,
            domain=domain,
            register="cs_natural",
            lexicon=load_slang_lexicon(),
        )
        # Preserve raw output verbatim when guardrail is disabled while still returning audit metrics.
        hybrid = HybridResult(
            source_text=hybrid.source_text,
            raw_candidate=gen.text,
            final_text=gen.text,
            domain_requested=domain,
            domain_resolved=hybrid.domain_resolved,
            register=register,
            guardrails_triggered=["guardrail_disabled"],
            replacements=[],
            repetition_loop_fixed=False,
            entity_audit=hybrid.entity_audit,
            formality_before=hybrid.formality_before,
            formality_after=hybrid.formality_after,
        )
    return gen, hybrid
