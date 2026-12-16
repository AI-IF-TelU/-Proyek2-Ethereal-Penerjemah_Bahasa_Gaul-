# Notebooks

Notebook T-004 yang tersedia untuk Google Colab:

```text
01_colab_finetune_and_export.ipynb
```

Fungsi notebook saat ini:

- Memeriksa GPU, memasang stack training terkunci, dan menyiapkan output Google Drive.
- Menjalankan baseline kamus dan Qwen base pada valid dengan prompt frozen zero-shot.
- Menjalankan QLoRA v1, menyimpan checkpoint/adapter, dan menampilkan metrik serta kurva aktual.
- Melanjutkan run dari checkpoint Trainer yang tersimpan di Drive.

Nama file mengikuti rencana awal proyek, tetapi evaluasi test, merge, dan ekspor GGUF belum menjadi bagian notebook T-004 ini. Langkah tersebut berada pada task berikutnya. Seluruh hasil final tetap memerlukan runtime Colab terautentikasi; hasil smoke lokal tidak menggantikan training Qwen 3B.

## Sumber untuk repository private

Default `SOURCE_MODE = "upload"` tidak memerlukan token GitHub. Dari root checkout T-004 yang sudah di-commit, buat ZIP berisi berkas tracked yang diperlukan saja:

```bash
git archive --format=zip --output=reports/t004-colab-source.zip HEAD src configs data/processed/train.jsonl data/processed/valid.jsonl data/lexicon/combined_slang.json prompts/system_id.txt data/SOURCES.md data/DATASET_CARD.md
```

Unggah notebook ke Colab melalui File > Upload notebook, lalu unggah `reports/t004-colab-source.zip` saat sel sumber meminta berkas. Arsip ini tidak menyertakan `.env`, data mentah, test set, atau bobot model. Mode `"git"` hanya cocok untuk URL yang dapat di-clone tanpa kredensial; jangan menaruh token dalam notebook atau remote URL.

## T-005 setelah G1 PASS

Gunakan `02_colab_evaluate_and_merge.ipynb` **per fase, bukan Run all**. Jangan menjalankan ulang notebook T-004 untuk memulai evaluasi.

Dari checkout T-005 yang sudah di-commit, buat sumber private tanpa bobot/secrets:

```bash
git archive --format=zip --output=reports/t005-colab-source.zip HEAD src configs data/processed data/lexicon/combined_slang.json prompts/system_id.txt
```

Berbeda dari ZIP T-004, ZIP T-005 menyertakan kedua test split karena dipakai untuk evaluasi final. Dataset tetap frozen dan tidak digunakan untuk training v2.

1. Unggah notebook `02_colab_evaluate_and_merge.ipynb` ke Colab, aktifkan GPU, dan unggah ZIP T-005 saat diminta. Adapter v1 default mengarah ke run Drive yang sudah selesai: `BAKUIN/T-004/qwen3b-v1-20261213T130628Z/models/adapter`.
2. Jalankan **Fase 1** saja terlebih dahulu. Unduh `t005-valid-v1-review.zip`; di dalam `reports/valid-v1/`, buka `evaluation_report.md` serta `error_analysis.csv`.
3. Tinjau seluruh 190 contoh valid. Isi hanya `error_codes` (`OK` atau E1-E8, dipisahkan `;`) dan `notes`; jangan mengubah ID/input/reference/tuned_output. Kode dijelaskan di `docs/evaluation.md`.
4. Pada **Fase 2A**, unggah worksheet yang sudah ditinjau, isi reviewer dan alasan kandidat v2. **Fase 2B** melatih kandidat baru dari base tanpa menimpa v1, mengevaluasi valid-v2, dan memilih berdasarkan valid. V1 dapat tetap menang.
5. Pada **Fase 3**, kunci selection sebelum membuka test. Jangan mengubah pilihan atau hyperparameter berdasarkan hasil test.
6. Pada **Fase 4**, merge adapter terpilih ke base tanpa kuantisasi, muat ulang hasil, dan unduh `t005-review-artifacts.zip`. Bobot model merged tetap di Drive; ZIP review tidak berisi bobot/checkpoint.

Setiap fase meminta konfirmasi eksplisit. Review manusia bukan output otomatis notebook. G2 baru dapat diterima setelah hasil nyata, review kesalahan, dan model merged terverifikasi tersedia. T-006/GGUF tetap pekerjaan berikutnya.

## T-006 setelah G2 PASS

Gunakan `03_colab_export_gguf.ipynb` di **Google Colab (CPU cukup, tidak perlu GPU)** untuk mengonversi model `merged/` hasil Gate G2 (format standar HuggingFace 2-shard `bfloat16` `safetensors`) serta base model `Qwen/Qwen2.5-3B-Instruct` (`rev aa8e72537993ba99e69dfaafa59ed015b17504d1`) ke GGUF `Q4_K_M` memakai **`llama.cpp`**.

1. Unggah `notebooks/03_colab_export_gguf.ipynb` ke Google Colab (runtime CPU).
2. Jalankan sel secara berurutan: notebook otomatis mengunduh `merged/`, memverifikasi 14 hash SHA-256 terhadap `merge_manifest.json`, mengonversi & mengkuantisasi `bakuin-tuned-q4_k_m.gguf` dan `bakuin-base-q4_k_m.gguf`, lalu menyalin hasil + `LICENSE`, `NOTICE`, dan `gguf_manifest.json` ke Google Drive.
3. Unduh kedua berkas `.gguf` ke `models/gguf/` lokal (jangan di-commit ke Git) lalu verifikasi lokal dengan `python src/export_gguf.py --inspect-gguf`.



Aturan:

- `src/` tetap menjadi kode utama proyek; hindari duplikasi logika yang berbeda antara notebook dan skrip.
- Bersihkan output log yang terlalu panjang sebelum commit.
- Jangan menyimpan data pribadi, token API, atau kredensial di output notebook.
