# Progress Proyek BAKUIN — Kelompok Ethereal

Terakhir diperbarui: 2026-12-31 (Finalisasi 31 Des: Diversifikasi Neuro-Symbolic BAKUIN v2 + FastAPI REST API + Batch CS + Paket Deployment Publik HF Spaces + Laporan Proyek PDF + Slide Revisi 12 Slide; `pytest`: 107 passed, 34 skipped)
Metode: Waterfall 4 Tahap Berurutan (A1 → A2 → A3 → A4)
Tenggat resmi: Presentasi 17 Desember 2026 · Commit final 24 Desember 2026
Tim: A1 Samuel Aaron (`103012580024`) · A2 Marthin M. Tambunan (`103012580055`) · A3 Hafiz Fajar Ramadhan (`103012430027`) · A4 Muhammad Rafiq Abdurrasyid (`103012400240`)

## Ringkasan Gate

| Gate | Owner | Status | Bukti | Reviewer | Tanggal |
|---|---|---|---|---|---|
| G0 Dataset | A1 | SELESAI (`v1.1-mit-clean`) | `data/processed/` (2.359 pasang, 100% MIT) & `docs/handoffs/G0-data-to-ml.md` | A2 (Marthin) | 2026-12-13 |
| G1 Training v1 | A2 | SELESAI (PASS) | `reports/g1-colab/`, `reports/training_report.md`, handoff G1 | Pengguna: G1 PASS diterima eksplisit | 2026-12-13 |
| G2 Model final | A2 | SELESAI (PASS) | `reports/evaluation_report.md`, `reports/eval_predictions.csv`, `reports/t005-final/`, `docs/handoffs/G2-model-to-deploy.md` (tautan Drive `merged/`) | A3 (Hafiz) | 2026-12-16 |
| G3 Deployment | A3 | SELESAI (PASS) | `src/export_gguf.py`, `notebooks/03_colab_export_gguf.ipynb`, `demo/Modelfile.*`, `src/app.py`, `docs/deployment.md`, `docs/images/ui_demo_side_by_side.png`, `docs/handoffs/G3-deploy-to-qa.md` | A4 (Rafiq) | 2026-12-16 |
| G4 QA & docs | A4 + A2 | FINALISASI (31 Des) | `docs/laporan.pdf`, `docs/tutorial.pdf`, `video/slides_revisi.{pptx,pdf}`, `deploy/hf_space/`, `reports/hybrid_ablation.md`, `src/hybrid_normalizer.py`, `src/api.py` | Tim (`A1`–`A4`) | 2026-12-31 |

## Task

| ID | Task | Owner | Gate | Status | Artefak | Blocker | Update |
|---|---|---|---|---|---|---|---|
| T-001 | Audit sumber dan lisensi | A1 | G0 | SELESAI | `data/SOURCES.md` | - | 2026-12-07 |
| T-002 | Cleaning dan dedup | A1 | G0 | SELESAI | `src/prepare_data.py`, `reports/data_stats.md`, `data/lexicon/combined_slang.json` | - | 2026-12-13 |
| T-003 | Anotasi dan split | A1 | G0 | SELESAI | `data/processed/` (`v1.1-mit-clean`), `data/DATASET_CARD.md`, `docs/handoffs/G0-data-to-ml.md` | - | 2026-12-13 |
| T-004 | Baseline dan QLoRA v1 | A2 | G1 | SELESAI | Metadata Colab di `reports/g1-colab/`, adapter final di Drive | - | 2026-12-13 |
| T-005 | Evaluasi dan QLoRA v2 | A2 | G2 | SELESAI | `reports/evaluation_report.md`, `reports/eval_predictions.csv`, `reports/t005-final/`, model `merged/` di Drive | - | 2026-12-15 |
| T-006 | Export GGUF | A3 | G3 | SELESAI | `src/export_gguf.py`, `notebooks/03_colab_export_gguf.ipynb`, `docs/deployment.md`, `models/gguf/` (lokal) | - | 2026-12-16 |
| T-007 | Ollama dan UI | A3 | G3 | SELESAI | `src/app.py`, `demo/Modelfile.*`, `docs/images/ui_demo_side_by_side.png`, `docs/handoffs/G3-deploy-to-qa.md` | - | 2026-12-16 |
| T-008 | Tutorial dan QA | A4 | G4 | SEDANG | `docs/tutorial.md`, `docs/tutorial.pdf`, `reports/human_eval.csv`, `docs/images/` | Skor 2 penilai `human_eval.csv` & screenshot Ollama CLI | 2026-12-16 |
| T-009 | Video/slide | A4 | G4 | SEDANG | `video/slides.md`, `video/slides.pdf`, `video/link.md` | URL rekaman video demo 5–8 menit (`18–24 Des`) | 2026-12-16 |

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

