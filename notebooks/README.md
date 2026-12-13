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

Aturan:

- `src/` tetap menjadi kode utama proyek; hindari duplikasi logika yang berbeda antara notebook dan skrip.
- Bersihkan output log yang terlalu panjang sebelum commit.
- Jangan menyimpan data pribadi, token API, atau kredensial di output notebook.
