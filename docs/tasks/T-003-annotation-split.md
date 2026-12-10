# T-003 — Anotasi, kurasi OOD, dan split dataset

- Gate: G0
- Owner: A1 — Samuel Aaron (`103012580024`)
- Status: SELESAI
- Dependency: T-002

## Tujuan

Menghasilkan dataset paralel final (`train`, `valid`, `test_indomain`, `test_ood`) yang bersih, bebas leakage, sesuai schema, serta terdokumentasi di `data/DATASET_CARD.md`.

## File yang boleh diubah

- `src/prepare_data.py`
- `data/processed/`
- `data/DATASET_CARD.md`
- `docs/tasks/T-003-annotation-split.md`

## File read-only

- `data/raw/`
- `prompts/system_id.txt`
- `schemas/dataset.schema.json`

## Input

- `data/interim/stif_pairs.csv`
- `data/interim/parallel_pairs.jsonl`
- 50 pasangan OOD A1 (`ood-0001`–`ood-0050`) + 50 pasangan OOD kontribusi Marthin (`M01`–`M50` dari `feat/T-003-marthin-ood`, diarsipkan ke `data/interim/draf_ood_marthin.txt`)

## Output

- `data/processed/train.jsonl` (2.132 pasang)
- `data/processed/valid.jsonl` (270 pasang)
- `data/processed/test_indomain.jsonl` (347 pasang)
- `data/processed/test_ood.jsonl` (100 pasang: 50 `gaming` + 50 `kampus`)
- `data/DATASET_CARD.md`

## Acceptance criteria

- [x] Seluruh file JSONL valid terhadap `schemas/dataset.schema.json`.
- [x] Tidak ada exact/near-duplicate lintas split.
- [x] Domain OOD (`gaming`, `kampus`) tidak masuk ke `train` atau `valid`.
- [x] `data/DATASET_CARD.md` lengkap berisi statistik, lisensi, dan panduan anotasi.
- [x] `make check` (`pytest -q`) lulus tanpa error.

## Perintah

```bash
python src/prepare_data.py
pytest -q
```

## Known issues

- Seluruh `data/processed/*.jsonl` kini berstatus **frozen** setelah Gate G0 (`PASS`) dan tidak boleh diubah di tahap A2/A3/A4.

## Handoff

- Apa yang berubah: Branch `origin/feat/T-003-marthin-ood` di-merge ke `main`; 50 pasangan OOD Marthin dikonversi dan dirapikan menjadi `ood-0051`–`ood-0100` (konfirmasi A1: `M35` `mantul` = bergema di audio tim, `M40` `recall` dipertahankan sebagai fitur recall; typo `yg yang` di `M41` diperbaiki), lalu `draf_ood_marthin.txt` dipindahkan ke `data/interim/`. `src/prepare_data.py` diperluas untuk membangun `train.jsonl` (2.132), `valid.jsonl` (270), dan `test_indomain.jsonl` (347) bebas leakage, serta `data/DATASET_CARD.md` dan `reports/data_stats.md` diperbarui.
- Yang belum selesai: Gate `G0` telah lulus; estafet dilanjutkan ke **A2 (Marthin)** untuk `T-004` (baseline & QLoRA v1 di Google Colab).
- Perintah yang sudah dijalankan: `git merge --no-ff origin/feat/T-003-marthin-ood`, `python src/prepare_data.py ...`, audit anti-leakage lintas 4 split (`0` overlap exact/near-duplicate), dan `pytest -q` (**14 passed**).
- Blocker: Tidak ada.
