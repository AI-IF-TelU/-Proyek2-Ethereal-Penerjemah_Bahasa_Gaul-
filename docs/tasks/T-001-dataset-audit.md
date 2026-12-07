# T-001 — Audit sumber dan lisensi dataset

- Gate: G0
- Owner: A1 — Samuel Aaron (`103012580024`)
- Status: SELESAI
- Dependency: none

## Tujuan

Memastikan semua sumber data, lisensi, dan ukuran diketahui sebelum data dipakai.

## File yang boleh diubah

- `data/SOURCES.md`
- `docs/tasks/T-001-dataset-audit.md`

## File read-only

- `data/raw/`
- `AGENTS.md`

## Input

- Daftar sumber di `data/SOURCES.md`.

## Output

- Tabel sumber lengkap dengan URL, lisensi, tanggal akses, ukuran, status.
- Catatan sumber yang tidak boleh di-commit.

## Acceptance criteria

- [x] Semua sumber punya URL dan lisensi.
- [x] Data dengan lisensi tidak jelas ditandai.
- [x] Tidak ada file mentah yang di-commit.
- [x] `data/SOURCES.md` diperbarui.

## Perintah

```bash
make check
```

## Known issues

- Sebagian sumber tidak punya lisensi eksplisit.

## Handoff

- Apa yang berubah: 4 repositori dataset utama (`stif`, `parallel`, `indo-collex`, `nlp-bahasa-resources`) diunduh ke `data/raw/` (ter-ignore `.gitignore`) dan diaudit format/baris/lisensinya; `data/SOURCES.md` diperbarui dengan tanggal akses `2026-12-07`, commit hash, jumlah baris aktual, serta catatan format untuk `T-002`.
- Yang belum selesai: Lanjut ke `T-002` (cleaning, ekstraksi `src/prepare_data.py`, deduplikasi, dan bangun `data/lexicon/combined_slang.json`) serta pengumpulan 100 kalimat OOD (`gaming` & `kampus`) untuk `T-003`.
- Perintah yang sudah dijalankan: `git clone --depth 1` (4 repo), audit Python read-only, `python src/prepare_data.py --dry-run`, dan `pytest -q`.
- Blocker: Tidak ada. Catatan teknis: `stif` memakai file paralel `.inf`/`.for` dengan spasi sebelum tanda baca, sedangkan `parallel` memakai blok `-----`/`~~~~~` dengan target lowercase + `[mention]`.
