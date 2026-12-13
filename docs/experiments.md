# Experiment Log

Catat setiap eksperimen. Jangan mengandalkan ingatan atau chat.

## Template

### EXP-001 — Nama eksperimen

- Tanggal:
- Owner:
- Config:
- Dataset version/checksum:
- Model:
- Perubahan:
- Perintah:
- Hasil:
- Kesimpulan:
- Langkah berikutnya:

## Riwayat

| ID | Tanggal | Config | Perubahan | Hasil singkat | Status |
|---|---|---|---|---|---|
| EXP-001 | 2026-12-13 | `configs/qlora_qwen3b.yaml` | Baseline kamus pada 190 valid | Prediksi/metrik/manifest tersimpan di `reports/baselines/t004/dictionary/` | DIJALANKAN |
| EXP-002 | 2026-12-13 | Salinan config smoke lokal di `.venv/t004-smoke/` | Tiny Qwen, LoRA CPU, 4 train + 2 valid, 6 langkah | Adapter berubah, tersimpan, dimuat kembali, dan inferensi berhasil; bukan hasil final | DIJALANKAN |
| EXP-003 | 2026-12-13 | `configs/qlora_qwen3b.yaml` | Baseline Qwen 3B dan QLoRA v1 Colab | Belum dijalankan; Colab terautentikasi/GPU belum tersedia | BLOCKED |

### Protokol T-004

- Dataset frozen: `v1.1-mit-clean` dari commit A1 `28ab42a`; hash train/valid/prompt tercatat pada manifest dan `reports/training_report.md`.
- Model produksi dipin ke revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`.
- Baseline/model memakai prompt system+user zero-shot dan generasi greedy. `few_shot.json` tidak dipakai karena memuat contoh OOD.
- Pemilihan checkpoint memakai valid loss; test in-domain/OOD tidak dipakai pada T-004.
- Verifikasi kode: **61 passed**, termasuk regresi checksum JSON LF saat publikasi Git. Seluruh contoh train/valid lolos tokenizer produksi dengan panjang maksimum 267 token, tanpa memotong target.
- Model smoke adalah `trl-internal-testing/tiny-Qwen2ForCausalLM` revisi `dd5ab240989845a18dc176c6116b02bd74c19a5a`; loss smoke dan prediksi acaknya tidak menjadi bukti kualitas Qwen 3B atau kelulusan G1.

