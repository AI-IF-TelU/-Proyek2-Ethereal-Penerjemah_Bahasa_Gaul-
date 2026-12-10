# Progress Proyek BAKUIN — Kelompok Ethereal

Terakhir diperbarui: 2026-12-10
Metode: Waterfall 4 Tahap Berurutan (A1 → A2 → A3 → A4)
Tenggat resmi: Presentasi 17 Desember 2026 · Commit final 24 Desember 2026
Tim: A1 Samuel Aaron (`103012580024`) · A2 Marthin M. Tambunan (`103012580055`) · A3 Hafiz Fajar Ramadhan (`103012430027`) · A4 Muhammad Rafiq Abdurrasyid (`103012400240`)

## Ringkasan Gate

| Gate | Owner | Status | Bukti | Reviewer | Tanggal |
|---|---|---|---|---|---|
| G0 Dataset | A1 | SELESAI | `data/processed/` (2.849 pasang) & `docs/handoffs/G0-data-to-ml.md` | A2 (Marthin) | 2026-12-10 |
| G1 Training v1 | A2 | BELUM | - | - | - |
| G2 Model final | A2 | BELUM | - | - | - |
| G3 Deployment | A3 | BELUM | - | - | - |
| G4 QA & docs | A4 | BELUM | - | - | - |

## Task

| ID | Task | Owner | Gate | Status | Artefak | Blocker | Update |
|---|---|---|---|---|---|---|---|
| T-001 | Audit sumber dan lisensi | A1 | G0 | SELESAI | `data/SOURCES.md` | - | 2026-12-07 |
| T-002 | Cleaning dan dedup | A1 | G0 | SELESAI | `data/interim/`, `reports/data_stats.md`, `data/lexicon/combined_slang.json` | - | 2026-12-07 |
| T-003 | Anotasi dan split | A1 | G0 | SELESAI | `data/processed/`, `data/DATASET_CARD.md`, `docs/handoffs/G0-data-to-ml.md` | - | 2026-12-10 |
| T-004 | Baseline dan QLoRA v1 | A2 | G1 | BELUM | `reports/training_report.md` | - | - |
| T-005 | Evaluasi dan QLoRA v2 | A2 | G2 | BELUM | `reports/evaluation_report.md` | - | - |
| T-006 | Export GGUF | A3 | G3 | BELUM | `models/gguf/` | - | - |
| T-007 | Ollama dan UI | A3 | G3 | BELUM | `src/app.py` | - | - |
| T-008 | Tutorial dan QA | A4 | G4 | BELUM | `docs/tutorial.md` | - | - |
| T-009 | Video/slide | A4 | G4 | BELUM | `video/link.md` | - | - |

## Kontribusi untuk T-003

- Marthin menyerahkan 50 draf pasangan OOD (`M01`–`M50`: 25 kampus, 25 gaming) via branch `feat/T-003-marthin-ood`.
- A1 telah meninjau dan mengonfirmasi `M35` (`mantul` = bergema) & `M40` (`recall` = fitur recall), merapikan typo minor (`M41`), lalu menggabungkannya dengan 50 OOD A1 menjadi **100 pasangan `test_ood.jsonl`** (`ood-0001`–`ood-0100`).
- Seluruh 4 split final (`train=2.132`, `valid=270`, `test_indomain=347`, `test_ood=100`; total **2.849** pasang) telah lolos audit anti-leakage dan validasi `pytest -q` (**14 passed**). Gate `G0` berstatus `SELESAI` (`PASS`) dan estafet berpindah ke `A2`.

## Status

- `BELUM` — belum masuk tahap
- `SEDANG` — sedang dikerjakan oleh owner tahap aktif
- `REVIEW` — menunggu review anggota tahap berikutnya
- `SELESAI` — artefak ada dan acceptance criteria terpenuhi
- `BLOCKED` — terhambat / butuh keputusan *cutoff*

## Aturan update

1. Update setiap Jumat.
2. Jangan menandai `SELESAI` tanpa link artefak.
3. Gate review ditulis di `docs/handoffs/`.
4. Sinkronkan dengan GitHub Projects.
