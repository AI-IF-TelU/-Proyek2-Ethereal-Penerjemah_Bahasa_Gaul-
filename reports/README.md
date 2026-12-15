# reports

## Peta artefak

| Lokasi | Isi dan status |
|---|---|
| `training_report.md`, `g1-colab/` | Hasil training v1 yang diterima sebagai G1 PASS dan bukti checkpoint/adapter |
| `evaluation_report.md` | **Laporan final kanonik T-005**: error analysis 190/190, perbandingan valid v1 vs v2, skor test in-domain & OOD (442 baris), contoh before/after, catatan provenance GPU/dtype, serta bukti merge/reload |
| `eval_predictions.csv` | Gabungan 442 prediksi test final (`342 test_indomain` + `100 test_ood`) dari model terpilih `v1` untuk analisis lanjutan & input human evaluation A4 (T-008) |
| `t005-valid-v1-review/` | Enam berkas asli arsip Fase 1 Colab `20261214T101316Z` (dipertahankan utuh tanpa ditimpa) |
| `t005-final/` | Arsip lengkap 43 berkas bukti T-005 (Fase 1–4): `notebook_environment.json`, `valid-v1`, `valid-v1-reviewed`, `valid-v2`, `test_indomain-v1`, `test_ood-v1`, `selection.json`, `selection.lock.json`, `review/v2-rationale.json`, `review/valid-v1-annotations.csv`, log & kurva `v2/training/loss.png`, serta `merged/merge_manifest.json`, `LICENSE`, dan `NOTICE`. Seluruh berkas di `t005-final/reports/*` (termasuk `t005-final/reports/evaluation_report.md`) adalah output mentah Colab yang *immutable*; gunakan `reports/evaluation_report.md` di tingkat atas sebagai laporan kanonik |
| `baselines/t004/dictionary/` | Baseline kamus valid pada T-004 |

Model/bobot tetap di luar Git (tersimpan di Google Drive; tautan dicatat di [handoff G2](../docs/handoffs/G2-model-to-deploy.md)). ZIP unduhan dan ZIP sumber lokal tidak di-commit. `human_eval.csv` untuk QA dua penilai A4 (T-008) tetap terpisah dari review E1–E8 valid T-005.
