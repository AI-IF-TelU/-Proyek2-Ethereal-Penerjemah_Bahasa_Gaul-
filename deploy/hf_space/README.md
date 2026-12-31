---
title: BAKUIN — Penerjemah Bahasa Gaul ke Bahasa Baku
emoji: 🇮🇩
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
short_description: Neuro-Symbolic Indonesian slang-to-formal normalizer (Qwen2.5-3B QLoRA + Guardrail)
---

# BAKUIN v2 — Neuro-Symbolic Indonesian Slang-to-Formal Normalizer

Dikembangkan oleh **Kelompok Ethereal** (Proyek 2 — CAK4KBB3, Informatika Telkom University):
- **A1 (Data Engineer):** Samuel Aaron (`103012580024`)
- **A2 (ML/Fine-Tuning Engineer):** Marthin M. Tambunan (`103012580055`)
- **A3 (Deployment & Integration):** Hafiz Fajar Ramadhan (`103012430027`)
- **A4 (Technical Writer & QA):** Muhammad Rafiq Abdurrasyid (`103012400240`)

## Fitur Utama (Diversifikasi)
1. **Neuro-Symbolic Hybrid Pipeline:** Fine-tuned `Qwen2.5-3B-Instruct` (`Q4_K_M` GGUF) + Domain-Aware Guardrail (`customer-service`, `kampus`, `gaming`, `umum`).
2. **Kontrol Register & Campur Kode:** Mode `Baku Natural CS` vs `PUEBI / EYD V Ketat`.
3. **Audit Integritas Entitas & Skor Kebakuan:** Deteksi otomatis entitas hilang (`E4`), perbaikan EYD V (`E7`), dan pemotong *repetition loop* (`E8`).
4. **Batch Normalizer (CSV/TXT):** Pembersihan log tiket CS / dataset massal dengan unduhan hasil CSV & JSON Audit.
5. **Benchmark Explorer (442 Test Terkunci):** Eksplorasi interaktif hasil evaluasi `Base` vs `Dictionary` vs `QLoRA v1` vs `BAKUIN Hybrid`.
6. **FastAPI REST API:** Endpoint `/health`, `/v1/normalize`, `/v1/batch`, `/v1/audit`, `/v1/benchmarks`.

## Konfigurasi Variabel Lingkungan (Opsional di Space Settings)
- `HF_MODEL_REPO`: repo Hugging Face yang memuat `bakuin-tuned-q4_k_m.gguf` (mis. `<username>/bakuin-qwen2.5-3b-gguf`).
- `HF_MODEL_FILE`: nama berkas GGUF (default: `bakuin-tuned-q4_k_m.gguf`).
- Tanpa `HF_MODEL_REPO`, aplikasi tetap berjalan stabil secara publik dalam **Mode Simbolik Transparan** (`MIT Lexicon 3.506 entri + Hybrid Guardrail`) dengan badge status terbuka.

Repositori GitHub: https://github.com/AI-IF-TelU/-Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-