- Implementasi evaluasi kamus/base/tuned, BLEU/chrF++/BERTScore, worksheet E1–E8, seleksi valid-only, dan merge/reload telah dijalankan penuh pada run Colab `20261214T101316Z` (Fase 1–4).
- **Fase 2A (Review manusia & rationale):** 190/190 contoh valid v1 ditinjau oleh 1 penilai (`Samuel Aaron`) dengan rubrik E5 ketat: `OK=50`, `E5=79`, `E7=73`, `E1=55`, `E2=32`, `E4=8`, `E8=3`, `E6=2`, `E3=0`.
- **Fase 2B (QLoRA v2 & seleksi valid):** kandidat v2 (`1 epoch`, `LR 1e-4`) mencapai `val_loss=0,5150` dan valid `chrF++=75,38` (`BLEU=53,78`), sedangkan `v1` mencapai `val_loss=0,4879` dan valid `chrF++=75,85` (`BLEU=53,42`, `BERTScore F1=0,9196`). **`v1` terpilih dan dikunci** sebelum test dibuka.
- **Fase 3 (Test final terkunci, 442 kalimat di `reports/eval_predictions.csv`):**
  - `test_indomain` (n=342): Tuned v1 `chrF++ 73,39` / `BLEU 51,29` / `BERTScore F1 0,9041` (vs Base `40,86` / `9,41` / `0,7788`; Kamus `64,46` / `34,94` / `0,8354`).
  - `test_ood` (n=100): Tuned v1 `chrF++ 44,25` / `BLEU 19,89` / `BERTScore F1 0,8225` (vs Base `40,63` / `16,00` / `0,7996`; Kamus `39,45` / `14,68` / `0,7578`).
- **Fase 4 (Merge & reload):** model penuh `bfloat16` tersimpan di Google Drive (tautan pada [handoff G2](handoffs/G2-model-to-deploy.md)), lulus reload nyata (`reloaded_full_model=true`, `generation_matches=true`, `max_abs_logit_difference=0.203125` dengan kalibrasi `atol=0.25` di `src/finalize_model.py`), lengkap dengan `LICENSE` & `NOTICE` Qwen. Arsip bukti tersimpan di `reports/t005-final/` dan laporan final di [evaluation_report.md](../reports/evaluation_report.md). Gate G2 telah ditinjau & disetujui (`PASS`) oleh A3 pada 2026-12-16.

## Pelaksanaan T-006 & T-007 (Gate G3)

- **T-006 (Konversi & Kuantisasi GGUF `Q4_K_M` via `llama.cpp`):**
  - Verifikasi 14/14 SHA-256 model `merged/` terhadap `merge_manifest.json` lulus di Google Colab (`notebooks/03_colab_export_gguf.ipynb`, `llama.cpp` commit `08c00f2becc85024ef5cb4d705e402bf9a65b0a0`, intermediate `bf16`).
  - Kedua berkas GGUF terverifikasi lokal byte-for-byte via `src/export_gguf.py --inspect-gguf`: `bakuin-tuned-q4_k_m.gguf` (`1,797 GiB`, SHA-256 `e96ef223...`) dan `bakuin-base-q4_k_m.gguf` (`1,797 GiB`, SHA-256 `c02a1645...`), lengkap dengan `LICENSE` & `NOTICE` Qwen.
