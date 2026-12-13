# Handoff G2 — Model Final ke Deployment

- Tanggal: mengikuti run T-005 yang dibuat notebook; run final belum tersedia
- Owner: A2
- Reviewer: A3 setelah hasil final tersedia
- Status: IN_PROGRESS; belum PASS
- Gate: G2

## Artefak

- Implementasi: `src/evaluate.py`, `src/finalize_model.py`, dan `notebooks/02_colab_evaluate_and_merge.ipynb`.
- Status/verifikasi: `reports/evaluation_report.md`; protokol: `docs/evaluation.md`.
- Input G1 diterima: metadata `reports/g1-colab/` dan adapter v1 di Drive T-004.
- Output final model/prediksi/skor akan dibuat pada RUN Drive T-005; belum ada tautan model final untuk diserahkan.
- Prompt final tetap `prompts/system_id.txt`; data frozen tetap `v1.1-mit-clean`.

## Acceptance criteria

- [ ] Model bisa di-load.
- [ ] Evaluasi in-domain dan OOD ada.
- [ ] Error analysis ada.
- [ ] Model siap diekspor ke GGUF.

## Known issues

- Suite lokal 124 passed dan smoke model kecil berhasil hingga merge/reload. Ini bukan bukti kualitas Qwen 3B final.
- Perlu runtime GPU Colab pengguna, inferensi valid v1, review nyata 190 baris, training v2, seleksi valid, kedua test split, dan merge penuh.
- Browser relay sesi ini belum terhubung ke ekstensi; tidak mengklaim telah menjalankan Colab pengguna.

## Keputusan

- G1 PASS diterima pengguna; G2 tetap dikerjakan A2.
- Jalankan setup dan Fase 1 notebook dahulu. Jangan Run all, tuning memakai test, atau memulai T-006 sebelum G2 diterima.
- Model merged perlu menyertakan LICENSE/NOTICE Qwen; lisensinya bukan MIT meskipun dataset MIT.

## Next owner

A3
