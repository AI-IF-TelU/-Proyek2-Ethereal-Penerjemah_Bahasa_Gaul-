# T-005 — Evaluasi, error analysis, QLoRA v2, dan merge model

- Gate: G2
- Owner: A2 — Marthin M. Tambunan (`103012580055`)
- Status: SEDANG
- Dependency: T-004

## Tujuan

Mengevaluasi model v1 terhadap baseline kamus dan model base pada `test_indomain` dan `test_ood`, melakukan *error analysis*, melatih QLoRA v2, serta menghasilkan *merged model* yang siap dikonversi ke GGUF.

## File yang boleh diubah

- `src/evaluate.py`
- `src/train_qlora.py`
- `notebooks/01_colab_finetune_and_export.ipynb`
- `configs/qlora_qwen3b.yaml`
- `docs/experiments.md`
- `reports/evaluation_report.md`
- `reports/eval_predictions.csv`
- `docs/tasks/T-005-eval-qlora-v2.md`
- `src/finalize_model.py`, `tests/test_evaluation.py`, `tests/test_finalize_model.py`
- `notebooks/02_colab_evaluate_and_merge.ipynb`, `configs/requirements-training.txt`, dan lisensi model
- Metadata progres/handoff, dokumentasi evaluasi, dan entrypoint Makefile/PowerShell terkait

## Rencana pelaksanaan

1. Arsipkan metadata run Colab G1 dan persetujuan pengguna; jangan mengubah dataset/prompt frozen.
2. Evaluasi v1 pada valid dengan BLEU, chrF++, BERTScore, dan worksheet E1-E8. Kategori semantik diisi penilai manusia, bukan ditebak dari skor.
3. Catat hasil review valid dan alasan perubahan sebelum melatih kandidat v2 dari base yang sama. Pemilihan v1/v2 hanya menurut valid dengan provenance yang cocok.
4. Kunci pilihan model sebelum evaluasi kedua test split; hasil test tidak dipakai untuk tuning v2.
5. Merge adapter terpilih pada base tanpa kuantisasi, simpan model lengkap, muat ulang dan verifikasi, lalu siapkan handoff G2. Tidak menjalankan T-006/GGUF.

## File read-only

- `data/processed/`
- `prompts/system_id.txt`
- `schemas/dataset.schema.json`

## Input

- Adapter QLoRA v1 diterima dari Drive T-004; path aktual diatur dalam notebook. Salinan lokal verifikasi berada di `models/t005-imported-v1/` (tidak di-commit).
- `data/processed/valid.jsonl`
- `data/processed/test_indomain.jsonl`
- `data/processed/test_ood.jsonl`

## Output

- `models/merged/` (tidak di-commit ke Git; bagikan tautan di handoff `G2-model-to-deploy.md`)
- `reports/evaluation_report.md`
- `reports/eval_predictions.csv`

## Acceptance criteria

- [ ] Perbandingan base vs kamus vs tuned memakai prompt yang sama (`prompts/system_id.txt`) dan `temperature=0`.
- [ ] Evaluasi mencakup `chrF++`, `BLEU`, `BERTScore`, in-domain, dan OOD.
- [ ] *Error analysis* (E1–E8) terdokumentasi dan menjadi dasar perbaikan v2.
- [ ] Model merged (`models/merged/`) valid dan siap dikonversi ke GGUF oleh A3.
- [x] Suite pytest yang menjadi target `make check` lulus: 124 passed; command ekuivalen dijalankan pada virtualenv Windows.

## Perintah

```bash
make eval
make check
```

## Known issues

- Jika training dijalankan di Google Colab, unggah `models/merged/` ke Google Drive / Hugging Face Hub dan cantumkan tautannya di `docs/handoffs/G2-model-to-deploy.md`.

## Handoff

- Apa yang berubah: evaluator nyata, selektor valid-only, merger dengan reload, notebook Colab bertahap, lisensi model, dan arsip bukti G1. Lihat `reports/evaluation_report.md`.
- Yang belum selesai: hasil final Qwen 3B T-005, review manusia E1-E8, training v2, test final, dan merged model untuk A3. Acceptance kualitas/model final belum dicentang.
- Perintah yang sudah dijalankan: suite pytest 124 passed; dry-run tiga split dengan adapter G1 asli; smoke nyata evaluasi/training v2/seleksi/test/merge/reload model kecil; collector notebook pada empat prediksi smoke.
- Blocker: runtime Colab/Drive pengguna belum dapat dikendalikan dari sesi ini dan review manusia belum dilakukan. Notebook siap untuk setup + Fase 1; panduan pada `notebooks/README.md`.