- **T-007 (Ollama, UI Streamlit & Benchmark):**
  - `demo/Modelfile.base` & `demo/Modelfile.tuned` diperbaiki (path `../models/gguf/`, newline ChatML `<|im_end|>\n<|im_start|>`, `num_predict 128`, `SYSTEM` sinkron dengan `prompts/system_id.txt`) dan diimpor ke Ollama lokal (`bakuin-base:latest` & `bakuin-tuned:latest`).
  - Uji CLI `ollama run bakuin-tuned` dan benchmark warm pada RTX 3050 6GB mencatat latensi **0,27–0,66 detik** (~71–73 tok/s) untuk `bakuin-tuned`.
  - UI Streamlit (`src/app.py`) dilengkapi perbandingan *side-by-side*, contoh cepat, metrik latensi/tok/s, *word-level diff* HTML-escaped, dan normalisasi `OLLAMA_HOST`; screenshot tersimpan di `docs/images/ui_demo_side_by_side.png` dan handoff G3 siap ditinjau A4 di `docs/handoffs/G3-deploy-to-qa.md`.

## Pelaksanaan T-008 & T-009 (Tahap 4A — Gate G4)

- **T-008 (Tutorial, PDF, QA & Template Human Eval):**
  - Menyusun tutorial lengkap 14 bagian di `docs/tutorial.md` (dengan output CLI terverifikasi, diagram alur, tabel *before/after*, benchmark latensi, troubleshooting, dan keterbatasan) serta mengekspor `docs/tutorial.pdf` (12 halaman).
  - Menambahkan aset visual ke `docs/images/`: `dataset_stats.png`, `loss_v1.png`, dan `loss_v2.png` melengkapi `ui_demo_side_by_side.png` dari A3.
  - Menyiapkan lembar *human evaluation* 40 sampel *stratified* (seed `42`: 20 `test_indomain`, 10 `test_ood/kampus`, 10 `test_ood/gaming`) di `reports/human_eval.csv` dan protokol skala 1–5 untuk 2 penilai di `docs/evaluation.md`.
- **T-009 (Slide Presentasi 17 Des & Rundown Video):**
  - Menyusun slide presentasi 10 halaman dengan pembagian bicara 4 anggota (`A1`–`A4`) dan alur demo live lokal pada `video/slides.md` serta versi PDF 16:9 `video/slides.pdf`, plus rundown bab video 5–8 menit di `video/link.md`.
  - **Sisa item Tahap 4B & Finalisasi 31 Desember 2026 (Diversifikasi BAKUIN v2 oleh A2 — Admin Repo):**
  - Menambahkan **Neuro-Symbolic Hybrid Guardrail** (`src/hybrid_normalizer.py`) + layer inferensi multi-backend (`src/llm_backend.py`) + ablasi terkunci (`src/eval_hybrid.py`, `reports/hybrid_ablation.md`, `docs/images/hybrid_ablation_comparison.png`): `test_ood` chrF++ naik **44,25 → 49,03 (+4,78)**, `gaming` BLEU **11,62 → 16,16**, `test_indomain` **73,39 → 73,56**, *Entity Pass* **100,0%**, dan *repetition loop* `slang-001814` teratasi.
  - Membangun **FastAPI REST API** (`src/api.py`), meng-upgrade **UI Streamlit 4-Tab** (`src/app.py`: Real-Time Audit, Batch Normalizer CSV/TXT, Benchmark Explorer 442 Test, Info REST API), serta paket deployment publik **Hugging Face Spaces Docker SDK** (`deploy/hf_space/` + `scripts/deploy_hf_space.py`).
  - Menyusun **Dokumen Laporan Proyek 2 formal** (`docs/laporan.md` & `docs/laporan.pdf`, 10 halaman) dan memperbarui **Slide Presentasi Revisi** (`video/slides_revisi.{md,pptx,pdf}`, 12 slide 16:9).
  - Verifikasi penuh: `.venv\Scripts\python.exe -m pytest -q` lulus **`107 passed, 34 skipped`** (0 failed, 0 warnings); `data/processed/` dan `prompts/system_id.txt` tetap *frozen*.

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
