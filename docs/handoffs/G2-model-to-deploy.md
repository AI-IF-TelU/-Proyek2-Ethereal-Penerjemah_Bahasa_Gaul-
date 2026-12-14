# Handoff G2 — Model Final ke Deployment

- Run terakhir yang tersedia: `20261214T101316Z` (2026-12-14), Fase 1 valid v1
- Owner: A2
- Reviewer: A3 setelah hasil final tersedia
- Status: IN_PROGRESS; belum PASS
- Gate: G2

## Artefak

- Implementasi: `src/evaluate.py`, `src/finalize_model.py`, dan `notebooks/02_colab_evaluate_and_merge.ipynb`.
- Status/verifikasi: `reports/evaluation_report.md`; protokol: `docs/evaluation.md`.
- Input G1 diterima: metadata `reports/g1-colab/` dan adapter v1 di Drive T-004.
- Output final model/prediksi/skor akan dibuat pada RUN Drive T-005; belum ada tautan model final untuk diserahkan.
- Hasil Fase 1: `reports/t005-valid-v1-review/`, berisi 190 prediksi valid, metrik, manifest, worksheet, laporan otomatis, dan environment. Worksheet masih 0/190 berlabel; bukan review selesai.
- Prompt final tetap `prompts/system_id.txt`; data frozen tetap `v1.1-mit-clean`.

## Acceptance criteria

- [ ] Model bisa di-load.
- [ ] Evaluasi in-domain dan OOD ada.
- [ ] Error analysis ada.
- [ ] Model siap diekspor ke GGUF.

## Known issues

- Suite lokal 124 passed dan smoke model kecil berhasil hingga merge/reload. Ini bukan bukti kualitas Qwen 3B final.
- Artefak yang belum tersedia: review lengkap 190 baris + reviewer/rationale, training v2, seleksi valid, kedua test final, serta merged model dan bukti reload.
- Folder RUN Drive: `/content/drive/MyDrive/BAKUIN/T-005/20261214T101316Z`. Arsip lokal hanya membuktikan Fase 1; tidak membuktikan kondisi runtime Drive saat ini.

## Keputusan

- G1 PASS diterima pengguna; G2 tetap dikerjakan A2.
- Langkah berikutnya Fase 2A setelah review valid selesai. Jangan Run all, tuning memakai test, atau memulai T-006 sebelum G2 diterima.
- Model merged perlu menyertakan LICENSE/NOTICE Qwen; lisensinya bukan MIT meskipun dataset MIT.

## Estafet review untuk A1

1. Ambil branch progres, bukan menganggap perubahan sudah masuk main:

   ```bash
   git fetch origin
   git switch feat/T-005-evaluation
   git pull --ff-only origin feat/T-005-evaluation
   ```

   Jika branch lokal belum ada, gunakan `git switch --track origin/feat/T-005-evaluation`. Simpan perubahan lokal sendiri sebelum berpindah branch; jangan reset paksa.
2. Baca `reports/evaluation_report.md`, lalu laporan dan prediksi di `reports/t005-valid-v1-review/reports/valid-v1/`.
3. Salin `error_analysis.csv` untuk review; isi hanya `error_codes` dan `notes` pada semua 190 baris. Taksonomi E1-E8 ada di `docs/evaluation.md`. Jangan menimpa arsip bukti asli atau mengubah data frozen.
4. Kembalikan CSV review lengkap kepada A2. Jika membantu menjalankan notebook pada runtime Colab yang sama, lanjutkan Fase 2A dengan reviewer/rationale asli dan RUN di atas, bukan membuat RUN baru dan mengulang evaluasi tanpa perlu.
5. Runtime baru kehilangan variabel notebook. Pulihkan konteks RUN dan artefak yang sama sebelum melanjutkan; jangan langsung mengeksekusi sel Fase 2A tanpa konteks. Jika bukti tahap lanjutan sudah ada di Drive, unduh metadata/ZIP review-nya untuk diaudit sebelum menandai progres.
6. Publikasi ini berbagi progres untuk review A1, bukan memindahkan ownership ML atau menyatakan G2 selesai. A3 baru menerima model setelah G2 PASS.

## Next owner

A3
