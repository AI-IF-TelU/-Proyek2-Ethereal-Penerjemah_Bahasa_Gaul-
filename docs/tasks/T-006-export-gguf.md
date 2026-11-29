# T-006 — Konversi dan kuantisasi GGUF

- Gate: G3
- Owner: A3 — Hafiz Fajar Ramadhan (`103012430027`)
- Status: BELUM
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

- [ ] File GGUF `Q4_K_M` untuk base dan tuned berhasil dibuat tanpa error.
- [ ] Ukuran, checksum/versi kuantisasi, dan cara reproduksi tercatat di `docs/deployment.md`.
- [ ] Model bisa dimuat oleh Ollama di `T-007`.
- [ ] `make check` lulus.

## Perintah

```bash
python src/export_gguf.py --help
make check
```

## Known issues

- Jalur utama ekspor GGUF menggunakan Unsloth (`save_pretrained_gguf`) di Google Colab lalu disimpan ke Google Drive bersama dan diunduh ke `models/gguf/` lokal (jalur cadangan: `llama.cpp` lokal dengan binary rilis `llama-quantize`).

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
