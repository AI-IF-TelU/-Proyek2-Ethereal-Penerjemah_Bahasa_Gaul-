# T-001 — Audit sumber dan lisensi dataset

- Gate: G0
- Owner: A1 — Samuel Aaron (`103012580024`)
- Status: BELUM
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

- [ ] Semua sumber punya URL dan lisensi.
- [ ] Data dengan lisensi tidak jelas ditandai.
- [ ] Tidak ada file mentah yang di-commit.
- [ ] `data/SOURCES.md` diperbarui.

## Perintah

```bash
make check
```

## Known issues

- Sebagian sumber tidak punya lisensi eksplisit.

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
