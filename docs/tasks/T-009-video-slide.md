# T-009 — Slide presentasi, video demo, dan finalisasi rubrik

- Gate: G4
- Owner: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- Status: SEDANG (slide presentasi 17 Des selesai; menunggu rekaman/URL video 5–8 menit & finalisasi rubrik sebelum 24 Des)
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

- [x] Slide presentasi mencakup pembagian bicara 4 anggota dan demo live lokal (`video/slides.md` & `video/slides.pdf`).
- [ ] Video demo 5–8 menit dapat diakses dan tautannya tercatat di `video/link.md`. *(Rundown 5 bab & pembagian pembicara 4 anggota sudah ditulis di `video/link.md`; URL masih `TBD` menunggu proses rekaman & unggahan pada jendela 18–24 Des).*
- [ ] Seluruh checklist rubrik pada `docs/RENCANA_PROYEK.md` terpenuhi sebelum 24 Desember. *(Menunggu skor 2 penilai di `reports/human_eval.csv`, screenshot Ollama CLI di `docs/images/`, URL video demo, serta review final tim).*
- [x] `make check` lulus (`.venv/bin/python -m pytest -q`: `97 passed, 35 skipped`).

## Perintah

```bash
make check
```

## Known issues

- Freeze materi demo pada 16 Desember malam untuk menghindari masalah saat presentasi 17 Desember.

## Handoff

- Apa yang berubah:
  - Menyusun deck presentasi 10 slide (`video/slides.md`) lengkap dengan pembagian bicara untuk seluruh 4 anggota (`A1`–`A4`), bukti metrik & *before/after*, kurva loss, dan alur demo live lokal untuk presentasi 17 Desember 2026.
  - Mengekspor versi PDF siap tampil 16:9 di `video/slides.pdf`.
  - Melengkapi `video/link.md` dengan rundown bab video demo (00:00–07:00) dan pembagian pembicara, serta menyiapkan status pra-presentasi pada `docs/handoffs/G4-final-signoff.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`, `CHANGELOG.md`, dan `docs/prompt_logs/A4-rafiq-prompts.md`.
- Yang belum selesai:
  - Merekam & mengunggah video demo 5–8 menit lalu mengganti `URL: TBD` di `video/link.md` (18–24 Des).
  - Menutup sisa item `T-008` (isian 2 penilai `reports/human_eval.csv` dan screenshot Ollama CLI di `docs/images/`) serta review akhir Gate G4 oleh anggota tim lain.
- Perintah yang sudah dijalankan:
  - Export `video/slides.pdf` via Chrome headless (`--print-to-pdf`, 10 slide 16:9).
  - `.venv/bin/python -m pytest -q`.
- Blocker:
  - Rekaman video belum dilakukan sehingga tautan video di `video/link.md` masih `TBD`; item `reports/human_eval.csv` dan screenshot Ollama CLI pada `T-008` juga masih menunggu aksi manual/mesin Ollama.
