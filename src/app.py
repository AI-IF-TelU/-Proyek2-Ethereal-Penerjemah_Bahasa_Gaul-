"""Streamlit demo: translate Indonesian slang to formal Indonesian locally via Ollama."""

from __future__ import annotations

import difflib
import html
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import requests
import streamlit as st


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


OLLAMA_HOST = normalize_ollama_host(os.getenv("OLLAMA_HOST"))
MODEL_BASE = os.getenv("MODEL_BASE", "bakuin-base")
MODEL_TUNED = os.getenv("MODEL_TUNED", "bakuin-tuned")
SYSTEM_PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "system_id.txt"
DEFAULT_NUM_PREDICT = 128

EXAMPLE_INPUTS: dict[str, str] = {
    "Customer Service": "min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org",
    "Percakapan Umum": "gw tadi gak sengaja liat story lo, ternyata lo lagi di Bandung ya?",
    "Kampus": "kak jadwal kuliah pengganti bsk jd jam brp ya, aku blm dpt infonya nih",
    "Gaming": "jaringan gw lg lag parah bgt pas main game, jd kalah terus deh",
}

CUSTOM_CSS = """
<style>
  [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
    visibility: hidden;
    height: 0;
  }
  .block-container {
    max-width: 980px;
    padding-top: 2rem;
    padding-bottom: 2.5rem;
  }
  .bakuin-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 0.25rem;
  }
  .bakuin-title {
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin: 0;
  }
  .bakuin-pill {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: rgba(148, 163, 184, 0.12);
    white-space: nowrap;
  }
  .bakuin-sub {
    opacity: 0.78;
    font-size: 0.95rem;
    margin: 0 0 1.25rem 0;
  }
  .result-card {
    border-radius: 12px;
    padding: 1.1rem 1.2rem;
    border: 1px solid rgba(148, 163, 184, 0.28);
    background: rgba(148, 163, 184, 0.06);
    min-height: 156px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 0.9rem;
  }
  .result-card.tuned {
    border-color: rgba(16, 185, 129, 0.55);
    background: rgba(16, 185, 129, 0.08);
  }
  .result-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
  }
  .result-label {
    font-size: 0.9rem;
    font-weight: 700;
    letter-spacing: 0.01em;
  }
  .result-badge {
    font-size: 0.74rem;
    font-family: monospace;
    padding: 2px 8px;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.3);
    opacity: 0.85;
  }
  .result-card.tuned .result-badge {
    border-color: rgba(16, 185, 129, 0.5);
    color: #10b981;
  }
  .result-body {
    font-size: 1.02rem;
    line-height: 1.6;
    margin: 0;
  }
  .result-meta {
    font-size: 0.8rem;
    opacity: 0.72;
    border-top: 1px solid rgba(148, 163, 184, 0.18);
    padding-top: 0.55rem;
    display: flex;
    gap: 1rem;
  }
  .diff-heading {
    font-size: 1.5rem;
    font-weight: 700;
    margin: 1.75rem 0 0.65rem 0;
  }
  .diff-box {
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    border: 1px solid rgba(148, 163, 184, 0.24);
    background: rgba(148, 163, 184, 0.05);
    line-height: 1.85;
    font-size: 0.96rem;
  }
  .diff-del {
    background: rgba(239, 68, 68, 0.18);
    border: 1px solid rgba(239, 68, 68, 0.35);
    text-decoration: line-through;
    padding: 1px 6px;
    border-radius: 5px;
  }
  .diff-add {
    background: rgba(16, 185, 129, 0.20);
    border: 1px solid rgba(16, 185, 129, 0.42);
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 5px;
  }
</style>
"""


@dataclass(frozen=True)
class InferenceResult:
    text: str
    elapsed_seconds: float
    eval_count: int = 0
    tokens_per_second: float = 0.0


def load_system_prompt(path: Path = SYSTEM_PROMPT_PATH) -> str:
    return path.read_text(encoding="utf-8").strip()


