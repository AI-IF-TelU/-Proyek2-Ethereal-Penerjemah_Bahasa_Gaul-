# T-002 — Cleaning dan deduplikasi dataset

- Gate: G0
- Owner: A1 — Samuel Aaron (`103012580024`)
- Status: BELUM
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

- [ ] Tidak ada duplikat exact.
- [ ] Tidak ada PII.
- [ ] Pasangan yang hanya berbeda kapitalisasi/tanda baca dibuang.
- [ ] Jumlah pasangan dilaporkan.
- [ ] `make check` lulus.

## Perintah

```bash
make data
make check
```

## Known issues

- Parallel corpus mengandung banyak noise dan placeholder.

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
