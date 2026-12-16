# Prompt Log — A4 Muhammad Rafiq Abdurrasyid (`103012400240`)

- **Peran:** Technical Writer & QA Engineer (Tahap 4 — Gate G4)
- **Task utama:** `T-008`, `T-009`

> Tambahkan log setiap sesi *vibe coding* di bawah garis ini mengikuti format [`TEMPLATE.md`](TEMPLATE.md). Jangan sertakan API key, token, atau data pribadi.

---

## Sesi 1 — 2026-12-16

- **Tanggal sesi:** 2026-12-16
- **Nama anggota:** A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- **Target modul:** `docs/handoffs/G3-deploy-to-qa.md`, `PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `reports/human_eval.csv`, `docs/evaluation.md`
- **Alasan prompt:** Memulai estafet tahap A4 (`T-008` & `T-009`), melakukan sign-off Gate G3, menyiapkan environment pengujian `.venv`, dan menyiapkan lembar *human evaluation*.
- **Task / Gate:** T-008 & T-009 (Gate G3 → Gate G4)
- **Tool & Model AI:** Antigravity — Gemini 4 Hydrogen (High)

### Prompt Inti yang Digunakan
1. `baca readme direktori ini. projek bakuin adalah tugas kelompok kami yang menmenerjemahkan bahasa gaul supaya bisa lebih dimengerti. seluruh progres bisa dilacak di docs/handoffs. giliran saya yaitu docs/tasks/T-008-tutorial-qa.md dan docs/tasks/T-009-video-slide.md`
2. `mulai dengan sign off G3 + buat branch kerja + pasang .venv untuk jalankan pytest -q`
3. `siapkan lembar human evaluation, tambahkan juga log selama prompting di docs/prompt_logs/A4-rafiq-prompts.md`

### Ringkasan Hasil & File Berubah
- `feat/T-008-tutorial-qa` — branch kerja baru dibuat dari `main`.
- `docs/handoffs/G3-deploy-to-qa.md`, `PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `docs/tasks/T-008-tutorial-qa.md`, `docs/handoffs/G4-final-signoff.md`, `CHANGELOG.md` — Gate G3 ditandatangani `PASS` dan Gate G4 (`T-008`) dibuka untuk A4.
- `.venv/` — environment Python lokal terpasang (`pytest`, `PyYAML`, `jsonschema`, `requests`, `streamlit`, `pandas`).
- `reports/human_eval.csv`, `docs/evaluation.md`, `.gitignore` — lembar *human evaluation* 40 sampel *stratified* (20 `test_indomain`, 10 `test_ood/kampus`, 10 `test_ood/gaming`, seed `42`) beserta rubrik skala 1–5 untuk 2 penilai disiapkan.
- `docs/prompt_logs/A4-rafiq-prompts.md` — log sesi 1 dicatat.
- Verifikasi: `.venv/bin/python -m pytest -q` → `97 passed, 35 skipped in 4.62s` (`35 skipped` adalah tes opsional yang memerlukan `torch`/`transformers`/`peft`/`tokenizers`/`sacrebleu`).
