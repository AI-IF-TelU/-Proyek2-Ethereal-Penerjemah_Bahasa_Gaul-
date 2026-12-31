# Video Demo & Slide Presentasi BAKUIN

- **Slide presentasi revisi final (12 slide, 16:9 + diversifikasi & deployment publik):** [`video/slides_revisi.md`](slides_revisi.md) · [`video/slides_revisi.pdf`](slides_revisi.pdf) · [`video/slides_revisi.pptx`](slides_revisi.pptx)
- **Slide presentasi versi awal (17 Desember 2026):** [`video/slides.md`](slides.md) · [`video/slides.pdf`](slides.pdf)
- **Dokumen Laporan Proyek 2:** [`docs/laporan.pdf`](../docs/laporan.pdf) · [`docs/laporan.md`](../docs/laporan.md)
- **URL Video Demo (5–8 menit):** `TBD — menunggu rekaman & unggahan pada tahap 4B (18–24 Desember 2026)`
- **Target Durasi:** 6–7 menit
- **Pembicara:** Seluruh anggota Kelompok Ethereal (`A1` Samuel Aaron, `A2` Marthin M. Tambunan, `A3` Hafiz Fajar Ramadhan, `A4` Muhammad Rafiq Abdurrasyid)

## Pembagian Bab Video & Pembicara

| Waktu | Bab | Pembicara | Materi & Visual yang Ditampilkan |
|---|---|---|---|
| `00:00 – 01:00` | 1. Masalah & Tujuan | **A4 — Muhammad Rafiq Abdurrasyid** | Latar belakang slang Indonesia, keterbatasan kamus, masalah *drift* pada base model, ringkasan arsitektur lokal (`docs/tutorial.md`). |
| `01:00 – 02:30` | 2. Dataset `v1.1-mit-clean` | **A1 — Samuel Aaron** | Sumber STIF + kurasi OOD (`2.359` pasang, 100% MIT), proses cleaning (`src/prepare_data.py`), sanitasi PII/resi, dan audit 0 kebocoran (`docs/images/dataset_stats.png`). |
| `02:30 – 04:00` | 3. Fine-Tuning QLoRA & Evaluasi | **A2 — Marthin M. Tambunan** | Config QLoRA 4-bit `Qwen2.5-3B-Instruct`, kurva loss `v1` vs `v2` (`docs/images/loss_v1.png`, `loss_v2.png`), perbandingan skor `test_indomain` (`chrF++ 73,39` vs Base `40,86`) dan `test_ood` (`44,25` vs `40,63`). |
| `04:00 – 06:00` | 4. Demo Lokal Ollama & Streamlit | **A3 — Hafiz Fajar Ramadhan** | Verifikasi GGUF `Q4_K_M`, uji `ollama run bakuin-tuned`, dan demo live `streamlit run src/app.py` dengan skenario CS, umum, kampus, gaming, serta kasus kegagalan terkontrol (`ood-0001`). |
| `06:00 – 07:00` | 5. QA, Keterbatasan & Penutup | **A4 — Muhammad Rafiq Abdurrasyid** | Hasil `pytest`, rekap *human evaluation*, keterbatasan *domain shift* OOD, dan tautan repositori serta tutorial PDF. |
