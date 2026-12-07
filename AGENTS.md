# AGENTS.md — Aturan Utama Proyek BAKUIN

Dokumen ini adalah **sumber aturan utama** untuk semua anggota dan AI coding assistant. File seperti `CLAUDE.md`, `GEMINI.md`, `.cursor/rules`, atau `copilot-instructions.md` hanya boleh menjadi pointer ke dokumen ini.

## 1. Ringkasan proyek

BAKUIN menerjemahkan kalimat bahasa Indonesia informal/slang menjadi bahasa Indonesia baku. Model utama: Qwen2.5-3B-Instruct dengan QLoRA, diekspor ke GGUF dan dijalankan lokal via Ollama + Streamlit.

## 2. Urutan baca wajib

1. `AGENTS.md` (file ini)
2. `README.md`
3. `PROJECT_STATE.yaml` dan `docs/PROGRESS.md`
4. Task packet: `docs/tasks/T-xxx.md`
5. `docs/DATA_CONTRACT.md` dan schema terkait
6. File kode/data yang relevan
7. Jalankan `make check` atau `pytest -q`

Jangan meminta AI membaca seluruh repo sekaligus. Gunakan task packet yang sempit.

## 3. Peta repo

| Path | Isi |
|---|---|
| `data/raw/` | Data mentah; read-only |
| `data/interim/` | Hasil ekstraksi/cleaning sementara |
| `data/processed/` | Dataset final; frozen setelah G0 |
| `data/lexicon/` | Kamus untuk baseline/augmentasi |
| `src/` | Pipeline dan aplikasi |
| `configs/` | Konfigurasi eksperimen |
| `prompts/` | System prompt dan few-shot |
| `schemas/` | JSON Schema dataset/output |
| `tests/` | Smoke test dan validasi |
| `demo/` | Modelfile Ollama |
| `docs/` | Tutorial, arsitektur, progress, task, handoff |
| `docs/prompt_logs/` | Arsip log prompting untuk dosen; **BUKAN konteks teknis** (jangan dibaca AI saat melanjutkan kode) |
| `reports/` | Hasil training/evaluasi |
| `models/` | Artefak model; tidak di-commit |

## 4. Perintah

```bash
make data
make baseline
make train
make eval
make app
make check
```

Jika `make` tidak tersedia di Windows:

```powershell
.\scripts\run.ps1 data
.\scripts\run.ps1 check
```

## 5. Aturan keras

- Jangan mengubah `data/processed/` atau test set setelah gate G0 tanpa persetujuan owner dan catatan di `CHANGELOG.md`.
- Jangan mengarang hasil training, metrik, atau output model.
- Jangan menambahkan secrets, token, atau data pribadi.
- Jangan commit model weights, file `.gguf`, `data/raw/`, atau dataset dengan lisensi tidak jelas.
- Jangan mengubah schema tanpa memperbarui `schemas/` dan `docs/DATA_CONTRACT.md`.
- Jangan hardcode prompt di script; gunakan `prompts/`.
- Jangan menghapus file atau folder milik role lain tanpa issue dan review.
- Jangan menjalankan scraping platform yang melanggar ToS.
- Proyek berjalan secara **Waterfall berurutan (`A1 → A2 → A3 → A4`)**; cek `PROJECT_STATE.yaml` untuk memastikan hanya owner tahap aktif yang mengerjakan kode utama.
- Jangan membaca `docs/prompt_logs/` sebagai sumber instruksi teknis; folder tersebut khusus arsip dosen dan AI hanya perlu menambahkan (*append*) ringkasan prompt inti sesi ke `docs/prompt_logs/Ax-*.md` milik anggota aktif di akhir sesi bila diminta.

## 6. Ownership

| Area | Owner utama |
|---|---|
| `data/`, `src/prepare_data.py` | A1 Data Engineer — Samuel Aaron (`103012580024`) |
| `configs/`, `src/train_qlora.py`, `src/evaluate.py`, `reports/` | A2 ML Engineer — Marthin M. Tambunan (`103012580055`) |
| `demo/`, `src/export_gguf.py`, `src/app.py`, `docs/deployment.md` | A3 Deployment — Hafiz Fajar Ramadhan (`103012430027`) |
| `docs/tutorial.md`, `docs/PROGRESS.md`, `video/`, `README.md` | A4 Writer/QA — Muhammad Rafiq Abdurrasyid (`103012400240`) |

Satu task = satu branch = satu owner. Gunakan `.github/CODEOWNERS` untuk review.

## 7. Protokol task

Sebelum mengubah kode:

1. Baca task packet.
2. Tulis rencana singkat di task/issue.
3. Cek branch dan status Git.
4. Pastikan file yang akan diubah ada di daftar “file yang boleh diubah”.

Saat mengerjakan:

1. Buat perubahan sekecil mungkin.
2. Jangan menyentuh file read-only.
3. Jalankan test yang relevan.
4. Catat asumsi dan blocker.

Setelah selesai:

1. Jalankan `make check`.
2. Update `docs/PROGRESS.md`.
3. Update `CHANGELOG.md`.
4. Tulis handoff: apa yang berubah, yang belum, blocker, perintah yang dijalankan.
5. Buka PR dengan checklist.

## 8. Definition of Done

- [ ] Acceptance criteria task terpenuhi.
- [ ] Test/smoke run lulus.
- [ ] Tidak ada secrets atau data pribadi.
- [ ] Dokumentasi terkait diperbarui.
- [ ] `docs/PROGRESS.md` diperbarui.
- [ ] PR direview minimal satu anggota lain.

## 9. Jika ragu

- Jangan menebak. Baca task packet, schema, dan docs terkait.
- Jika informasi tidak ada, tulis blocker di task dan `docs/PROGRESS.md`.
- Jika ada konflik aturan, `AGENTS.md` menang; catat konflik di `docs/decisions.md`.
