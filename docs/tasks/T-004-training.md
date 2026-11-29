# T-004 — Baseline dan QLoRA v1

- Gate: G1
- Owner: A2 — Marthin M. Tambunan (`103012580055`)
- Status: BELUM
- Dependency: T-003

## Tujuan

Melatih model QLoRA v1 di Google Colab (`notebooks/01_colab_finetune_and_export.ipynb`) dan membandingkan dengan baseline.

## File yang boleh diubah

- `src/train_qlora.py`
- `notebooks/01_colab_finetune_and_export.ipynb`
- `configs/qlora_qwen3b.yaml`
- `reports/training_report.md`
- `docs/experiments.md`

## File read-only

- `data/processed/`
- `prompts/system_id.txt`

## Input

- `data/processed/train.jsonl`
- `data/processed/valid.jsonl`

## Output

- `models/adapter/`
- `reports/training_report.md`
- Log training.

## Acceptance criteria

- [ ] Loss menurun logis.
- [ ] Config dan hyperparameter tercatat.
- [ ] Baseline base dan kamus tersedia.
- [ ] `make check` lulus.

## Perintah

```bash
make train
make check
```

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:

## Catatan lingkungan Google Colab

- Mount Google Drive bersama untuk menyimpan checkpoint, log training, dan `models/adapter/` (jangan di-commit ke Git).
- Gunakan runtime T4 untuk *dry-run*/debug dan L4/A100 (jika tersedia) untuk training penuh.
