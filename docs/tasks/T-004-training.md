# T-004 — Baseline dan QLoRA v1

- Gate: G1
- Owner: A2 — Marthin M. Tambunan (`103012580055`)
- Status: SELESAI (G1 PASS diterima pengguna)
- Dependency: T-003

## Tujuan

Melatih model QLoRA v1 di Google Colab (`notebooks/01_colab_finetune_and_export.ipynb`) dan membandingkan dengan baseline.

## File yang boleh diubah

- `src/train_qlora.py`
- `notebooks/01_colab_finetune_and_export.ipynb`
- `configs/qlora_qwen3b.yaml`
- `reports/training_report.md`
- `docs/experiments.md`
- `src/run_baselines.py`
- `configs/requirements-training.txt`
- `requirements.txt`
- `tests/test_training.py`
- `Makefile`, `scripts/run.ps1`, dan `PROJECT_STATE.yaml` (entrypoint/status T-004)
- `README.md`, `notebooks/README.md`, `docs/PROGRESS.md`, `CHANGELOG.md`, dan handoff G1
- `reports/baselines/t004/dictionary/` (prediksi, metrik, dan manifest hasil nyata)

## Rencana pelaksanaan

1. Gunakan dataset frozen `v1.1-mit-clean` dari commit `28ab42a`; catat SHA-256 train/valid dan prompt pada artefak eksperimen.
2. Implementasikan causal SFT QLoRA dengan loss hanya pada jawaban asisten, padding berlabel `-100`, pemilihan checkpoint berdasarkan validation loss, dan penyimpanan adapter/tokenizer serta log nyata.
3. Jalankan baseline kamus dan model base pada `valid` dengan prompt zero-shot yang sama. Test in-domain/OOD tidak dipakai untuk training atau pemilihan hyperparameter T-004.
4. Sediakan notebook Colab yang memanggil CLI proyek dan menyimpan checkpoint, log, serta prediksi di Google Drive. Verifikasi lokal dengan model kecil sungguhan; hasil smoke bukan hasil training final Qwen 3B.
5. Catat hasil dan blocker runtime apa adanya. G1 tidak dinyatakan lulus sebelum baseline base final dan training QLoRA Qwen 3B benar-benar menghasilkan artefak.

## File read-only

- `data/processed/`
- `prompts/system_id.txt`

## Input

- `data/processed/train.jsonl`
- `data/processed/valid.jsonl`

## Output

- `models/adapter/`
- `reports/training_report.md`
- Log training.

## Acceptance criteria

- [x] Loss menurun logis.
- [x] Config dan hyperparameter tercatat.
- [x] Baseline base dan kamus tersedia.
- [x] Pemeriksaan proyek ekuivalen `make check`: `.venv/Scripts/python.exe -m pytest -q` menghasilkan **61 passed**.

## Perintah

```bash
make train
make check
```

## Handoff

- Apa yang berubah: training scaffold diganti causal SFT QLoRA nyata dengan masking jawaban asisten, dynamic padding, penyimpanan adapter/tokenizer, checkpoint terbaik menurut valid loss, log/kurva/manifest/laporan, serta resume. Baseline kamus/model base memakai valid, prompt zero-shot identik, dan greedy tanpa mewarisi sampling checkpoint. Notebook Colab menyimpan artefak di Drive; entrypoint Makefile/PowerShell diselaraskan.
- Yang belum selesai: pekerjaan berikutnya adalah T-005, bukan pengulangan T-004. Pengguna menerima G1 PASS setelah meninjau hasil training dan penjelasan loss.
- Perintah/hasil yang sudah dijalankan: run Colab memakai Qwen 3B revisi pinned, L4 CUDA/bfloat16, NF4, 3 epoch/648 langkah; valid loss 1,712338686 menjadi 0,4878922403 pada checkpoint-200. Kedua baseline mempunyai 190 prediksi valid. Metadata diimpor ke `reports/g1-colab/`; hash train/valid/prompt sesuai. SHA-256 adapter final sama dengan bobot checkpoint-200 di ZIP Drive. Verifikasi kode T-004 sebelumnya: **61 passed**.
- Blocker: tidak ada untuk kelulusan G1. Adapter/model tetap di Drive/arsip lokal dan tidak di-commit. Runtime Colab tetap diperlukan untuk tahap GPU T-005.

## Catatan lingkungan Google Colab

- Mount Google Drive bersama untuk menyimpan checkpoint, log training, dan `models/adapter/` (jangan di-commit ke Git).
- Gunakan runtime T4 untuk *dry-run*/debug dan L4/A100 (jika tersedia) untuk training penuh.
