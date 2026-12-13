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

- Parallel corpus mengandung banyak noise, iklan/promosi, normalisasi rusak, dan tidak memiliki file `LICENSE` eksplisit sehingga dikecualikan penuh dari `data/processed/` mulai revisi `v1.1-mit-clean` (2026-12-13).

## Handoff

- Apa yang berubah: Mengimplementasikan dan memperbarui pipeline cleaning di `src/prepare_data.py` (`v1.1-mit-clean`, 2026-12-13): sanitasi PII (kontak & alamat `RT/RW`/`Kp.`), ringkasan `xxxnumberxxx` beruntun (`0` artefak `3 3`), filter kode resi/invoice/struk `sn/ref`/nomor termasking, konsistensi angka input vs output, filter kalimat berbahasa Inggris penuh, pembersihan tanda baca sisa mention & karakter kontrol Unicode, deduplikasi exact + near-duplicate (`test > dev > train`), pembangun kamus MIT (`data/lexicon/combined_slang.json`), dan generator `reports/data_stats.md`. Hasil bersih STIF MIT: **2.259** (`train=1.727`, `dev=190`, `test=342`), interim `parallel-corpus` **3.805** (dikecualikan dari split final), dan kamus MIT **3.506** entri.
- Yang belum selesai: Gate `G0` (`T-002` & `T-003`, `v1.1-mit-clean`) telah selesai; lanjut estafet `A2` (`T-004`).
- Perintah yang sudah dijalankan: `python src/prepare_data.py`, `python src/baseline_dictionary.py --lexicon data/lexicon/combined_slang.json --text "..."`, dan `pytest -q` (**45 passed**).
- Blocker: Tidak ada.
