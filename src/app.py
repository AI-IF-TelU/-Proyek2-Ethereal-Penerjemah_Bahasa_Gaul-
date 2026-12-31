"""Streamlit web application for BAKUIN: Neuro-Symbolic Indonesian Slang -> Formal Normalizer.

Supports both 100% local Ollama deployment (side-by-side Base vs Fine-tuned) and
public cloud deployment (Hugging Face Spaces with live GGUF Q4_K_M via llama.cpp,
or transparent deterministic symbolic fallback when no LLM server is attached).
"""

from __future__ import annotations

import csv
import difflib
import html
import io
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests
import streamlit as st

if __package__:
    from .hybrid_normalizer import (
        SUPPORTED_DOMAINS,
        SUPPORTED_REGISTERS,
        HybridResult,
        apply_hybrid_guardrail,
        load_slang_lexicon,
    )
    from .llm_backend import (
        DEFAULT_NUM_PREDICT,
        SYSTEM_PROMPT_PATH,
        detect_active_backend,
        generate_with_backend,
        load_system_prompt,
        normalize_ollama_host,
    )
else:
    from hybrid_normalizer import (
        SUPPORTED_DOMAINS,
        SUPPORTED_REGISTERS,
        HybridResult,
        apply_hybrid_guardrail,
        load_slang_lexicon,
    )
    from llm_backend import (
        DEFAULT_NUM_PREDICT,
        SYSTEM_PROMPT_PATH,
        detect_active_backend,
        generate_with_backend,
        load_system_prompt,
        normalize_ollama_host,
    )

ROOT = Path(__file__).resolve().parents[1]
EVAL_CSV_PATH = ROOT / "reports" / "eval_predictions.csv"
ABLATION_JSON_PATH = ROOT / "reports" / "hybrid_ablation_metrics.json"

OLLAMA_HOST = normalize_ollama_host(os.getenv("OLLAMA_HOST"))
MODEL_BASE = os.getenv("MODEL_BASE", "bakuin-base")
MODEL_TUNED = os.getenv("MODEL_TUNED", "bakuin-tuned")

EXAMPLE_INPUTS: dict[str, dict[str, str]] = {
    "Customer Service": {
        "text": "min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org",
        "domain": "customer-service",
    },
    "Gaming (Ambiguitas min 1)": {
        "text": "ayo mabar skrng, masih min 1 mau push rank nich",
        "domain": "gaming",
    },
    "Kampus (Unseen Slang)": {
        "text": "kata dospem dl revisi matkul besok, gw msh nunggu acc asdos nih",
        "domain": "kampus",
    },
    "Percakapan Umum": {
        "text": "gw tadi gak sengaja liat story lo, ternyata lo lagi di Bandung ya?",
        "domain": "umum",
    },
}

SAMPLE_BATCH_LINES: list[str] = [
    "min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org",
    "saya barusan ditrf sama kakak ke rek bca saya tapi kok ga masuk ya min, mohon solusinya",
    "halo admin, mohon dicek untuk paket no resi 3 sudah 3 hari masih disitu2 aja urgent",
    "ayo mabar skrng, masih min 1 mau push rank nich",
    "gw balik dulu ke base mao beli item duls, dikit lagi gold gw cukup",
    "kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap",
    "rapat hima nanti bahas proker doang atau sekalian anggarannya?",
    "jobdesc tiap divisi panitia masih ngambang, siapa yg ngurus perlengkapan?",
    "gw masih di waiting list kls statistik, gk nentu bakal dapet kursi",
    "sinyal di kosan lagi lag parah nih, ping gw merah mulu wak",
]

DOMAIN_LABELS: dict[str, str] = {
    "auto": "Auto-Deteksi Domain",
    "customer-service": "Customer Service (CS)",
    "kampus": "Kampus / Akademik",
    "gaming": "Gaming / Esports",
    "umum": "Percakapan Umum",
}

