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
| EXP-003 | 2026-12-13 | `configs/qlora_qwen3b.yaml` | Baseline Qwen 3B dan QLoRA v1 Colab | 648 langkah, checkpoint-200, valid loss 0,487892; G1 diterima pengguna | SELESAI |
| EXP-004 | T-005, sesudah G1 diterima | Config smoke terpisah di `.venv/t005-smoke/` | Tiny Qwen, BERT lokal kecil, v2 tiga langkah, seleksi valid, test, merge/reload | V1 terpilih; generasi reload cocok; selisih logit maksimum 2,7939677e-08; bukan skor final | DIJALANKAN |
| EXP-005 | 2026-12-14 | `configs/qlora_qwen3b.yaml` melalui notebook T-005 | Evaluasi valid Qwen 3B v1, run `20261214T101316Z` | 190 prediksi dan metrik nyata tersimpan; worksheet masih 0/190 berlabel | FASE 1 SELESAI |
| EXP-006 | Belum dijalankan menurut artefak yang tersedia | Kandidat v2: 1 epoch, LR `1e-4` | Review valid, rationale, v2, seleksi, test terkunci, merge | Menunggu review dan bukti runtime lanjutan; bukan G2 PASS | BELUM |

### Protokol T-004

- Dataset frozen: `v1.1-mit-clean` dari commit A1 `28ab42a`; hash train/valid/prompt tercatat pada manifest dan `reports/training_report.md`.
- Model produksi dipin ke revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`.
- Baseline/model memakai prompt system+user zero-shot dan generasi greedy. `few_shot.json` tidak dipakai karena memuat contoh OOD.
- Pemilihan checkpoint memakai valid loss; test in-domain/OOD tidak dipakai pada T-004.
- Verifikasi kode: **61 passed**, termasuk regresi checksum JSON LF saat publikasi Git. Seluruh contoh train/valid lolos tokenizer produksi dengan panjang maksimum 267 token, tanpa memotong target.
- Model smoke adalah `trl-internal-testing/tiny-Qwen2ForCausalLM` revisi `dd5ab240989845a18dc176c6116b02bd74c19a5a`; loss smoke dan prediksi acaknya tidak menjadi bukti kualitas Qwen 3B atau kelulusan G1.


### Protokol T-005

- Implementasi dan hasil verifikasi terpisah dari hasil model final; lihat `reports/evaluation_report.md`.
- Suite regresi kini 124 passed. Smoke menggunakan encoder BERT acak kecil untuk menjalankan BERTScore nyata, bukan untuk menilai kualitas semantik.
- Evaluasi awal hanya valid. Review manusia lengkap dan rationale mendahului v2; v2 mulai dari base, tidak melanjutkan checkpoint v1.
- Seleksi menurut chrF++, lalu BLEU, lalu v1 saat seri, hanya pada valid dengan provenance setara. Kedua test split dibuka setelah selection dikunci.
- Notebook menyimpan log/kurva training v2 dan CSV/laporan test gabungan dalam ZIP review, tanpa bobot. G2 tidak dinyatakan PASS oleh smoke lokal.

