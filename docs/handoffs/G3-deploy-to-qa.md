# Handoff G3 — Deployment ke QA

- Tanggal: 2026-12-16
- Owner: A3 — Hafiz Fajar Ramadhan (`103012430027`)
- Reviewer: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- Status: PASS (diverifikasi & diterima oleh A4 pada 2026-12-16; Gate G4 / T-008 & T-009 dibuka)
- Gate: G3

## Artefak

- **Export & Kuantisasi GGUF (`T-006`):**
  - `src/export_gguf.py` (verifikasi SHA-256 `merge_manifest.json`, perintah `llama.cpp` `convert_hf_to_gguf.py` + `llama-quantize`, inspeksi artefak GGUF)
  - `notebooks/03_colab_export_gguf.ipynb` & `notebooks/README.md`
  - `tests/test_export_gguf.py`
  - Artefak GGUF lokal (tidak di-commit ke Git; ukuran & SHA-256 tercatat di `docs/deployment.md`):
    - `models/gguf/bakuin-tuned-q4_k_m.gguf` (`1,797 GiB`, SHA-256 `e96ef223010dc869acb7771be128d9559c80b702845eebd538adda08957ef881`)
    - `models/gguf/bakuin-base-q4_k_m.gguf` (`1,797 GiB`, SHA-256 `c02a16458331f762cd7ebbe03aa3945d026f131d66d56aa09c545ae0dcd9a3c4`)
- **Ollama & UI Streamlit (`T-007`):**
  - `demo/Modelfile.base` & `demo/Modelfile.tuned` (path `../models/gguf/`, template ChatML `<|im_end|>\n<|im_start|>`, `num_predict 128`, `temperature 0`, `SYSTEM` sinkron dengan `prompts/system_id.txt`)
  - `src/app.py` (UI side-by-side Base vs Fine-tuned, contoh cepat, latensi + tok/s, *word-level diff* HTML-escaped, normalisasi `OLLAMA_HOST`)
  - `tests/test_app.py`
  - `docs/images/ui_demo_side_by_side.png`
  - `docs/deployment.md` (reproduksi GGUF, checksum, spesifikasi hardware, dan tabel benchmark latensi)

## Acceptance criteria

- [x] File GGUF `Q4_K_M` (`bakuin-tuned` dan `bakuin-base`) berhasil dikonversi via `llama.cpp` (`08c00f2becc85024ef5cb4d705e402bf9a65b0a0`) dan terverifikasi byte-for-byte SHA-256.
- [x] `ollama create` dan `ollama run bakuin-tuned` berjalan lokal tanpa error (`"gw tadi gak sengaja liat story lo"` → `"Saya tadi tidak sengaja melihat cerita kamu."`).
- [x] UI Streamlit menampilkan perbandingan Base vs Fine-tuned, latensi, kecepatan token/detik, dan *diff* perubahan (`docs/images/ui_demo_side_by_side.png`).
- [x] Benchmark latensi tercatat di `docs/deployment.md` (RTX 3050 6GB: warm `bakuin-tuned` 0,27–0,66 detik, ~71–73 tok/s).
- [x] Test suite lokal lulus (`pytest -q`).

## Known issues

- Cold-load pertama kali saat Ollama berganti model (1,9 GB) ke VRAM membutuhkan ~5–8 detik; inferensi berikutnya (*warm*) berjalan di bawah 1 detik.
- Bobot `.gguf` tidak di-commit ke Git; anggota lain/A4 perlu mengunduh berkas `.gguf` dari Drive tim atau mereproduksi melalui `notebooks/03_colab_export_gguf.ipynb` lalu menjalankan `ollama create`.
- Keterbatasan domain OOD `gaming` dari G2 tetap berlaku pada model terkuantisasi `Q4_K_M`.

## Keputusan

**PASS (2026-12-16).** Ditinjau dan diterima oleh A4 — Muhammad Rafiq Abdurrasyid (`103012400240`). Seluruh artefak `T-006` & `T-007` (`src/export_gguf.py`, `notebooks/03_colab_export_gguf.ipynb`, `demo/Modelfile.{base,tuned}`, `src/app.py`, `docs/deployment.md`, benchmark RTX 3050 6GB, dan screenshot `docs/images/ui_demo_side_by_side.png`) lengkap dan memenuhi kriteria G3. Gate G4 (`T-008` & `T-009`) resmi dibuka pada branch `feat/T-008-tutorial-qa`.

## Next owner

A4 — Muhammad Rafiq Abdurrasyid (`103012400240`) untuk sign-off Gate G3, `T-008` (Tutorial & QA / Human Eval 2 penilai), dan `T-009` (Video & Slide).
