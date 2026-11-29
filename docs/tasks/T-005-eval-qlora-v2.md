# T-005 — Evaluasi, error analysis, QLoRA v2, dan merge model

- Gate: G2
- Owner: A2 — Marthin M. Tambunan (`103012580055`)
- Status: BELUM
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

## File read-only

- `data/processed/`
- `prompts/system_id.txt`
- `schemas/dataset.schema.json`

## Input

- Adapter QLoRA v1 di `models/adapter/`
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
- [ ] `make check` lulus.

## Perintah

```bash
make eval
make check
```

## Known issues

- Jika training dijalankan di Google Colab, unggah `models/merged/` ke Google Drive / Hugging Face Hub dan cantumkan tautannya di `docs/handoffs/G2-model-to-deploy.md`.

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
