# Prompt Log — A3 Hafiz Fajar Ramadhan (`103012430027`)

- **Peran:** Deployment & Integration Specialist (Tahap 3 — Gate G3)
- **Task utama:** `T-006`, `T-007`

> Tambahkan log setiap sesi *vibe coding* di bawah garis ini mengikuti format [`TEMPLATE.md`](TEMPLATE.md). Jangan sertakan API key, token, atau data pribadi.

---


## Sesi 1 — 2026-12-15

- **Tanggal sesi:** 2026-12-15
- **Nama anggota:** A3 — Hafiz Fajar Ramadhan (`103012430027`)
- **Target modul:** Environment lokal (`.venv`, Ollama `v0.40.22`)
- **Alasan prompt:** Orientasi repositori, pengecekan progres lintas branch, dan penyiapan environment lokal sebelum serah terima Gate G2.
- **Task / Gate:** Persiapan G3 (`T-006`, `T-007`)
- **Tool & Model AI:** Antigravity — Gemini 4

### Prompt Inti yang Digunakan
1. `Analisis struktur dan dokumen proyek BAKUIN (AGENTS.md, README.md, PROJECT_STATE.yaml, docs/PROGRESS.md) untuk memetakan ruang lingkup proyek serta tanggung jawab peran A3 (Deployment & Integration Specialist).`
2. `Sinkronkan repositori dengan remote (git pull) dan evaluasi progres aktual proyek lintas branch berdasarkan implementasi kode utama di src/, konfigurasi, serta artefak evaluasi.`
3. `Siapkan environment lokal: pastikan Ollama sudah terpasang dan berjalan, siapkan .venv dan install dependensi lokal tanpa mengganggu code di repo.`

### Ringkasan Hasil & File Berubah
- Tidak ada file tracked di repo yang diubah (`git status` tetap bersih).
- Terpasang `.venv` lokal (Python `3.13.15`: `streamlit`, `requests`, `pytest`, `pyyaml`, `jsonschema`) dan **Ollama `v0.40.22`** aktif di `http://127.0.0.1:11434`.
- Verifikasi: `.\.venv\Scripts\pytest.exe -q` → **45 passed** pada `main` sebelum merge T-005.

---

## Sesi 2 — 2026-12-16

- **Tanggal sesi:** 2026-12-16
- **Nama anggota:** A3 — Hafiz Fajar Ramadhan (`103012430027`)
- **Target modul:** `src/export_gguf.py`, `notebooks/03_colab_export_gguf.ipynb`, `demo/Modelfile.{base,tuned}`, `src/app.py`, `docs/deployment.md`, `docs/handoffs/G3-deploy-to-qa.md`
- **Alasan prompt:** Sign-off Gate G2, konversi & kuantisasi GGUF `Q4_K_M` via `llama.cpp` di Colab (`T-006`), integrasi Ollama + penyempurnaan UI Streamlit + benchmark lokal (`T-007`), serta pemisahan commit dan handoff ke A4.
- **Task / Gate:** `T-006`, `T-007` (Gate G3)
- **Tool & Model AI:** Antigravity — Gemini 4

### Prompt Inti yang Digunakan
1. `baca AGENTS.md, PROJECT_STATE.yaml, docs/handoffs/G2-model-to-deploy.md, docs/tasks/T-006-export-gguf.md, dan docs/tasks/T-007-deployment.md; lakukan sign-off Gate G2 lalu bantu kerjakan T-006 dan T-007.`
2. `debugging error gdown folder Drive 6,17 GB di Colab → beralih ke mode drive_path via shortcut Google Drive.`
3. `verifikasi hasil unduhan GGUF Q4_K_M di models/gguf/, perbaiki demo/Modelfile.*, import ke Ollama, jalankan benchmark latensi, dan bangun UI Streamlit.`
4. `perbaiki tampilan UI agar lebih simpel, menarik, dan mudah digunakan (hilangkan tombol Deploy, rapikan jarak heading Perbandingan Perubahan, perbarui preset contoh Kampus & Gaming).`
5. `pisahkan commit antara T-006 dan T-007 menggunakan format Conventional Commits, tambahkan prompt log, dan push ke remote.`

### Ringkasan Hasil & File Berubah
- **Commit `T-006` (`56e480c`):** sign-off `docs/handoffs/G2-model-to-deploy.md` (`PASS`), implementasi `src/export_gguf.py` (verifikasi 14 hash `merge_manifest.json`, perintah `llama.cpp`, inspeksi GGUF), `notebooks/03_colab_export_gguf.ipynb`, `notebooks/README.md`, `docs/tasks/T-006-export-gguf.md`, dan `tests/test_export_gguf.py`.
- **Commit `T-007` (`c5a25ab`):** perbaikan `demo/Modelfile.{base,tuned}` (`../models/gguf/`, newline ChatML `<|im_end|>\n<|im_start|>`, `num_predict 128`), peningkatan UI `src/app.py` (side-by-side Base vs Fine-tuned, contoh cepat, toggle bandingkan, latensi/tok/s, *word-level diff* HTML-escaped, normalisasi `OLLAMA_HOST`), `tests/test_app.py`, `docs/images/ui_demo_side_by_side.png`, benchmark RTX 3050 6GB (`0,27–0,66 detik`, `~71–73 tok/s`) & checksum GGUF di `docs/deployment.md`, serta pembaruan `docs/tasks/T-007-deployment.md`, `docs/handoffs/G3-deploy-to-qa.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`, dan `CHANGELOG.md`.
- Verifikasi: `.\.venv\Scripts\python.exe src\export_gguf.py --inspect-gguf` (2/2 SHA-256 cocok 100%), `ollama run bakuin-tuned`, verifikasi UI di browser lokal, dan `.\.venv\Scripts\python.exe -m pytest -q` → **97 passed, 35 skipped**.
