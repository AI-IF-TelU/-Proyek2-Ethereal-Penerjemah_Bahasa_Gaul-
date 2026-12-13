# Progress Proyek BAKUIN — Kelompok Ethereal

Terakhir diperbarui: 2026-12-13
Metode: Waterfall 4 Tahap Berurutan (A1 → A2 → A3 → A4)
Tenggat resmi: Presentasi 17 Desember 2026 · Commit final 24 Desember 2026
Tim: A1 Samuel Aaron (`103012580024`) · A2 Marthin M. Tambunan (`103012580055`) · A3 Hafiz Fajar Ramadhan (`103012430027`) · A4 Muhammad Rafiq Abdurrasyid (`103012400240`)

## Ringkasan Gate

| Gate | Owner | Status | Bukti | Reviewer | Tanggal |
|---|---|---|---|---|---|
| G0 Dataset | A1 | SELESAI (`v1.1-mit-clean`) | `data/processed/` (2.359 pasang, 100% MIT) & `docs/handoffs/G0-data-to-ml.md` | A2 (Marthin) | 2026-12-13 |
| G1 Training v1 | A2 | SELESAI (PASS) | `reports/g1-colab/`, `reports/training_report.md`, handoff G1 | Pengguna: G1 PASS diterima eksplisit | 2026-12-13 |
| G2 Model final | A2 | SEDANG | Implementasi T-005 pada branch `feat/T-005-evaluation` | - | 2026-12-13 |
| G3 Deployment | A3 | BELUM | - | - | - |
| G4 QA & docs | A4 | BELUM | - | - | - |

## Task

| ID | Task | Owner | Gate | Status | Artefak | Blocker | Update |
|---|---|---|---|---|---|---|---|
| T-001 | Audit sumber dan lisensi | A1 | G0 | SELESAI | `data/SOURCES.md` | - | 2026-12-07 |
| T-002 | Cleaning dan dedup | A1 | G0 | SELESAI | `src/prepare_data.py`, `reports/data_stats.md`, `data/lexicon/combined_slang.json` | - | 2026-12-13 |
| T-003 | Anotasi dan split | A1 | G0 | SELESAI | `data/processed/` (`v1.1-mit-clean`), `data/DATASET_CARD.md`, `docs/handoffs/G0-data-to-ml.md` | - | 2026-12-13 |
| T-004 | Baseline dan QLoRA v1 | A2 | G1 | SELESAI | Metadata Colab di `reports/g1-colab/`, adapter final di Drive | - | 2026-12-13 |
| T-005 | Evaluasi dan QLoRA v2 | A2 | G2 | SEDANG | Evaluator, finalizer, notebook `02`, `reports/evaluation_report.md` | Colab pengguna + review nyata valid; skor/model final belum tersedia | Sesudah penerimaan G1 |
| T-006 | Export GGUF | A3 | G3 | BELUM | `models/gguf/` | - | - |
| T-007 | Ollama dan UI | A3 | G3 | BELUM | `src/app.py` | - | - |
| T-008 | Tutorial dan QA | A4 | G4 | BELUM | `docs/tutorial.md` | - | - |
| T-009 | Video/slide | A4 | G4 | BELUM | `video/link.md` | - | - |

## Kontribusi & Revisi Dataset G0 (`v1.1-mit-clean`)

- Marthin menyerahkan 50 draf pasangan OOD (`M01`–`M50`: 25 kampus, 25 gaming) via branch `feat/T-003-marthin-ood`.
- A1 telah meninjau dan mengonfirmasi `M35` (`mantul` = bergema) & `M40` (`recall` = fitur recall), merapikan typo minor (`M41`), lalu menggabungkannya dengan 50 OOD A1 menjadi **100 pasangan `test_ood.jsonl`** (`ood-0001`–`ood-0100`).
- Pada **2026-12-13**, A1 menindaklanjuti 3 temuan audit A2 (kode resi & pengulangan `3 3`/mismatch angka, lisensi `parallel-corpus` non-MIT, serta spam/normalisasi rusak pada `parallel-corpus`) sekaligus menyaring PII alamat RT/RW, struk `sn/ref`, baris berbahasa Inggris penuh, serta artefak tanda baca/Unicode dengan merilis versi disetujui **`v1.1-mit-clean`**: `train=1.727`, `valid=190`, `test_indomain=342`, `test_ood=100` (total **2.359** pasang, **100% `MIT`**, `0` kode resi, `0` mismatch angka, `0` kebocoran lintas split; `pytest -q` **45 passed**). Gate `G0` berstatus `SELESAI` (`PASS`) dan siap digunakan A2 untuk `T-004`.

## Pelaksanaan T-004

- Implementasi QLoRA, baseline valid, konfigurasi terkunci, dan notebook Colab tersedia pada branch `feat/T-004-training`; dataset/prompt frozen tidak diubah. Lihat [laporan hasil nyata](../reports/training_report.md).
- Baseline kamus telah dijalankan pada 190 valid. Tokenizer Qwen 3B yang dipin berhasil memproses seluruh 1.727 train dan 190 valid tanpa truncation (maksimum 267 token, batas 512).
- Verifikasi: `pytest -q` **61 passed**, notebook valid dengan 11 sel kode tanpa output tersimpan, serta smoke model kecil sungguhan enam langkah dengan adapter save/reload/inference. Smoke CPU tanpa kuantisasi bukan hasil QLoRA final. Default sumber notebook adalah upload ZIP karena repository private; tidak ada token tertanam.
- Run Colab final telah diterima: Qwen 3B, L4 CUDA/bfloat16, 648 langkah; valid loss 1,712339 menjadi 0,487892 pada checkpoint-200. Baseline kamus/base masing-masing memiliki 190 prediksi valid. Adapter final identik bytewise dengan checkpoint-200; checksum data/prompt sesuai. Pengguna menerima G1 PASS dan mengizinkan T-005.

## Pelaksanaan T-005

- Implementasi evaluasi kamus/base/tuned, BLEU/chrF++/BERTScore, worksheet E1-E8, seleksi valid-only, dan merge/reload tersedia. Suite **124 passed**; smoke model kecil sungguhan berhasil dari evaluasi hingga merge tersimpan dan reload. Ini bukan hasil kualitas Qwen 3B.
- Notebook `02_colab_evaluate_and_merge.ipynb` harus dijalankan per fase. Langkah langsung: setup + Fase 1 pada 190 valid, unduh worksheet, review nyata, baru training v2. Seleksi dikunci sebelum membuka test.
- G2 belum PASS. Runtime Colab pengguna belum terhubung ke sesi ini; tidak ada skor final, review manusia, atau model merged Qwen 3B yang diklaim. Lihat [status dan bukti verifikasi](../reports/evaluation_report.md).

## Status

- `BELUM` — belum masuk tahap
- `SEDANG` — sedang dikerjakan oleh owner tahap aktif
- `REVIEW` — menunggu review anggota tahap berikutnya
- `SELESAI` — artefak ada dan acceptance criteria terpenuhi
- `BLOCKED` — terhambat / butuh keputusan *cutoff*

## Aturan update

1. Update setiap Jumat.
2. Jangan menandai `SELESAI` tanpa link artefak.
3. Gate review ditulis di `docs/handoffs/`.
4. Sinkronkan dengan GitHub Projects.
