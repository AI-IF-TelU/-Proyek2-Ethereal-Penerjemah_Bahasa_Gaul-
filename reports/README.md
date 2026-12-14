# reports

## Peta artefak

| Lokasi | Isi dan status |
|---|---|
| `training_report.md`, `g1-colab/` | Hasil training v1 yang diterima sebagai G1 PASS dan bukti checkpoint/adapter |
| `evaluation_report.md` | Ringkasan audit T-005, hasil valid aktual, kekurangan dan langkah berikutnya; bukan laporan test final |
| `t005-valid-v1-review/` | Enam berkas asli hasil Fase 1 Colab `20261214T101316Z`; 190 prediksi valid, metrik, manifest, worksheet, laporan otomatis dan environment |
| `baselines/t004/dictionary/` | Baseline kamus valid pada T-004 |

`t005-valid-v1-review/reports/valid-v1/error_analysis.csv` adalah worksheet asli yang belum berlabel (0/190), bukan bukti review selesai. Buat salinan untuk review manusia; jangan menimpa arsip asli yang terikat checksum manifest.

## Artefak yang belum tersedia untuk G2

- CSV review manusia lengkap, reviewer dan rationale.
- Log/kurva/manifest training kandidat v2 dan evaluasi valid-v2.
- `selection.json` dan lock pemilihan berdasarkan valid.
- Prediksi/skor test in-domain dan OOD final, serta `eval_predictions.csv` gabungan.
- Model merged di Drive beserta `merge_manifest.json`, verifikasi reload, LICENSE dan NOTICE.

Model/bobot tetap di luar Git. ZIP unduhan dan ZIP sumber lokal tidak di-commit; arsip metadata/prediksi kecil yang dipilih eksplisit boleh di-commit untuk audit. `human_eval.csv` untuk QA A4 bukan pengganti review valid T-005.

Langkah estafet A1: baca [handoff G2](../docs/handoffs/G2-model-to-deploy.md). Dataset/prompt tetap frozen dan owner T-005 tetap A2.
