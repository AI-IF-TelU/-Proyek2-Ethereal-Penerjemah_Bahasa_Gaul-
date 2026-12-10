# Handoff G0 — Data ke ML

- Tanggal: 2026-12-10
- Owner: A1 — Samuel Aaron (`103012580024`)
- Reviewer: A2 — Marthin M. Tambunan (`103012580055`)
- Status: PASS
- Gate: G0

## Artefak

- `data/processed/train.jsonl` — **2.132** pasangan (`1.796 stif` + `336 parallel-corpus`)
- `data/processed/valid.jsonl` — **270** pasangan (`196 stif` + `74 parallel-corpus`)
- `data/processed/test_indomain.jsonl` — **347** pasangan (`347 stif`)
- `data/processed/test_ood.jsonl` — **100** pasangan (`50 gaming` + `50 kampus`: `50 A1` + `50 A2`)
- `data/lexicon/combined_slang.json` — **3.506** entri kamus MIT (untuk baseline kamus di `T-004`)
- `data/DATASET_CARD.md`
- `data/SOURCES.md`
- `reports/data_stats.md`

## Acceptance criteria

- [x] Skrip `prepare_data.py` bisa dijalankan ulang secara deterministik (`seed=42`).
- [x] Tidak ada leakage exact maupun near-duplicate (`Jaccard 3-gram >= 0.90`) lintas split (`0` kebocoran).
- [x] Domain `gaming` dan `kampus` terisolasi penuh hanya di `test_ood.jsonl`.
- [x] Lisensi tercatat (`MIT` untuk STIF, kamus, dan OOD manual; `research-only` untuk subset `parallel-corpus`).
- [x] Statistik, contoh, dan validasi schema (`pytest -q` **14 passed**) lulus.

## Known issues

- Data training masih didominasi domain `customer-service` (STIF ~84%); evaluasi OOD pada `test_ood.jsonl` menjadi pengukur utama generalisasi.
- `parallel-corpus` berstatus `research-only` tanpa file `LICENSE` eksplisit (tetap sitasi paper saat publikasi).

## Keputusan

**PASS** — Seluruh artefak `G0` terpenuhi dan `data/processed/*.jsonl` ditetapkan berstatus **frozen**. Tongkat estafet Waterfall diserahkan ke **A2 (Marthin)** untuk memulai Tahap 2 (`T-004` & `T-005`).

## Next owner

A2 — Marthin M. Tambunan (`103012580055`)
