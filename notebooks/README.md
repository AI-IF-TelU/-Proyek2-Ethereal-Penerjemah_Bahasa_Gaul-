# Notebooks

Gunakan satu notebook ringkas berikut untuk alur Google Colab:

```text
01_colab_finetune_and_export.ipynb
```

Fungsi notebook:

- Training QLoRA (T4 gratis / L4–A100 Colab Pro) dengan `configs/qlora_qwen3b.yaml` dan `prompts/system_id.txt`.
- Evaluasi otomatis dasar & merge adapter ke `models/merged/`.
- Ekspor model ke GGUF `Q4_K_M` via Unsloth dan simpan ke Google Drive bersama.

Aturan:

- `src/` tetap menjadi kode utama proyek; hindari duplikasi logika yang berbeda antara notebook dan skrip.
- Bersihkan output log yang terlalu panjang sebelum commit.
- Jangan menyimpan data pribadi, token API, atau kredensial di output notebook.
