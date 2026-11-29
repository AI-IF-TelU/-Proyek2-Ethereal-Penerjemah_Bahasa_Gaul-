# T-003 — Anotasi, kurasi OOD, dan split dataset

- Gate: G0
- Owner: A1 — Samuel Aaron (`103012580024`)
- Status: BELUM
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
- Kurasi manual 100+ kalimat OOD (`gaming`, `kampus`, dan slang baru) dari 4 anggota

## Output

- `data/processed/train.jsonl`
- `data/processed/valid.jsonl`
- `data/processed/test_indomain.jsonl`
- `data/processed/test_ood.jsonl`
- `data/DATASET_CARD.md`

## Acceptance criteria

- [ ] Seluruh file JSONL valid terhadap `schemas/dataset.schema.json`.
- [ ] Tidak ada exact/near-duplicate lintas split.
- [ ] Domain OOD (`gaming`, `kampus`) tidak masuk ke `train` atau `valid`.
- [ ] `data/DATASET_CARD.md` lengkap berisi statistik, lisensi, dan panduan anotasi.
- [ ] `make check` (`pytest -q`) lulus tanpa error.

## Perintah

```bash
make data
make check
```

## Known issues

- Pastikan `test_ood` dan `test_indomain` dibekukan setelah Gate G0 lulus.

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
