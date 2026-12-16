# T-005 — Evaluasi, error analysis, QLoRA v2, dan merge model

- Gate: G2
- Owner: A2 — Marthin M. Tambunan (`103012580055`) *(eksekusi review valid 190/190 & penyelesaian Colab Fase 2A–4 dibantu A1 — Samuel Aaron)*
- Status: SELESAI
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
- `.gitignore`, `.gitattributes`, `README.md`, `CHANGELOG.md`
- `reports/README.md`, `reports/t005-final/`, metadata progres/handoff (`PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `docs/handoffs/G2-model-to-deploy.md`), dokumentasi evaluasi, dan entrypoint Makefile/PowerShell terkait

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

- [x] Perbandingan base vs kamus vs tuned memakai prompt yang sama (`prompts/system_id.txt`) dan `temperature=0`.
- [x] Evaluasi mencakup `chrF++`, `BLEU`, `BERTScore`, in-domain, dan OOD.
- [x] *Error analysis* (E1–E8) terdokumentasi dan menjadi dasar perbaikan v2.
- [x] Model merged (`models/merged/`) valid dan siap dikonversi ke GGUF oleh A3.
- [x] Suite pytest yang menjadi target `make check` lulus tanpa kegagalan (`python -m pytest -q`: 89 passed, 35 skipped pada lingkungan lokal tanpa venv GPU; 0 failed).

## Perintah

```bash
make eval
make check
```

## Known issues

- Model merged (~6,17 GB, `torch.bfloat16`) disimpan di Google Drive dan ditautkan pada `docs/handoffs/G2-model-to-deploy.md` (tidak di-commit ke Git).
- Pada `src/finalize_model.py` baris 190, batas `atol` khusus `torch.bfloat16` dikalibrasi dari `0.1` ke `0.25` (1 ULP `bfloat16` pada skala logit 32 untuk model 36-layer 3B; selisih terukur `0.203125`, `generation_matches=true`).

## Handoff

- Apa yang berubah: review manusia 190/190 valid (`Samuel Aaron`), rationale v2, training QLoRA v2 (`1 epoch`, `LR 1e-4`), seleksi valid terkunci (`v1` menang chrF++ `75,85` vs `75,38`), evaluasi test final (`test_indomain` 342 + `test_ood` 100 → `reports/eval_predictions.csv` 442 baris), merge penuh + verifikasi reload di Drive, kalibrasi `bfloat16` di `src/finalize_model.py`, pengecualian EOL `valid-v1-annotations.csv` di `.gitattributes` dan pelacakan `reports/eval_predictions.csv` di `.gitignore`, serta pembaruan `reports/evaluation_report.md`, `reports/README.md`, `reports/t005-final/`, `docs/experiments.md`, `docs/handoffs/G2-model-to-deploy.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`, `README.md`, dan `CHANGELOG.md`.
- Yang belum selesai: persetujuan akhir / tanda terima Gate G2 oleh A3 sebelum memulai `T-006`.
- Perintah/verifikasi: seluruh Fase 1–4 pada run Colab `20261214T101316Z` selesai; audit 43 berkas artefak pada `reports/t005-final/` (0 bobot, 0 secret, hash cocok 100%); `python -m pytest -q` lulus (**89 passed, 35 skipped**, 0 failed).
- Blocker: Tidak ada. Tautan Google Drive model merged tersedia di `docs/handoffs/G2-model-to-deploy.md`.
