# T-007 — Ollama dan UI demo

- Gate: G3
- Owner: A3 — Hafiz Fajar Ramadhan (`103012430027`)
- Status: BELUM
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

- [ ] `ollama run bakuin-tuned` berfungsi.
- [ ] UI menampilkan base vs tuned.
- [ ] Ada screenshot dan latency.
- [ ] Fresh clone berhasil.

## Perintah

```bash
ollama create bakuin-tuned -f demo/Modelfile.tuned
streamlit run src/app.py
make check
```

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
