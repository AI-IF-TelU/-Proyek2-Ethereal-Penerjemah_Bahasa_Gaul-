# Handoff G1 — Baseline dan Training v1

- Tanggal: 2026-12-13
- Owner: A2
- Reviewer: Pengguna; G1 PASS diterima eksplisit pada sesi ini
- Status: PASS
- Gate: G1

## Artefak

- `configs/qlora_qwen3b.yaml` dan `configs/requirements-training.txt`
- `src/train_qlora.py`, `src/run_baselines.py`
- `notebooks/01_colab_finetune_and_export.ipynb`
- [Laporan training final](../../reports/training_report.md)
- `reports/g1-colab/`: manifest, log, kurva, metrik, prediksi kedua baseline, dan verifikasi adapter dari run Colab
- Adapter final di Drive: `BAKUIN/T-004/qwen3b-v1-20261213T130628Z/models/adapter/`; bobotnya identik SHA-256 dengan checkpoint-200. Tidak di-commit.

## Acceptance criteria

- [x] Loss menurun logis.
- [x] Baseline base dan kamus ada.
- [x] Hyperparameter tercatat.
- [x] Evaluasi valid ada.

## Known issues

- Training final memakai L4 CUDA/bfloat16, 648 langkah. Validation loss minimum 0,4878922403 pada langkah 200; kenaikan setelahnya mengindikasikan overfitting sehingga adapter final memakai checkpoint terbaik.
- Baseline kamus/base masing-masing 190 prediksi valid, dengan metadata di `reports/g1-colab/`. Checksum data/prompt cocok dan adapter final identik bytewise dengan checkpoint-200. Test belum dievaluasi pada T-004.
- Model Qwen 3B memakai Qwen Research License, bukan MIT; penggunaan riset nonkomersial dan distribusi mengikuti ketentuan model.

## Keputusan

**PASS diterima pengguna.** Bukti run Colab dan adapter telah tersedia; A2 dapat memulai T-005. Kelulusan ini bukan klaim bahwa model tuned sudah mengungguli baseline pada test.

## Next owner

A2 (Marthin): T-005, pemilihan v1/v2 menurut valid, evaluasi test setelah keputusan terkunci, lalu merge. A3 menerima model setelah G2.
