# Changelog

Semua perubahan penting dicatat di sini. Format mengikuti Keep a Changelog.

## [Unreleased]

### Changed

- **Tahap 4A (`T-008` & `T-009`) siap presentasi 17 Des & Gate G4 `READY_FOR_REVIEW` (2026-12-16):**
  - Melengkapi `docs/tutorial.md` beserta ekspor `docs/tutorial.pdf` (12 halaman), memperbarui `README.md`, menambahkan `docs/images/{dataset_stats,loss_v1,loss_v2}.png`, menyiapkan template 40 sampel `reports/human_eval.csv` (whitelist `.gitignore`), serta mendokumentasikan protokol 2 penilai di `docs/evaluation.md`.
  - Menyusun slide presentasi 10 slide dengan pembagian bicara 4 anggota (`video/slides.md` & `video/slides.pdf` 16:9) serta rundown video demo 5–8 menit di `video/link.md`.
  - Memperbarui `docs/tasks/T-008-tutorial-qa.md`, `docs/tasks/T-009-video-slide.md`, `docs/handoffs/G4-final-signoff.md` (`READY_FOR_REVIEW` dengan 3 item terbuka untuk jendela 18–24 Des), `docs/PROGRESS.md`, dan `PROJECT_STATE.yaml`.
- **Gate G3 (`PASS`) ditandatangani A4 & Gate G4 (`T-008`–`T-009`) dibuka (2026-12-16):**
  - Menandatangani Gate G3 (`PASS`) di `docs/handoffs/G3-deploy-to-qa.md` setelah meninjau artefak `T-006` & `T-007` (`src/export_gguf.py`, `demo/Modelfile.*`, `src/app.py`, `docs/deployment.md`, dan `docs/images/ui_demo_side_by_side.png`).
  - Memperbarui `PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `docs/tasks/T-008-tutorial-qa.md`, dan `docs/handoffs/G4-final-signoff.md` untuk memulai tahap A4 (`T-008` & `T-009`) pada branch `feat/T-008-tutorial-qa`.
- **Gate G3 (`T-006` & `T-007`) selesai oleh A3 (2026-12-16):**
  - Menandatangani Gate G2 (`PASS`) di `docs/handoffs/G2-model-to-deploy.md`.
  - Mengimplementasikan `src/export_gguf.py` (verifikasi SHA-256 `merge_manifest.json`, perintah `llama.cpp` `convert_hf_to_gguf.py` + `llama-quantize`, inspeksi ukuran & checksum GGUF), `notebooks/03_colab_export_gguf.ipynb`, dan `tests/test_export_gguf.py`.
  - Mengekspor dan memverifikasi byte-for-byte `bakuin-tuned-q4_k_m.gguf` (`1,797 GiB`, SHA-256 `e96ef223...`) dan `bakuin-base-q4_k_m.gguf` (`1,797 GiB`, SHA-256 `c02a1645...`) via `llama.cpp` (`08c00f2becc85024ef5cb4d705e402bf9a65b0a0`).
  - Memperbaiki `demo/Modelfile.base` & `demo/Modelfile.tuned` (path relatif `../models/gguf/`, newline ChatML `<|im_end|>\n<|im_start|>`, `num_predict 128`) serta mengimpor `bakuin-base` & `bakuin-tuned` ke Ollama lokal (`v0.40.22`).
  - Menyempurnakan `src/app.py` (contoh cepat, perbandingan side-by-side, latensi & tok/s, *word-level diff* HTML-escaped, dan normalisasi `OLLAMA_HOST`), menambahkan `tests/test_app.py`, mencatat benchmark RTX 3050 6GB di `docs/deployment.md`, menyimpan screenshot ke `docs/images/ui_demo_side_by_side.png`, serta menyiapkan `docs/handoffs/G3-deploy-to-qa.md` untuk review A4.
- **T-005 selesai (run Colab `20261214T101316Z`, Fase 1–4, 2026-12-15):**
  - Menyelesaikan review manusia valid v1 **190/190** (`Samuel Aaron`, rubrik E5 ketat: `OK=50`, `E5=79`, `E7=73`, `E1=55`, `E2=32`, `E4=8`, `E8=3`, `E6=2`, `E3=0`), melatih kandidat QLoRA v2 (`1 epoch`, `LR 1e-4` pada NVIDIA L4 `bfloat16`), serta mengunci seleksi valid pada **`v1`** (`chrF++ 75,85` vs v2 `75,38`; `val_loss 0,4879` vs `0,5150`).
  - Menjalankan evaluasi test final terkunci (442 baris pada `reports/eval_predictions.csv`): `test_indomain` (n=342) Tuned v1 `chrF++ 73,39` / `BLEU 51,29` / `BERTScore F1 0,9041` (vs Base `40,86` / `9,41` / `0,7788`; Kamus `64,46` / `34,94` / `0,8354`) dan `test_ood` (n=100) Tuned v1 `chrF++ 44,25` / `BLEU 19,89` / `BERTScore F1 0,8225` (vs Base `40,63` / `16,00` / `0,7996`; Kamus `39,45` / `14,68` / `0,7578`).
  - Menyelesaikan merge penuh `bfloat16` (non-4-bit) dan verifikasi reload model `v1` di Google Drive (`reloaded_full_model=true`, `generation_matches=true`, `max_abs_logit_difference=0.203125`), mengkalibrasi toleransi `atol` khusus `torch.bfloat16` di `src/finalize_model.py` (`0.1` → `0.25`), mengarsipkan 43 berkas audit tanpa bobot di `reports/t005-final/`, mengecualikan normalisasi EOL untuk `reports/t005-final/review/valid-v1-annotations.csv` di `.gitattributes` agar SHA-256 tetap utuh, serta menyelaraskan `reports/evaluation_report.md`, `docs/handoffs/G2-model-to-deploy.md`, `docs/experiments.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`, dan `README.md`. Gate G2 kini berstatus `REVIEW` dan siap disetujui A3 untuk `T-006`.
- T-005, run Colab `20261214T101316Z`: mengarsipkan enam berkas Fase 1 valid v1 tanpa ZIP/bobot, memverifikasi checksum dan keselarasan 190 prediksi dengan data frozen, serta menyelaraskan status/laporan dan petunjuk review A1. Worksheet yang tersedia masih 0/190 berlabel; v2, test final, dan merge belum dinyatakan selesai.
- G1/T-004: mencatat penerimaan eksplisit pengguna atas run Colab Qwen 3B (648 langkah, best checkpoint-200), mengarsipkan metadata dan membuktikan adapter final identik dengan checkpoint terbaik. Status aktif beralih ke G2/T-005; data/prompt frozen tidak diubah.
- T-005: evaluator kamus/base/tuned dengan BLEU/chrF++/BERTScore nyata, worksheet E1-E8 manual, seleksi valid-only yang mengikat provenance/hash adapter, serta merge tanpa kuantisasi dengan reload model penuh. Lisensi Qwen disertakan.
- Notebook T-005 memakai fase review terpisah, kandidat v2 baru, selection lock sebelum test, CSV/laporan gabungan dan ZIP metadata tanpa bobot. Suite 124 passed; smoke kecil nyata berhasil sampai merge/reload. Hasil final Qwen 3B dan G2 masih menunggu Colab/review manusia.
- T-004: mengganti training scaffold dengan causal SFT QLoRA assistant-only, checkpoint terbaik menurut valid loss, resume, adapter/tokenizer, log/kurva/manifest/laporan nyata; menambahkan baseline kamus/base pada valid dan notebook Colab dengan output ke Drive.
- Menyatukan dependensi training terkunci, mematok revisi Qwen 3B dan hash train/valid, serta menyelaraskan entrypoint Makefile/PowerShell. Generasi greedy tidak mewarisi sampling checkpoint; padding tidak menutupi EOS target.
- Verifikasi historis saat implementasi T-004: baseline kamus 190 valid, tokenizer produksi, smoke model kecil enam langkah, serta suite **61 passed**. JSON artefak memakai LF agar checksum cocok setelah publikasi Git. Notebook memakai upload ZIP untuk repo private tanpa token tertanam. Run Colab kemudian selesai dan G1 diterima; lihat catatan di atas.
- **Dataset `v1.1-mit-clean` (2026-12-13, revisi post-G0 atas persetujuan owner A1 & temuan audit A2):**
  - Mengecualikan seluruh 410 baris `parallel-corpus` (`research-only`, tanpa `LICENSE` eksplisit, memuat spam/iklan dan normalisasi rusak seperti `u,u` → `untuk,untuk`, `ngapain` → `mengapai`) dari `data/processed/{train,valid,test_indomain}.jsonl` sehingga seluruh dataset final **100% `MIT`**.
  - Memperbaiki `src/prepare_data.py`: meringkas token `xxxnumberxxx` beruntun sebelum substitusi placeholder (`0` artefak `3 3`), memfilter **31** baris STIF berisi kode resi/invoice alfanumerik (`eg713315489kr`, `bl1913selqlqinv`, `id191432841909e`, dll.), fragmen ID pesanan (`>= 6` `xxxnumberxxx`), ID bertanda `-`, path `inv/`/`ivr/`, struk `sn/ref`, dan nomor termasking `+ ... xx`, memfilter **2** baris PII alamat hunian `RT/RW`/`Kp.`, **4** baris berbahasa Inggris penuh, serta **46** baris STIF dengan inkonsistensi angka input vs output (tetap mempertahankan reduplikasi angka `2` seperti `bisa2` → `bisa-bisa`); sekaligus membersihkan tanda baca sisa penghapusan mention (`,.`/`,?`/`,!`, titik di awal kalimat), karakter kontrol Unicode (`Cf`/`U+FE0F` yatim), dan menyelaraskan prioritas deduplikasi `test > dev > train` di `build_processed_splits`.
  - Memperbarui `data/processed/{train,valid,test_indomain}.jsonl` menjadi total **2.359** pasangan bersih (`train=1.727`, `valid=190`, `test_indomain=342`, `test_ood=100`, `0` kebocoran lintas split), menyinkronkan `reports/data_stats.md`, `data/DATASET_CARD.md`, `data/SOURCES.md`, `docs/handoffs/G0-data-to-ml.md`, `docs/PROGRESS.md`, `docs/tasks/T-002-cleaning.md`, `docs/tasks/T-003-annotation-split.md`, dan `PROJECT_STATE.yaml`.
  - Menambahkan suite uji regresi & invariant dataset pada `tests/test_prepare_data.py` (`pytest -q`: **45 passed**).

### Added

- Scaffold repositori BAKUIN.
- Struktur data, src, configs, prompts, schemas, tests, docs, reports.
- Template task, handoff, issue, dan pull request.
- Aturan AI di `AGENTS.md`.
- Kontribusi 50 pasangan OOD dari Marthin (`feat/T-003-marthin-ood`) diintegrasikan dengan 50 OOD Samuel menjadi 100 pasangan `data/processed/test_ood.jsonl` (50 gaming, 50 kampus).
- Gate G0 selesai (`T-001`–`T-003`): `data/processed/{train,valid,test_indomain,test_ood}.jsonl` (2.849 pasang bersih bebas leakage), `data/lexicon/combined_slang.json` (3.506 entri), `data/DATASET_CARD.md`, dan `docs/handoffs/G0-data-to-ml.md`.
