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

---

## Sesi 2 — 2026-12-16

- **Tanggal sesi:** 2026-12-16
- **Nama anggota:** A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- **Target modul:** `docs/tutorial.md`, `docs/tutorial.pdf`, `docs/images/`, `README.md`, `docs/tasks/T-008-tutorial-qa.md`
- **Alasan prompt:** Melengkapi acceptance criteria dan isi dokumentasi `T-008` yang masih kosong sebelum berlanjut ke `T-009`, serta menjaga konsistensi pencatatan prompt log.
- **Task / Gate:** T-008 (Gate G4)
- **Tool & Model AI:** Antigravity — Gemini 4 Hydrogen (High)

### Prompt Inti yang Digunakan
1. `sebelum lanjut ke T9, isi dan lengkapi log task T8 docs/tasks/T-008-tutorial-qa.md , kemudian commit dan push progres.`
2. `lengkapi acceptance criteria dan tugas yang masih kosong di task log T8 docs/tasks/T-008-tutorial-qa.md. biasakan selalu update prompt log di setiap langkah pengerjaan. docs/prompt_logs/A4-rafiq-prompts.md`

### Ringkasan Hasil & File Berubah
- `docs/images/loss_v1.png`, `docs/images/loss_v2.png`, `docs/images/dataset_stats.png` — salinan kurva loss v1/v2 dan grafik ringkasan dataset/evaluasi ditambahkan ke `docs/images/`.
- `docs/tutorial.md`, `docs/tutorial.pdf`, `README.md` — tutorial lengkap dari *fresh clone* hingga deployment lokal ditulis beserta output CLI terverifikasi, tabel *before/after*, dan troubleshooting; diekspor menjadi `docs/tutorial.pdf`; ringkasan status di `README.md` diperbarui.
- `docs/tasks/T-008-tutorial-qa.md`, `docs/prompt_logs/A4-rafiq-prompts.md` — acceptance criteria tutorial & `make check` ditandai selesai, sisa item yang butuh input manusia/mesin Ollama (`human_eval.csv` 2 penilai & screenshot Ollama CLI) dicatat jujur, dan log sesi 2 ditambahkan.
- Verifikasi: `.venv/bin/python -m pytest -q` (dijalankan setelah edit final sebelum commit & push).

---

## Sesi 3 — 2026-12-16

- **Tanggal sesi:** 2026-12-16
- **Nama anggota:** A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- **Target modul:** `video/slides.md`, `video/slides.pdf`, `video/link.md`, `docs/tasks/T-009-video-slide.md`, `docs/handoffs/G4-final-signoff.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`, `CHANGELOG.md`
- **Alasan prompt:** Menyelesaikan persiapan presentasi `T-009` (slide deck + pembagian pembicara + rundown video) dan menyiapkan review Gate G4 secara jujur sesuai kriteria yang terpenuhi dan blocker Tahap 4B yang tersisa.
- **Task / Gate:** T-009 (Gate G4)
- **Tool & Model AI:** Antigravity — Gemini 4 Hydrogen (High)

### Prompt Inti yang Digunakan
1. `lanjut & lengkapi T9 sekarang, kemudian sign off G4 serta kriterianya`

### Ringkasan Hasil & File Berubah
- `video/slides.md`, `video/slides.pdf` — dek presentasi 10 slide 16:9 untuk 17 Desember 2026 mencakup pembagian bicara `A1`–`A4`, visual dataset/kurva loss/UI, dan skenario demo live.
- `video/link.md` — rundown 5 bab video demo (00:00–07:00) dan tautan dek slide; `URL` dipertahankan `TBD` menunggu rekaman aktual (18–24 Des).
- `docs/tasks/T-009-video-slide.md`, `docs/handoffs/G4-final-signoff.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`, `CHANGELOG.md` — kriteria yang sudah terpenuhi ditandai `[x]` dan status Gate G4 disetel `READY_FOR_REVIEW` dengan pencatatan jujur atas 3 blocker Tahap 4B (skor 2 penilai `human_eval.csv`, URL video, screenshot Ollama CLI, serta review rekan tim).
- Verifikasi: `.venv/bin/python -m pytest -q` (dijalankan setelah semua edit final sebelum commit & push).