REGISTER_LABELS: dict[str, str] = {
    "cs_natural": "Baku Natural (Pertahankan istilah digital umum)",
    "puebi_ketat": "PUEBI / EYD V Ketat (Indonesiakan campur kode asing)",
}

CUSTOM_CSS = """
<style>
  [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
    visibility: hidden;
    height: 0;
  }
  .block-container {
    max-width: 1080px;
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
  }
  .bakuin-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
    margin-bottom: 0.25rem;
  }
  .bakuin-title {
    font-size: 2.05rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 0;
  }
  .bakuin-pill {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 999px;
    border: 1px solid rgba(16, 185, 129, 0.45);
    background: rgba(16, 185, 129, 0.12);
    white-space: nowrap;
  }
  .bakuin-pill.symbolic {
    border-color: rgba(245, 158, 11, 0.55);
    background: rgba(245, 158, 11, 0.14);
  }
  .bakuin-sub {
    opacity: 0.82;
    font-size: 0.96rem;
    margin: 0 0 1.2rem 0;
  }
  .result-card {
    border-radius: 12px;
    padding: 1.1rem 1.2rem;
    border: 1px solid rgba(148, 163, 184, 0.28);
    background: rgba(148, 163, 184, 0.06);
    min-height: 158px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 0.85rem;
  }
  .result-card.tuned {
    border-color: rgba(16, 185, 129, 0.58);
    background: rgba(16, 185, 129, 0.08);
  }
  .result-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    flex-wrap: wrap;
  }
  .result-label {
    font-size: 0.92rem;
    font-weight: 700;
  }
  .result-badge {
    font-size: 0.74rem;
    font-family: monospace;
    padding: 2px 8px;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.3);
    opacity: 0.9;
  }
  .result-card.tuned .result-badge {
    border-color: rgba(16, 185, 129, 0.5);
    color: #10b981;
  }
  .result-body {
    font-size: 1.03rem;
    line-height: 1.62;
    margin: 0.35rem 0 0 0;
  }
  .result-meta {
    font-size: 0.8rem;
    opacity: 0.76;
    border-top: 1px solid rgba(148, 163, 184, 0.18);
    padding-top: 0.55rem;
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
  }
  .diff-heading {
    font-size: 1.25rem;
    font-weight: 700;
    margin: 1.4rem 0 0.55rem 0;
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


def generate(
    model: str,
    text: str,
    *,
    ollama_host: str = OLLAMA_HOST,
    system_prompt: str | None = None,
    timeout: int = 120,
) -> InferenceResult:
    """Direct Ollama /api/chat helper (kept compatible with T-007 test suite)."""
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


def _render_result_card(
    title: str,
    model_name: str,
    text: str,
    elapsed_seconds: float,
    tokens_per_second: float,
    *,
    is_tuned: bool,
) -> None:
    variant_class = "tuned" if is_tuned else "base"
    tps_label = f"{tokens_per_second:.1f} tok/s" if tokens_per_second > 0 else "—"
    card_html = (
        f'<div class="result-card {variant_class}">'
        f'  <div>'
        f'    <div class="result-head">'
        f'      <span class="result-label">{html.escape(title)}</span>'
        f'      <span class="result-badge">{html.escape(model_name)}</span>'
        f'    </div>'
        f'    <p class="result-body">{html.escape(text)}</p>'
        f'  </div>'
        f'  <div class="result-meta">'
        f'    <span>Latensi: <strong>{elapsed_seconds:.2f} detik</strong></span>'
        f'    <span>Kecepatan: <strong>{tps_label}</strong></span>'
        f'  </div>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)


@st.cache_data
def _load_eval_predictions() -> list[dict[str, str]]:
    if not EVAL_CSV_PATH.exists():
        return []
    with EVAL_CSV_PATH.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


@st.cache_data
def _load_ablation_metrics() -> dict[str, Any]:
    if not ABLATION_JSON_PATH.exists():
        return {}
    return json.loads(ABLATION_JSON_PATH.read_text(encoding="utf-8"))


def _render_audit_panel(hybrid: HybridResult) -> None:
    m1, m2, m3, m4 = st.columns(4)
    delta_f = hybrid.formality_after - hybrid.formality_before
    m1.metric("Domain Terdeteksi", hybrid.domain_resolved)
    m2.metric("Skor Kebakuan (Heuristik)", f"{hybrid.formality_after:.1f}/100", f"{delta_f:+.1f}")
    m3.metric("Audit Entitas (E4)", hybrid.entity_audit.status)
    m4.metric("Perbaikan Guardrail", str(len(hybrid.replacements)))

    if hybrid.entity_audit.status == "WARN":
        st.warning(
            f"Entitas input berpotensi hilang/berubah: {', '.join(hybrid.entity_audit.missing_entities)}"
        )

    if hybrid.replacements:
        with st.expander(f"Lihat Penjelasan {len(hybrid.replacements)} Perubahan Guardrail / Slang", expanded=True):
            rows = [
                {"Asal": rep.source, "Padanan Baku": rep.replacement, "Aturan / Alasan": rep.reason}
                for rep in hybrid.replacements
            ]
            st.table(rows)
    else:
        st.caption(f"Guardrail aktif: `{', '.join(hybrid.guardrails_triggered)}`")


def _render_tab_translator(backend_status: Any) -> None:
    if "input_text" not in st.session_state:
        st.session_state["input_text"] = EXAMPLE_INPUTS["Customer Service"]["text"]
    if "selected_domain" not in st.session_state:
        st.session_state["selected_domain"] = "auto"

    st.caption("Pilih contoh cepat lintas domain untuk menguji ambiguitas konteks:")
    btn_cols = st.columns(len(EXAMPLE_INPUTS))
    for col, (label, spec) in zip(btn_cols, EXAMPLE_INPUTS.items()):
        if col.button(label, use_container_width=True):
            st.session_state["input_text"] = spec["text"]
            st.session_state["selected_domain"] = "auto"

    text = st.text_area(
        "Kalimat informal / bahasa gaul",
        key="input_text",
        height=105,
        placeholder="Ketik kalimat bahasa gaul Indonesia di sini...",
    )

    c1, c2, c3 = st.columns([1.4, 1.8, 1.2])
    domain = c1.selectbox(
        "Mode Domain",
        options=list(SUPPORTED_DOMAINS),
        format_func=lambda d: DOMAIN_LABELS[d],
        key="selected_domain",
    )
    register = c2.selectbox(
        "Kebijakan Campur Kode / Register",
        options=list(SUPPORTED_REGISTERS),
        format_func=lambda r: REGISTER_LABELS[r],
    )
    apply_guard = c3.toggle("Hybrid Guardrail", value=True, help="Aktifkan disambiguasi domain, EYD V, anti-loop E8 & audit entitas.")

    word_count = len(text.split()) if text.strip() else 0
    action_col, toggle_col, meta_col = st.columns([2, 2.5, 1.5], vertical_alignment="center")
    submit = action_col.button("Terjemahkan & Audit", type="primary", use_container_width=True)
    compare_base = toggle_col.toggle(
        "Bandingkan dengan Base Model (Ollama)",
        value=(backend_status.backend == "ollama"),
        disabled=(backend_status.backend != "ollama"),
    )
    meta_col.caption(f"{word_count} kata · {len(text)} karakter")

    if not submit:
        return

    cleaned = text.strip()
    if not cleaned:
        st.warning("Isi kalimat terlebih dahulu.")
        return

    lexicon = load_slang_lexicon()
    base_res: InferenceResult | None = None
    raw_tuned_text = ""
    tuned_elapsed = 0.0
    tuned_tps = 0.0
    active_model_label = backend_status.model_name

    if compare_base and backend_status.backend == "ollama":
        col_base, col_tuned = st.columns(2, gap="medium")
        with col_base:
            with st.spinner(f"Memproses {MODEL_BASE}..."):
                try:
                    base_res = generate(MODEL_BASE, cleaned)
                    _render_result_card(
                        "Base Model (Sebelum Fine-tune)",
                        MODEL_BASE,
                        base_res.text,
                        base_res.elapsed_seconds,
                        base_res.tokens_per_second,
                        is_tuned=False,
                    )
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Gagal memanggil `{MODEL_BASE}`: {exc}")

        with col_tuned:
            with st.spinner(f"Memproses {MODEL_TUNED}..."):
                try:
                    gen = generate_with_backend(cleaned, model=MODEL_TUNED, domain=domain, register=register)
                    raw_tuned_text = gen.text
                    tuned_elapsed = gen.elapsed_seconds
                    tuned_tps = gen.tokens_per_second
                    active_model_label = gen.model_name
                    hybrid = apply_hybrid_guardrail(cleaned, raw_tuned_text, domain=domain, register=register, lexicon=lexicon) if apply_guard else None
                    final_out = hybrid.final_text if hybrid else raw_tuned_text
                    _render_result_card(
                        "BAKUIN Hybrid (Fine-tuned + Guardrail)" if apply_guard else "Fine-tuned (BAKUIN)",
                        active_model_label,
                        final_out,
                        tuned_elapsed,
                        tuned_tps,
                        is_tuned=True,
                    )
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Gagal memanggil `{MODEL_TUNED}`: {exc}")
                    return
    else:
        with st.spinner(f"Memproses dengan {backend_status.label}..."):
            try:
                gen = generate_with_backend(cleaned, domain=domain, register=register)
                raw_tuned_text = gen.text
                tuned_elapsed = gen.elapsed_seconds
                tuned_tps = gen.tokens_per_second
                active_model_label = gen.model_name
                hybrid = apply_hybrid_guardrail(cleaned, raw_tuned_text, domain=domain, register=register, lexicon=lexicon) if apply_guard else None
                final_out = hybrid.final_text if hybrid else raw_tuned_text
                title = (
                    "Hasil BAKUIN Neuro-Symbolic (Live GGUF + Guardrail)"
                    if gen.is_neural_llm and apply_guard
                    else ("Hasil BAKUIN (Live LLM)" if gen.is_neural_llm else "Hasil Mode Simbolik (Lexicon + Guardrail)")
                )
                _render_result_card(title, active_model_label, final_out, tuned_elapsed, tuned_tps, is_tuned=True)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Gagal memproses: {exc}")
                return

    audit_obj = apply_hybrid_guardrail(cleaned, raw_tuned_text, domain=domain, register=register, lexicon=lexicon)
    shown_text = audit_obj.final_text if apply_guard else raw_tuned_text

    st.markdown('<div class="diff-heading">Audit Kebahasaan & Entitas</div>', unsafe_allow_html=True)
    _render_audit_panel(audit_obj)

    st.markdown('<div class="diff-heading">Perbandingan Perubahan Kata</div>', unsafe_allow_html=True)
    tabs_labels = ["Input → Hasil Akhir"]
    if apply_guard and raw_tuned_text != shown_text:
        tabs_labels.append("LLM Mentah → +Hybrid Guardrail")
    if base_res is not None:
        tabs_labels.append("Base → BAKUIN")

    diff_tabs = st.tabs(tabs_labels)
    with diff_tabs[0]:
        st.markdown(
            f'<div class="diff-box">{build_word_diff_html(cleaned, shown_text)}</div>',
            unsafe_allow_html=True,
        )
    idx = 1
    if apply_guard and raw_tuned_text != shown_text:
        with diff_tabs[idx]:
            st.markdown(
                f'<div class="diff-box">{build_word_diff_html(raw_tuned_text, shown_text)}</div>',
                unsafe_allow_html=True,
            )
        idx += 1
    if base_res is not None:
        with diff_tabs[idx]:
            st.markdown(
                f'<div class="diff-box">{build_word_diff_html(base_res.text, shown_text)}</div>',
                unsafe_allow_html=True,
            )


def _render_tab_batch(backend_status: Any) -> None:
    st.subheader("Batch Normalizer untuk Log Customer Service, Tiket & Riset")
    st.write(
        "Unggah berkas `.csv` atau `.txt` (maksimal 100 baris per sesi web) untuk menormalisasi "
        "banyak kalimat sekaligus beserta laporan audit entitas dan skor kebakuan."
    )

    col_d, col_r = st.columns(2)
    batch_domain = col_d.selectbox(
        "Domain Batch",
        options=list(SUPPORTED_DOMAINS),
        format_func=lambda d: DOMAIN_LABELS[d],
        key="batch_domain",
    )
    batch_register = col_r.selectbox(
        "Register Batch",
        options=list(SUPPORTED_REGISTERS),
        format_func=lambda r: REGISTER_LABELS[r],
        key="batch_register",
    )

    uploaded = st.file_uploader("Unggah file CSV atau TXT", type=["csv", "txt"])
    use_sample = st.button("Muat 10 Contoh Tiket Multi-Domain (CS, Kampus, Gaming)")

    if use_sample:
        st.session_state["batch_lines"] = SAMPLE_BATCH_LINES

    lines: list[str] = st.session_state.get("batch_lines", [])
    if uploaded is not None:
        raw_bytes = uploaded.getvalue().decode("utf-8-sig", errors="replace")
        if uploaded.name.lower().endswith(".csv"):
            reader = list(csv.DictReader(io.StringIO(raw_bytes)))
            if reader:
                cols = list(reader[0].keys())
                chosen_col = st.selectbox("Pilih kolom teks informal", options=cols)
                lines = [str(row.get(chosen_col, "")).strip() for row in reader if str(row.get(chosen_col, "")).strip()]
        else:
            lines = [ln.strip() for ln in raw_bytes.splitlines() if ln.strip()]
        lines = lines[:100]
        st.session_state["batch_lines"] = lines

    if lines:
        st.info(f"{len(lines)} kalimat siap diproses (backend aktif: `{backend_status.label}`).")
        if st.button("Jalankan Batch Normalisasi", type="primary"):
            lexicon = load_slang_lexicon()
            progress = st.progress(0.0)
            output_rows: list[dict[str, Any]] = []
            for idx, item in enumerate(lines, start=1):
                gen = generate_with_backend(item, domain=batch_domain, register=batch_register)
                hyb = apply_hybrid_guardrail(item, gen.text, domain=batch_domain, register=batch_register, lexicon=lexicon)
                output_rows.append(
                    {
                        "no": idx,
                        "domain_terdeteksi": hyb.domain_resolved,
                        "input_informal": item,
                        "output_baku": hyb.final_text,
                        "kebakuan_awal": hyb.formality_before,
                        "kebakuan_akhir": hyb.formality_after,
                        "audit_entitas": hyb.entity_audit.status,
                        "guardrail": ", ".join(hyb.guardrails_triggered),
                    }
                )
                progress.progress(idx / len(lines))

            st.session_state["batch_results"] = output_rows

    results = st.session_state.get("batch_results")
    if results:
        avg_before = sum(r["kebakuan_awal"] for r in results) / len(results)
        avg_after = sum(r["kebakuan_akhir"] for r in results) / len(results)
        ent_pass = sum(1 for r in results if r["audit_entitas"] == "PASS") / len(results) * 100.0
        k1, k2, k3 = st.columns(3)
        k1.metric("Total Diproses", len(results))
        k2.metric("Rata-rata Kebakuan", f"{avg_after:.1f}/100", f"{avg_after - avg_before:+.1f}")
        k3.metric("Entity Pass Rate", f"{ent_pass:.1f}%")

        st.dataframe(results, use_container_width=True, hide_index=True)

        csv_buf = io.StringIO()
        writer = csv.DictWriter(csv_buf, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

        dl1, dl2 = st.columns(2)
        dl1.download_button(
            "Unduh Hasil CSV",
            data=csv_buf.getvalue().encode("utf-8"),
            file_name="bakuin_batch_results.csv",
            mime="text/csv",
            use_container_width=True,
        )
        dl2.download_button(
            "Unduh Laporan Audit JSON",
            data=json.dumps(results, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="bakuin_batch_audit.json",
            mime="application/json",
            use_container_width=True,
        )


def _render_tab_explorer() -> None:
    st.subheader("Benchmark Terkunci (442 Test Cases) & Ablasi Hybrid Guardrail")
    ablation = _load_ablation_metrics()
    if ablation:
        summary_rows = []
        mapping = [
            ("valid_v1", "valid (CS)"),
            ("test_indomain", "test_indomain (CS)"),
            ("test_ood", "test_ood (Gabungan)"),
            ("test_ood_kampus", "test_ood (Kampus)"),
            ("test_ood_gaming", "test_ood (Gaming)"),
        ]
        for key, label in mapping:
            if key not in ablation:
                continue
            s = ablation[key]
            summary_rows.append(
                {
                    "Split / Domain": label,
                    "n": s["count"],
                    "Dictionary chrF++": s["dictionary"]["chrf_pp"],
                    "Base Qwen 3B chrF++": s["base"]["chrf_pp"],
                    "QLoRA v1 chrF++": s["tuned_v1"]["chrf_pp"],
                    "BAKUIN Hybrid chrF++": s["tuned_v1_hybrid_domain"]["chrf_pp"],
                    "Delta Hybrid vs v1": round(
                        s["tuned_v1_hybrid_domain"]["chrf_pp"] - s["tuned_v1"]["chrf_pp"], 2
                    ),
                    "Entity Pass (%)": s["tuned_v1_hybrid_domain"]["entity_pass_rate"],
                }
            )
        st.dataframe(summary_rows, use_container_width=True, hide_index=True)

    rows = _load_eval_predictions()
    if not rows:
        st.info("File `reports/eval_predictions.csv` tidak ditemukan.")
        return

    f1, f2, f3 = st.columns([1.2, 1.2, 2.0])
    split_filter = f1.selectbox("Split", options=["Semua", "test_indomain", "test_ood"])
    domain_filter = f2.selectbox("Domain", options=["Semua", "customer-service", "kampus", "gaming"])
    query = f3.text_input("Cari kata kunci / ID (mis. ood-0001, dospem, resi)")

    filtered = [
        r
        for r in rows
        if (split_filter == "Semua" or r["split"] == split_filter)
        and (domain_filter == "Semua" or r["domain"] == domain_filter)
        and (not query.strip() or query.strip().lower() in (r["id"] + " " + r["input"] + " " + r["tuned_output"]).lower())
    ]

    st.caption(f"Menampilkan {min(len(filtered), 50)} dari {len(filtered)} sampel cocok (total dataset uji: {len(rows)}).")
    lexicon = load_slang_lexicon()
    display_rows = []
    for r in filtered[:50]:
        hyb = apply_hybrid_guardrail(r["input"], r["tuned_output"], domain=r["domain"], register="cs_natural", lexicon=lexicon)
        display_rows.append(
            {
                "ID": r["id"],
                "Domain": r["domain"],
                "Input Informal": r["input"],
                "Base Qwen 3B": r["base_output"],
                "QLoRA v1": r["tuned_output"],
                "BAKUIN Hybrid": hyb.final_text,
                "Reference": r["reference"],
            }
        )
    st.dataframe(display_rows, use_container_width=True, hide_index=True)


def _render_tab_api_and_info() -> None:
    st.subheader("REST API (FastAPI) & Arsitektur Deployment Publik")
    st.markdown(
        """
