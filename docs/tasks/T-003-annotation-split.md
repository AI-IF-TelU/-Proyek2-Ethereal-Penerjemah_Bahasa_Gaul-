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

## Output (`v1.1-mit-clean`)

- `data/processed/train.jsonl` (1.727 pasang, 100% MIT)
- `data/processed/valid.jsonl` (190 pasang, 100% MIT)
- `data/processed/test_indomain.jsonl` (342 pasang, 100% MIT)
- `data/processed/test_ood.jsonl` (100 pasang: 50 `gaming` + 50 `kampus`, 100% MIT)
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

- Apa yang berubah: Branch `origin/feat/T-003-marthin-ood` di-merge ke `main`; 50 pasangan OOD Marthin dikonversi dan dirapikan menjadi `ood-0051`–`ood-0100` (konfirmasi A1: `M35` `mantul` = bergema di audio tim, `M40` `recall` dipertahankan sebagai fitur recall; typo `yg yang` di `M41` diperbaiki), lalu `draf_ood_marthin.txt` dipindahkan ke `data/interim/`. Pada revisi `v1.1-mit-clean` (2026-12-13) menindaklanjuti 3 temuan audit A2, `src/prepare_data.py` diperbaiki agar mengecualikan `parallel-corpus` (`research-only`), meringkas `xxxnumberxxx` beruntun, memfilter kode resi/invoice alfanumerik + struk `sn/ref` + PII alamat `RT/RW` + kalimat berbahasa Inggris penuh + mismatch angka, serta membersihkan artefak tanda baca/Unicode; menghasilkan `train.jsonl` (1.727), `valid.jsonl` (190), `test_indomain.jsonl` (342), dan `test_ood.jsonl` (100) — total **2.359** pasang **100% `MIT`**, plus suite uji baru di `tests/test_prepare_data.py`.
- Yang belum selesai: Gate `G0` (`v1.1-mit-clean`) telah lulus; estafet dilanjutkan ke **A2 (Marthin)** untuk `T-004` (baseline & QLoRA v1 di Google Colab).
- Perintah yang sudah dijalankan: `python src/prepare_data.py`, audit independen 4 split (`0` kode resi, `0` mismatch angka, `0` PII alamat/kontak, `100% MIT`, `0` leakage), dan `pytest -q` (**45 passed**).
- Blocker: Tidak ada.
