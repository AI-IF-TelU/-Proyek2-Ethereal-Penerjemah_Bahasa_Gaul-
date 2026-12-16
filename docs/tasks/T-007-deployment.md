# T-007 — Ollama dan UI demo

- Gate: G3
- Owner: A3 — Hafiz Fajar Ramadhan (`103012430027`)
- Status: SELESAI
- Dependency: T-006

## Tujuan

Menjalankan model fine-tuned di Ollama dan membuat UI side-by-side.

## File yang boleh diubah

- `src/app.py`
- `demo/`
- `docs/deployment.md`

## File read-only

- `models/gguf/`
- `prompts/system_id.txt`
- `data/processed/`

## Input

- `models/gguf/bakuin-tuned-q4_k_m.gguf`
- `models/gguf/bakuin-base-q4_k_m.gguf`

## Output

- `demo/Modelfile.base`
- `demo/Modelfile.tuned`
- Screenshot UI di `docs/images/`.

## Acceptance criteria

- [x] `ollama run bakuin-tuned` berfungsi.
- [x] UI menampilkan base vs tuned.
- [x] Ada screenshot dan latency.
- [x] Fresh clone berhasil (`pytest` lulus & `Modelfile` memakai path relatif `../models/gguf/`).

## Perintah

```bash
ollama create bakuin-tuned -f demo/Modelfile.tuned
streamlit run src/app.py
make check
```

## Handoff

- Apa yang berubah: Perbaikan `demo/Modelfile.base` & `demo/Modelfile.tuned` (path `../models/gguf/`, newline ChatML `<|im_end|>\n<|im_start|>`, `num_predict 128`), peningkatan UI `src/app.py` (contoh cepat, side-by-side base vs tuned, metrik latensi & tok/s, word-level diff aman XSS, normalisasi `OLLAMA_HOST`), unit test `tests/test_app.py`, benchmark lokal RTX 3050 6GB di `docs/deployment.md`, dan screenshot `docs/images/ui_demo_side_by_side.png`.
- Yang belum selesai: Menunggu review & sign-off Gate G3 oleh A4 (`T-008` & `T-009`).
- Perintah yang sudah dijalankan: `ollama create bakuin-base -f demo/Modelfile.base`, `ollama create bakuin-tuned -f demo/Modelfile.tuned`, `ollama run bakuin-tuned`, benchmark `/api/chat`, `streamlit run src/app.py`, `python -m pytest -q`.
- Blocker: Tidak ada (`OLLAMA_HOST=0.0.0.0` di Windows sudah ditangani otomatis oleh `normalize_ollama_host()` di `src/app.py`).
