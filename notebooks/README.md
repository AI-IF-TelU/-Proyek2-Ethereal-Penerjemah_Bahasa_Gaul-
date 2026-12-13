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


Aturan:

- `src/` tetap menjadi kode utama proyek; hindari duplikasi logika yang berbeda antara notebook dan skrip.
- Bersihkan output log yang terlalu panjang sebelum commit.
- Jangan menyimpan data pribadi, token API, atau kredensial di output notebook.
