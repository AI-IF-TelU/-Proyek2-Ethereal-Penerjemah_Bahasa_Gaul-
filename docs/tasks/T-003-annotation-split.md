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
- [Draf kontribusi Marthin](../../draf_ood_marthin.txt): 50 pasangan tambahan (25 kampus, 25 gaming), berbantuan AI dan disunting Marthin; bahan review, bukan data final.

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

- Apa yang berubah: tersedia `draf_ood_marthin.txt` berisi M01-M50, masing-masing dengan kalimat gaul, versi baku, dan padanan istilah. Kontribusi Marthin diserahkan kepada A1 untuk kurasi T-003.
- Yang belum selesai: A1 mengonfirmasi makna `mantul` (M35) dan fitur `recall` (M40), meninjau kesetiaan makna seluruh pasangan, menetapkan ID final/sumber/lisensi dan persetujuan pemakaian, lalu memeriksa exact/near-duplicate lintas split sebelum mengintegrasikan pasangan yang diterima sebagai `test_ood`. Domain kampus/gaming tidak dimasukkan ke `train` atau `valid`.
- Perintah yang sudah dijalankan: pemeriksaan Python read-only terhadap 50 blok draf (jumlah 25/25, urutan M01-M50, keselarasan istilah, angka, keunikan input, dan exact-duplicate terhadap 50 input OOD existing); `"C:/Users/autoc/anaconda3/python.exe" -m pytest -q` menghasilkan **11 passed**. Python default belum memiliki `pytest`; pemeriksaan dijalankan melalui interpreter Anaconda yang tersedia.
- Blocker: bukan penghalang untuk memulai kurasi; dua tafsiran dan metadata pemakaian draf belum diputuskan. Pemeriksaan draf dan test suite tidak menggantikan review manusia atau pemeriksaan leakage lintas seluruh split. Dataset final, schema, owner, dan gate tidak diubah.
