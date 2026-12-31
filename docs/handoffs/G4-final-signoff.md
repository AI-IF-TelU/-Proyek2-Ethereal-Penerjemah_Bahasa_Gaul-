# Handoff G4 — Final Sign-off

- Tanggal: 2026-12-31 (Finalisasi diversifikasi & kelengkapan repo 31 Desember)
- Owner: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`) & A2 — Marthin M. Tambunan (`103012580055`, Admin Repo)
- Reviewer: Seluruh anggota Kelompok Ethereal (`A1`–`A4`)
- Status: READY_FOR_FINAL_SUBMISSION (3 syarat kelengkapan repo terpenuhi: info deployment publik + dokumen laporan PDF + slide presentasi revisi + diversifikasi Neuro-Symbolic terukur; `pytest` 107 passed, 34 skipped)
- Gate: G4

## Artefak

- **Dokumen Laporan Proyek 2:** `docs/laporan.md` & `docs/laporan.pdf` (10 halaman, dilengkapi analisis diversifikasi, ablasi Hybrid Guardrail, dan info deployment publik & lokal)
- **Panduan Replikasi Teknis:** `docs/tutorial.md` & `docs/tutorial.pdf` (12 halaman)
- **Slide Presentasi Revisi Final:** `video/slides_revisi.md`, `video/slides_revisi.pptx`, `video/slides_revisi.pdf` (12 slide 16:9) + arsip awal `video/slides.{md,pdf}`
- **Info & Paket Deployment Publik:** `docs/deployment.md`, `deploy/hf_space/` (Docker SDK 16 GB RAM CPU), `scripts/deploy_hf_space.py`, serta model merged publik di Google Drive (14/14 SHA-256)
- **Diversifikasi Neuro-Symbolic & Produksi:** `src/hybrid_normalizer.py`, `src/llm_backend.py`, `src/api.py` (FastAPI), `src/app.py` (Streamlit 4-Tab), `src/eval_hybrid.py`, `reports/hybrid_ablation.md`, `docs/images/hybrid_ablation_comparison.png`, `tests/test_hybrid_and_api.py`
- **Aset Evaluasi & Visual:** `docs/images/` (`dataset_stats.png`, `loss_v1.png`, `loss_v2.png`, `hybrid_ablation_comparison.png`, `ui_demo_side_by_side.png`), `reports/evaluation_report.md`, `reports/eval_predictions.csv`, `reports/human_eval.csv`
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