BAKUIN dirancang agar dapat dijalankan di **dua mode deployment** tanpa perubahan kontrak prompt:
1. **Deployment Publik (Hugging Face Spaces — Docker 16 GB RAM CPU):** memuat `bakuin-tuned-q4_k_m.gguf` via `llama-cpp-python` (atau mode simbolik transparan bila bobot belum terpasang) sehingga dapat diakses langsung oleh publik lewat browser.
2. **Deployment 100% Lokal (Ollama + RTX 3050 6GB):** inferensi warm **0,27–0,66 detik (~72 tok/s)** tanpa internet.

Untuk integrasi ke sistem helpdesk, ticketing CS, atau pipeline NLP, jalankan FastAPI REST API:
"""
    )
    st.code("uvicorn src.api:app --host 0.0.0.0 --port 8000", language="bash")
    st.code(
        """curl -X POST http://127.0.0.1:8000/v1/normalize \\
  -H "Content-Type: application/json" \\
  -d '{"text": "ayo mabar skrng, masih min 1 mau push rank nich", "domain": "gaming", "register": "cs_natural"}'""",
        language="bash",
    )
    st.markdown(
        """
**Endpoint tersedia (OpenAPI Swagger otomatis di `/docs`):**
- `GET /health` — status backend aktif, versi dataset (`v1.1-mit-clean`), dan jumlah entri kamus MIT (`3.506`).
- `POST /v1/normalize` — normalisasi 1 kalimat + domain disambiguation + audit entitas & kebakuan.
- `POST /v1/batch` — normalisasi massal hingga 200 kalimat sekaligus + ringkasan metrik kualitas.
- `POST /v1/audit` — audit kebahasaan & integritas entitas mandiri untuk pasangan teks apa pun.
- `GET /v1/benchmarks` — metrik evaluasi terkunci & ablasi Neuro-Symbolic Hybrid Guardrail.
"""
    )


def main() -> None:
    st.set_page_config(page_title="BAKUIN — Kelompok Ethereal", page_icon="🇮🇩", layout="wide")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    backend_status = detect_active_backend()
    pill_class = "bakuin-pill" if backend_status.is_neural_llm else "bakuin-pill symbolic"

    st.markdown(
        f'<div class="bakuin-header">'
        f'  <h1 class="bakuin-title">BAKUIN v2 · Neuro-Symbolic Normalizer</h1>'
        f'  <span class="{pill_class}">{html.escape(backend_status.label)}</span>'
        f'</div>'
        f'<p class="bakuin-sub">Sistem Normalisasi & Audit Kebahasaan Indonesia Multi-Domain '
        f'(Qwen2.5-3B QLoRA + Domain-Aware Hybrid Guardrail + Batch CS + REST API) — Kelompok Ethereal</p>',
        unsafe_allow_html=True,
    )

    if not backend_status.is_neural_llm:
        st.info(
            "Saat ini aplikasi berjalan pada **Mode Simbolik Transparan** (Kamus MIT 3.506 entri + "
            "Domain-Aware Hybrid Guardrail) karena server Ollama/file GGUF belum terpasang di runtime ini. "
            "Untuk inferensi neural penuh `Qwen2.5-3B QLoRA`, aktifkan Ollama lokal atau set `HF_MODEL_REPO` pada Hugging Face Spaces."
        )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Penerjemah & Audit Real-Time",
            "Batch Normalizer (CS / CSV)",
            "Benchmark Explorer (442 Test)",
            "REST API & Deployment",
        ]
    )

    with tab1:
        _render_tab_translator(backend_status)
    with tab2:
        _render_tab_batch(backend_status)
    with tab3:
        _render_tab_explorer()
    with tab4:
        _render_tab_api_and_info()


if __name__ == "__main__":
    main()
