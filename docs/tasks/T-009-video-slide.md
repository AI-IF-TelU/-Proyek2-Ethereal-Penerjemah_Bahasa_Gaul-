# T-009 — Slide presentasi, video demo, dan finalisasi rubrik

- Gate: G4
- Owner: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- Status: BELUM
- Dependency: T-007

## Tujuan

Menyiapkan slide presentasi untuk **17 Desember 2026**, merekam video tutorial/demo 5–8 menit, serta memastikan seluruh handoff `G0`–`G4` dan `docs/PROGRESS.md` lengkap sebelum commit final **24 Desember 2026**.

## File yang boleh diubah

- `video/link.md`
- `docs/PROGRESS.md`
- `docs/handoffs/`
- `docs/tasks/T-009-video-slide.md`

## File read-only

- `data/processed/`
- `prompts/system_id.txt`
- `configs/qlora_qwen3b.yaml`

## Input

- Hasil evaluasi dan tabel *before/after* (`reports/`)
- Demo UI lokal `src/app.py`
- `docs/tutorial.md`

## Output

- Slide presentasi (siap sebelum 17 Desember)
- Rekaman video demo & tutorial 5–8 menit tertaut di `video/link.md`
- Seluruh file handoff `docs/handoffs/G0-*.md` hingga `G4-*.md` berstatus `PASS`

## Acceptance criteria

- [ ] Slide presentasi mencakup pembagian bicara 4 anggota dan demo live lokal.
- [ ] Video demo 5–8 menit dapat diakses dan tautannya tercatat di `video/link.md`.
- [ ] Seluruh checklist rubrik pada `docs/RENCANA_PROYEK.md` terpenuhi sebelum 24 Desember.
- [ ] `make check` lulus.

## Perintah

```bash
make check
```

## Known issues

- Freeze materi demo pada 16 Desember malam untuk menghindari masalah saat presentasi 17 Desember.

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
