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

| ID | Tanggal | Runtime / GPU | Config | Perubahan | Hasil singkat | Status |
|---|---|---|---|---|---|---|
| EXP-001 | 2026-12-13 | CPU lokal (tanpa GPU) | `configs/qlora_qwen3b.yaml` | Baseline kamus pada 190 valid | Prediksi/metrik/manifest tersimpan di `reports/baselines/t004/dictionary/` | DIJALANKAN |
| EXP-002 | 2026-12-13 | CPU lokal (`float32`, smoke) | Salinan config smoke lokal di `.venv/t004-smoke/` | Tiny Qwen, LoRA CPU, 4 train + 2 valid, 6 langkah | Adapter berubah, tersimpan, dimuat kembali, dan inferensi berhasil; bukan hasil final | DIJALANKAN |
| EXP-003 | 2026-12-13 | Colab **`NVIDIA L4`** (`CUDA`, `bfloat16`) | `configs/qlora_qwen3b.yaml` | Baseline Qwen 3B (`chrF++ 42,65`) dan QLoRA v1 Colab | 648 langkah, checkpoint-200, valid loss 0,487892; G1 diterima pengguna | SELESAI |
| EXP-004 | T-005, sesudah G1 diterima | CPU lokal (`float32`, smoke) | Config smoke terpisah di `.venv/t005-smoke/` | Tiny Qwen, BERT lokal kecil, v2 tiga langkah, seleksi valid, test, merge/reload | V1 terpilih; generasi reload cocok; selisih logit maksimum 2,7939677e-08; bukan skor final | DIJALANKAN |
| EXP-005 | 2026-12-14 | Colab **`Tesla T4`** (`CUDA`, `float16`) | `configs/qlora_qwen3b.yaml` melalui notebook T-005 | Evaluasi Fase 1 valid Qwen 3B v1, run `20261214T101316Z` | 190 prediksi dan metrik nyata tersimpan (Tuned v1 `chrF++ 75,85`, `BLEU 53,42`, `BERTScore F1 0,9196`; Base `chrF++ 42,93`) | SELESAI |
| EXP-006 | 2026-12-15 | Colab **`NVIDIA L4`** (`CUDA`, `bfloat16`) | `reports/t005-final/v2.yaml` (1 epoch, LR `1e-4`) pada run `20261214T101316Z` | Fase 2A–4: review manusia 190/190 (`Samuel Aaron`), training v2, evaluasi `valid-v2` (Base `chrF++ 42,65`), seleksi valid terkunci, test in-domain (342) & OOD (100), merge penuh + reload `bfloat16` | v2 valid `chrF++ 75,38` (`val_loss 0,5150`) < v1 `75,85` (`0,4879`) → **v1 terpilih & dikunci**; test in-domain `chrF++ 73,39` (vs base `40,86`), test OOD `chrF++ 44,25` (vs base `40,63`); merge/reload lulus (`max_abs_diff 0,203125`, `generation_matches=true`) | SELESAI |

### Protokol T-004

- Dataset frozen: `v1.1-mit-clean` dari commit A1 `28ab42a`; hash train/valid/prompt tercatat pada manifest dan `reports/training_report.md`.
- Model produksi dipin ke revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`.
- Baseline/model memakai prompt system+user zero-shot dan generasi greedy. `few_shot.json` tidak dipakai karena memuat contoh OOD.
- Pemilihan checkpoint memakai valid loss; test in-domain/OOD tidak dipakai pada T-004.
- Verifikasi kode: **61 passed**, termasuk regresi checksum JSON LF saat publikasi Git. Seluruh contoh train/valid lolos tokenizer produksi dengan panjang maksimum 267 token, tanpa memotong target.
- Model smoke adalah `trl-internal-testing/tiny-Qwen2ForCausalLM` revisi `dd5ab240989845a18dc176c6116b02bd74c19a5a`; loss smoke dan prediksi acaknya tidak menjadi bukti kualitas Qwen 3B atau kelulusan G1.


### Protokol T-005

- Implementasi dan hasil verifikasi terpisah dari hasil model final; lihat `reports/evaluation_report.md`.
- Suite regresi berjumlah 124 tes (`124 passed` pada venv lengkap T-005 sebelum kalibrasi `atol` `bfloat16`; verifikasi lokal tanpa dependensi ML opsional `torch`/`tokenizers`/`sacrebleu` mencatat `89 passed, 35 skipped, 0 failed`). Smoke menggunakan encoder BERT acak kecil untuk menjalankan BERTScore nyata, bukan untuk menilai kualitas semantik.
- Evaluasi awal hanya valid. Review manusia lengkap dan rationale mendahului v2; v2 mulai dari base, tidak melanjutkan checkpoint v1.
- Seleksi menurut chrF++, lalu BLEU, lalu v1 saat seri, hanya pada valid dengan provenance setara. Kedua test split dibuka setelah selection dikunci.
- Provenance lintas GPU/dtype (sesuai ADR-005): Fase 1 (`EXP-005`, `valid-v1`) berjalan di **`Tesla T4`** (`bnb_4bit_compute_dtype: auto` → `torch.float16`), sedangkan Fase 2B–4 (`EXP-006`: training v2, `valid-v2`, test final `test_indomain`/`test_ood`, dan merge) berjalan di **`NVIDIA L4`** (`torch.bfloat16`). Perbedaan dtype ini menjelaskan selisih kecil skor Base pada `valid` (`chrF++ 42,93` di T4 `float16` vs `42,65` di L4 `bfloat16`, yang identik dengan baseline `EXP-003` G1). Berkas `reports/t005-final/notebook_environment.json` mempertahankan snapshot awal sesi Fase 1 (`Tesla T4` dan SHA-256 `src/finalize_model.py` pra-kalibrasi `7244d66a...`), sedangkan runtime aktual L4 `bfloat16` tercatat pada `reports/t005-final/v2/training/manifest.json` dan `reports/t005-final/merged/merge_manifest.json`.
- Notebook menyimpan log/kurva training v2 dan CSV/laporan test gabungan dalam ZIP review, tanpa bobot. G2 tidak dinyatakan PASS oleh smoke lokal.

