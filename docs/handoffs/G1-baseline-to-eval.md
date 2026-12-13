# Handoff G1 — Baseline dan Training v1

- Tanggal: 2026-12-13
- Owner: A2
- Reviewer: Belum diajukan; run final belum selesai
- Status: BLOCKED, belum PASS
- Gate: G1

## Artefak

- `configs/qlora_qwen3b.yaml` dan `configs/requirements-training.txt`
- `src/train_qlora.py`, `src/run_baselines.py`
- `notebooks/01_colab_finetune_and_export.ipynb`
- [Laporan pelaksanaan dan batas hasil](../../reports/training_report.md)
- `reports/baselines/t004/dictionary/`: 190 prediksi valid, metrik, dan manifest nyata
- Log, kurva, dan adapter smoke model kecil tersedia lokal di `.venv/t004-smoke/`, bukan adapter final Qwen 3B.

## Acceptance criteria

- [ ] Loss menurun logis.
- [ ] Baseline base dan kamus ada.
- [x] Hyperparameter tercatat.
- [ ] Evaluasi valid ada.

## Known issues

- Colab yang dapat diakses belum terautentikasi. Baseline base Qwen 3B, training final, dan adapter final belum tersedia.
- `pytest -q`: **61 passed**; smoke LoRA CPU enam langkah dan adapter reload berhasil; tokenizer produksi lolos pada seluruh train/valid. Hasil ini tidak memenuhi sendiri acceptance loss/baseline final. Sumber Colab memakai upload ZIP karena repo private.
- Model Qwen 3B memakai Qwen Research License, bukan MIT; penggunaan riset nonkomersial dan distribusi mengikuti ketentuan model.

## Keputusan

**BELUM PASS.** Implementasi dan pemeriksaan lokal selesai, tetapi G1 menunggu hasil nyata dari runtime GPU Colab. Jangan memulai T-005 atau menyerahkan model ke A3 berdasarkan smoke model kecil.

## Next owner

A2 (Marthin): selesaikan run final T-004 dan review G1, kemudian lanjut T-005. A3 menerima model setelah G2.
