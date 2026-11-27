# Deployment

## 1. Prasyarat

- Ollama terpasang.
- Model GGUF tersedia di `models/gguf/`.
- Python dependencies terpasang.

## 2. Import model

```bash
ollama create bakuin-base -f demo/Modelfile.base
ollama create bakuin-tuned -f demo/Modelfile.tuned
ollama list
```

## 3. Uji CLI

```bash
ollama run bakuin-tuned "gw tadi gak sengaja liat story lo"
```

## 4. Jalankan UI

```bash
streamlit run src/app.py
```

Buka `http://localhost:8501`.

## 5. Environment

```bash
OLLAMA_HOST=http://127.0.0.1:11434
MODEL_BASE=bakuin-base
MODEL_TUNED=bakuin-tuned
```

## 6. Troubleshooting

| Gejala | Solusi |
|---|---|
| `model not found` | Jalankan `ollama list`; cek nama di Modelfile |
| UI tidak connect | Pastikan `ollama serve` berjalan |
| Respons lambat | Cek VRAM/RAM; gunakan Q4_K_M |
| Output kosong | Cek prompt dan log Ollama |
| Port bentrok | Jalankan Streamlit dengan `--server.port` lain |

## 7. Benchmark

Catat:

- GPU/CPU,
- RAM/VRAM,
- model,
- panjang input,
- latency.
