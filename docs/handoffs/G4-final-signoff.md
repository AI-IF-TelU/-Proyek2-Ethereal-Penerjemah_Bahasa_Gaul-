# Handoff G4 — Final Sign-off

- Tanggal: 2026-12-16
- Owner: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- Reviewer: Menunggu review anggota tim (`A1`/`A2`/`A3`)
- Status: READY_FOR_REVIEW (Tahap 4A / Pra-Presentasi 17 Des selesai; final `PASS` menunggu isian 2 penilai `reports/human_eval.csv`, URL video di `video/link.md`, screenshot Ollama CLI, dan sign-off reviewer sebelum 24 Des)
- Gate: G4

## Artefak

- `docs/tutorial.md` & `docs/tutorial.pdf` (tutorial replikasi 14 bagian dari *fresh clone* + output CLI nyata + troubleshooting)
- `docs/images/` (`dataset_stats.png`, `loss_v1.png`, `loss_v2.png`, `ui_demo_side_by_side.png`)
- `reports/evaluation_report.md` & `reports/eval_predictions.csv` (442 baris test)
- `reports/human_eval.csv` (template 40 sampel *stratified* untuk 2 penilai + protokol di `docs/evaluation.md`)
- `video/slides.md` & `video/slides.pdf` (10 slide presentasi 16:9 dengan pembagian bicara `A1`–`A4`)
- `video/link.md` (rundown bab video demo 5–8 menit; tautan masih `TBD`)
- Handoff `G0`–`G3` berstatus `PASS` di `docs/handoffs/`

## Acceptance criteria

- [x] Tutorial bisa diikuti dari fresh clone (`docs/tutorial.md` & `docs/tutorial.pdf`, diverifikasi via `.venv/bin/python -m pytest -q` serta CLI dry-run).
- [x] Semua bukti before/after ada (`reports/evaluation_report.md`, `reports/eval_predictions.csv`, `docs/images/ui_demo_side_by_side.png`, dan Bagian 11 `docs/tutorial.md`).
- [x] Troubleshooting ada (Bagian 12 `docs/tutorial.md` & Bagian 6 `docs/deployment.md`).
- [x] Semua anggota punya bagian presentasi (`video/slides.md`, `video/slides.pdf`, dan `video/link.md` mencakup pembagian `A1`–`A4`).
- [ ] Tidak ada blocker kritis *(3 item tahap 4B perlu diselesaikan sebelum final sign-off 24 Des: pengisian skor 2 penilai di `reports/human_eval.csv`, unggah video demo ke `video/link.md`, dan tangkapan layar Ollama CLI di `docs/images/`)*.

## Known issues

- `reports/human_eval.csv` baru berisi 40 sampel *stratified* yang siap dinilai; kolom `r1_*` dan `r2_*` belum boleh diisi otomatis dan menunggu 2 penilai manusia.
- `video/link.md` masih mencantumkan `URL: TBD` karena rekaman video 5–8 menit dijadwalkan setelah presentasi 17 Desember (Tahap 4B: 18–24 Des).
- Mesin lokal A4 belum memiliki `ollama` dan `.gguf`, sehingga screenshot Ollama CLI di `docs/images/` menunggu tangkapan layar dari mesin ber-Ollama.

## Keputusan

**READY_FOR_REVIEW (Pra-Presentasi 17 Desember 2026).** Seluruh materi presentasi, tutorial PDF, aset kurva/statistik, template *human evaluation*, dan verifikasi `pytest` (`97 passed, 35 skipped`) siap untuk presentasi 17 Des. Status Gate G4 baru boleh diubah ke **`PASS`** setelah 3 item Tahap 4B di atas selesai dan direview oleh minimal satu anggota tim lain (`A1`/`A2`/`A3`) sebelum 24 Desember 2026.

## Next owner

All (`A1`–`A4`) — Presentasi & Demo Live 17 Des 2026, dilanjutkan penyelesaian Tahap 4B (`human_eval.csv`, video demo, screenshot Ollama CLI, dan review PR `feat/T-008-tutorial-qa` ke `main`) sebelum 24 Des 2026.
