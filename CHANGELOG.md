# Changelog

Semua perubahan penting dicatat di sini. Format mengikuti Keep a Changelog.

## [Unreleased]

### Changed

- T-004: mengganti training scaffold dengan causal SFT QLoRA assistant-only, checkpoint terbaik menurut valid loss, resume, adapter/tokenizer, log/kurva/manifest/laporan nyata; menambahkan baseline kamus/base pada valid dan notebook Colab dengan output ke Drive.
- Menyatukan dependensi training terkunci, mematok revisi Qwen 3B dan hash train/valid, serta menyelaraskan entrypoint Makefile/PowerShell. Generasi greedy tidak mewarisi sampling checkpoint; padding tidak menutupi EOS target.
- Baseline kamus telah dijalankan pada 190 valid; preflight tokenizer produksi dan smoke model kecil enam langkah berhasil. Suite proyek: **61 passed**. JSON artefak ditulis dengan LF eksplisit agar checksum tetap cocok setelah publikasi Git. Notebook default memakai upload ZIP untuk repo private tanpa token tertanam. Training final/baseline Qwen 3B menunggu sesi Colab terautentikasi; G1 belum PASS dan data/prompt frozen tidak berubah.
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
