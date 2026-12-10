# Changelog

Semua perubahan penting dicatat di sini. Format mengikuti Keep a Changelog.

## [Unreleased]

### Added

- Scaffold repositori BAKUIN.
- Struktur data, src, configs, prompts, schemas, tests, docs, reports.
- Template task, handoff, issue, dan pull request.
- Aturan AI di `AGENTS.md`.
- Kontribusi 50 pasangan OOD dari Marthin (`feat/T-003-marthin-ood`) diintegrasikan dengan 50 OOD Samuel menjadi 100 pasangan `data/processed/test_ood.jsonl` (50 gaming, 50 kampus).
- Gate G0 selesai (`T-001`–`T-003`): `data/processed/{train,valid,test_indomain,test_ood}.jsonl` (2.849 pasang bersih bebas leakage), `data/lexicon/combined_slang.json` (3.506 entri), `data/DATASET_CARD.md`, dan `docs/handoffs/G0-data-to-ml.md`.
