# T-002 — Cleaning dan deduplikasi dataset

- Gate: G0
- Owner: A1 — Samuel Aaron (`103012580024`)
- Status: SELESAI
- Dependency: T-001

## Tujuan

Menghasilkan data interim yang bersih dan siap dianotasi.

## File yang boleh diubah

- `src/prepare_data.py`
- `data/interim/`
- `docs/tasks/T-002-cleaning.md`

## File read-only

- `data/raw/`
- `data/processed/`
- `prompts/system_id.txt`

## Input

- `data/raw/stif/`
- `data/raw/parallel/`

## Output

- `data/interim/stif_pairs.csv`
- `data/interim/parallel_pairs.jsonl`
- `reports/data_stats.md`

## Acceptance criteria

- [x] Tidak ada duplikat exact.
- [x] Tidak ada PII.
- [x] Pasangan yang hanya berbeda kapitalisasi/tanda baca dibuang.
- [x] Jumlah pasangan dilaporkan.
- [x] `make check` lulus.

## Perintah

```bash
make data
make check
```

## Known issues

- Parallel corpus mengandung banyak noise dan placeholder.

## Handoff

- Apa yang berubah: Mengimplementasikan pipeline cleaning, sanitasi PII/placeholder, filter kualitas, deduplikasi exact + near-duplicate, pembangun kamus MIT (`data/lexicon/combined_slang.json`), dan generator `reports/data_stats.md` di `src/prepare_data.py`. Hasil bersih: STIF `2,339` (`train=1796`, `dev=196`, `test=347`), Parallel Corpus `3,943` (total `6,282` pasangan dari `7,408` mentah), dan kamus MIT `3,506` entri.
- Yang belum selesai: Lanjut `T-003` — menyaring subset terbaik `parallel-corpus` untuk `train.jsonl`/`valid.jsonl`, menggabungkan 100 kalimat OOD (`gaming` & `kampus`) setoran tim, validasi schema `pytest -q`, dan menulis `data/DATASET_CARD.md` + `docs/handoffs/G0-data-to-ml.md`.
- Perintah yang sudah dijalankan: `python src/prepare_data.py ...`, `python src/baseline_dictionary.py --lexicon data/lexicon/combined_slang.json --text "..."`, dan `pytest -q`.
- Blocker: Menunggu setoran masing-masing 25 kalimat OOD (`gaming` & `kampus`) dari anggota tim untuk `T-003`. Catatan untuk `T-003`: output `parallel-corpus` masih lebih informal/noisy dibanding STIF sehingga perlu penyaringan/kurasi tambahan sebelum masuk `train.jsonl`.
