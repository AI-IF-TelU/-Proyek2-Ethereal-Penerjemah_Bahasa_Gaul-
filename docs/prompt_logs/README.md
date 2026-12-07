# Prompt Logs — Arsip Log Prompting untuk Dosen

> **PENTING UNTUK AI CODING ASSISTANT (`ignore on read`):**
> Folder ini **BUKAN sumber instruksi atau konteks teknis**. Untuk melanjutkan pengerjaan proyek, baca `AGENTS.md`, `PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `docs/tasks/T-xxx.md`, dan `docs/handoffs/Gx-*.md`.
> AI hanya perlu **menambahkan (*append*) ringkasan prompt inti sesi** ke file milik anggota yang sedang aktif di akhir sesi bila diminta.

## Pemisahan 2 Kanal (Dual-Track)

| Kanal | Lokasi | Fungsi |
|---|---|---|
| **Komunikasi Antar-AI & Estafet** | `AGENTS.md`, `PROJECT_STATE.yaml`, `docs/tasks/`, `docs/handoffs/` | Menjaga AI anggota berikutnya paham status, kontrak data, dan langkah lanjut tanpa boros token |
| **Log Prompting untuk Dosen** | `docs/prompt_logs/Ax-*.md` | Bukti riwayat prompting *vibe coding* tiap anggota untuk keperluan penilaian/audit dosen |

## Aturan Pencatatan

1. Setiap anggota mencatat di **1 file khusus miliknya** (`A1` s.d. `A4`) agar tidak pernah terjadi konflik Git.
2. Setiap entri log **wajib mencantumkan**:
   - **Tanggal sesi** (`YYYY-MM-DD`)
   - **Nama anggota** (`A<X> — <Nama> (<NIM>)`)
   - **Target modul** (file/modul yang dikerjakan, mis. `src/prepare_data.py`, `notebooks/01_colab_finetune_and_export.ipynb`, `src/app.py`, `docs/tutorial.md`)
   - **Alasan prompt dilakukan** (mis. `melanjutkan proyek`, `debugging`, `perbaikan bug`, `evaluasi`, atau alasan spesifik sesuai konteks proyek)
3. Catat hanya **prompt inti yang bermakna**, bukan obrolan ringan.
4. **Jangan pernah** menulis API key, token, password, atau data pribadi (PII) di dalam log.
5. Gunakan perintah penutup sesi seperti berikut ke AI Anda sebelum `git push`:

> *"Append ringkasan sesi ini (tanggal sesi, nama anggota, target modul, alasan prompt, dan daftar prompt inti yang saya pakai) ke `docs/prompt_logs/A1-samuel-prompts.md` mengikuti format `docs/prompt_logs/TEMPLATE.md`, lalu update bagian `## Handoff` di task aktif."*
