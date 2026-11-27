"""Streamlit demo: compare base and fine-tuned models via Ollama."""

from __future__ import annotations

import os
import time

import requests
import streamlit as st


OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
MODEL_BASE = os.getenv("MODEL_BASE", "bakuin-base")
MODEL_TUNED = os.getenv("MODEL_TUNED", "bakuin-tuned")

SYSTEM_PROMPT = (
    "Anda adalah penerjemah bahasa Indonesia informal ke bahasa Indonesia baku. "
    "Pertahankan makna, nama entitas, angka, dan tautan. Jangan menambah informasi."
)


def generate(model: str, text: str) -> tuple[str, float]:
    start = time.perf_counter()
    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": model,
            "prompt": f"{SYSTEM_PROMPT}\n\nTeks informal:\n{text}\n\nTerjemahan baku:",
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=120,
    )
    response.raise_for_status()
    elapsed = time.perf_counter() - start
    return response.json().get("response", "").strip(), elapsed


def main() -> None:
    st.set_page_config(page_title="BAKUIN", page_icon="🇮🇩", layout="wide")
    st.title("BAKUIN")
    st.caption("Penerjemah bahasa gaul ke bahasa Indonesia baku")

    text = st.text_area(
        "Teks informal",
        value="gw tadi gak sengaja liat story lo, ternyata lo lagi di Bandung ya?",
        height=120,
    )

    if st.button("Terjemahkan", type="primary"):
        if not text.strip():
            st.warning("Isi teks terlebih dahulu.")
            return

        col_base, col_tuned = st.columns(2)
        with col_base:
            st.subheader("Base")
            try:
                out, elapsed = generate(MODEL_BASE, text)
                st.write(out)
                st.caption(f"{elapsed:.2f} detik")
            except Exception as exc:  # noqa: BLE001
                st.error(f"Gagal memanggil {MODEL_BASE}: {exc}")

        with col_tuned:
            st.subheader("Fine-tuned")
            try:
                out, elapsed = generate(MODEL_TUNED, text)
                st.write(out)
                st.caption(f"{elapsed:.2f} detik")
            except Exception as exc:  # noqa: BLE001
                st.error(f"Gagal memanggil {MODEL_TUNED}: {exc}")


if __name__ == "__main__":
    main()