def generate(
    model: str,
    text: str,
    *,
    ollama_host: str = OLLAMA_HOST,
    system_prompt: str | None = None,
    timeout: int = 120,
) -> InferenceResult:
    prompt = system_prompt if system_prompt is not None else load_system_prompt()
    base_url = normalize_ollama_host(ollama_host)
    start = time.perf_counter()
    response = requests.post(
        f"{base_url}/api/chat",
        json={
            "model": model,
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
    return InferenceResult(
        text=content,
        elapsed_seconds=elapsed,
        eval_count=eval_count,
        tokens_per_second=tps,
    )


def build_word_diff_html(source: str, target: str) -> str:
    """Render an HTML-escaped word-level diff between source and target."""
    src_tokens = source.split()
    tgt_tokens = target.split()
    matcher = difflib.SequenceMatcher(a=src_tokens, b=tgt_tokens)
    parts: list[str] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            parts.append(html.escape(" ".join(tgt_tokens[j1:j2])))
        elif tag == "delete":
            removed = html.escape(" ".join(src_tokens[i1:i2]))
            parts.append(f'<span class="diff-del">{removed}</span>')
        elif tag == "insert":
            added = html.escape(" ".join(tgt_tokens[j1:j2]))
            parts.append(f'<span class="diff-add">{added}</span>')
        elif tag == "replace":
            removed = html.escape(" ".join(src_tokens[i1:i2]))
            added = html.escape(" ".join(tgt_tokens[j1:j2]))
            parts.append(
                f'<span class="diff-del">{removed}</span> '
                f'<span class="diff-add">{added}</span>'
            )

    return " ".join(part for part in parts if part)


def _render_result_card(title: str, model_name: str, result: InferenceResult, *, is_tuned: bool) -> None:
    variant_class = "tuned" if is_tuned else "base"
    tps_label = f"{result.tokens_per_second:.1f} tok/s" if result.tokens_per_second > 0 else "—"
    card_html = (
        f'<div class="result-card {variant_class}">'
        f'  <div>'
        f'    <div class="result-head">'
        f'      <span class="result-label">{html.escape(title)}</span>'
        f'      <span class="result-badge">{html.escape(model_name)}</span>'
        f'    </div>'
        f'    <p class="result-body">{html.escape(result.text)}</p>'
        f'  </div>'
        f'  <div class="result-meta">'
        f'    <span>Latensi: <strong>{result.elapsed_seconds:.2f} detik</strong></span>'
        f'    <span>Kecepatan: <strong>{tps_label}</strong></span>'
        f'  </div>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(page_title="BAKUIN — Kelompok Ethereal", page_icon="🇮🇩", layout="wide")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.markdown(
        '<div class="bakuin-header">'
        '  <h1 class="bakuin-title">BAKUIN</h1>'
        '  <span class="bakuin-pill">100% Lokal · Ollama Q4_K_M</span>'
        '</div>'
        '<p class="bakuin-sub">Penerjemah bahasa Indonesia informal/gaul ke bahasa Indonesia baku — Kelompok Ethereal</p>',
        unsafe_allow_html=True,
    )

    if "input_text" not in st.session_state:
        st.session_state["input_text"] = EXAMPLE_INPUTS["Customer Service"]

    btn_cols = st.columns(len(EXAMPLE_INPUTS))
    for col, (label, sample) in zip(btn_cols, EXAMPLE_INPUTS.items()):
        if col.button(label, use_container_width=True):
            st.session_state["input_text"] = sample

    text = st.text_area(
        "Kalimat informal / bahasa gaul",
        key="input_text",
        height=100,
        placeholder="Ketik kalimat bahasa gaul di sini...",
    )

    word_count = len(text.split()) if text.strip() else 0
    action_col, toggle_col, meta_col = st.columns([2, 2.5, 1.5], vertical_alignment="center")
    submit = action_col.button("Terjemahkan", type="primary", use_container_width=True)
    compare_base = toggle_col.toggle("Bandingkan dengan Base Model", value=True)
    meta_col.caption(f"{word_count} kata · {len(text)} karakter")

    if submit:
        cleaned = text.strip()
        if not cleaned:
            st.warning("Isi kalimat terlebih dahulu.")
            return

        base_result: InferenceResult | None = None
        tuned_result: InferenceResult | None = None

        if compare_base:
            col_base, col_tuned = st.columns(2, gap="medium")
            with col_base:
                with st.spinner(f"Memproses {MODEL_BASE}..."):
                    try:
                        base_result = generate(MODEL_BASE, cleaned)
                        _render_result_card("Base Model (Sebelum Fine-tune)", MODEL_BASE, base_result, is_tuned=False)
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Gagal memanggil `{MODEL_BASE}`: {exc}")

            with col_tuned:
                with st.spinner(f"Memproses {MODEL_TUNED}..."):
                    try:
                        tuned_result = generate(MODEL_TUNED, cleaned)
                        _render_result_card("Fine-tuned (BAKUIN)", MODEL_TUNED, tuned_result, is_tuned=True)
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Gagal memanggil `{MODEL_TUNED}`: {exc}")
        else:
            with st.spinner(f"Memproses {MODEL_TUNED}..."):
                try:
                    tuned_result = generate(MODEL_TUNED, cleaned)
                    _render_result_card("Hasil Bahasa Baku (BAKUIN)", MODEL_TUNED, tuned_result, is_tuned=True)
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Gagal memanggil `{MODEL_TUNED}`: {exc}")

        if tuned_result is not None:
            st.markdown('<div class="diff-heading">Perbandingan Perubahan</div>', unsafe_allow_html=True)
            if compare_base and base_result is not None:
                tab_in, tab_base = st.tabs(["Input → Fine-tuned", "Base → Fine-tuned"])
                with tab_in:
                    st.markdown(
                        f'<div class="diff-box">{build_word_diff_html(cleaned, tuned_result.text)}</div>',
                        unsafe_allow_html=True,
                    )
                with tab_base:
                    st.markdown(
                        f'<div class="diff-box">{build_word_diff_html(base_result.text, tuned_result.text)}</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    f'<div class="diff-box">{build_word_diff_html(cleaned, tuned_result.text)}</div>',
                    unsafe_allow_html=True,
                )


if __name__ == "__main__":
    main()
