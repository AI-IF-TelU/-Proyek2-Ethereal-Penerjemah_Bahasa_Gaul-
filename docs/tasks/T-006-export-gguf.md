# T-006 — Konversi dan kuantisasi GGUF

- Gate: G3
- Owner: A3 — Hafiz Fajar Ramadhan (`103012430027`)
- Status: SELESAI
- Dependency: T-005

## Tujuan

Mengonversi model merged (`models/merged/`) serta base model pembanding ke format GGUF `Q4_K_M` untuk dijalankan secara lokal di Ollama.

## File yang boleh diubah

- `src/export_gguf.py`
- `notebooks/01_colab_finetune_and_export.ipynb`
- `docs/deployment.md`
- `docs/tasks/T-006-export-gguf.md`

## File read-only

- `data/processed/`
- `prompts/system_id.txt`
- `configs/qlora_qwen3b.yaml`

## Input

- `models/merged/` (dari A2 setelah Gate G2 lulus)
- Base model `Qwen/Qwen2.5-3B-Instruct`

## Output

- `models/gguf/bakuin-tuned-q4_k_m.gguf` (lokal / release, tidak di-commit ke Git)
- `models/gguf/bakuin-base-q4_k_m.gguf` (lokal / release, tidak di-commit ke Git)
- Skrip/dokumentasi langkah konversi di `src/export_gguf.py` dan `docs/deployment.md`

## Acceptance criteria

- [x] File GGUF `Q4_K_M` untuk base dan tuned berhasil dibuat tanpa error.
- [x] Ukuran, checksum/versi kuantisasi, dan cara reproduksi tercatat di `docs/deployment.md`.
- [x] Model bisa dimuat oleh Ollama di `T-007`.
- [x] `make check` lulus.

## Perintah

```bash
python src/export_gguf.py --help
make check
```

## Known issues

- Jalur utama ekspor GGUF menggunakan **`llama.cpp`** (`convert_hf_to_gguf.py --outtype bf16` lalu `llama-quantize ... Q4_K_M`, bukan Unsloth) karena artefak `merged/` dari G2 berformat standar HuggingFace 2-shard `bfloat16` `safetensors`. Konversi dapat dijalankan di Google Colab CPU (`notebooks/03_colab_export_gguf.ipynb`) lalu diunduh ke `models/gguf/` lokal, atau dijalankan lokal dengan `llama.cpp`.

## Handoff

- Apa yang berubah: Sign-off Gate G2 `PASS`, implementasi `src/export_gguf.py` (verifikasi `merge_manifest.json`, perintah `llama.cpp`, inspeksi GGUF), `notebooks/03_colab_export_gguf.ipynb`, `tests/test_export_gguf.py`, serta pencatatan ukuran & SHA-256 GGUF `Q4_K_M` (`llama.cpp` `08c00f2becc85024ef5cb4d705e402bf9a65b0a0`) di `docs/deployment.md`.
- Yang belum selesai: Lanjut ke `T-007` (Ollama + UI Streamlit + benchmark + screenshot).
- Perintah yang sudah dijalankan: `notebooks/03_colab_export_gguf.ipynb` (Colab), `python src/export_gguf.py --inspect-gguf`, `python -m pytest -q`.
- Blocker: Tidak ada (`gdown` kena limit Drive untuk folder 6,17 GB; teratasi dengan mode `drive_path` via shortcut Google Drive).
