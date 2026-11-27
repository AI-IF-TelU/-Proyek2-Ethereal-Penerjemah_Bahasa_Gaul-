# Arsitektur

## Alur data

```mermaid
flowchart LR
    A[data/raw] --> B[src/prepare_data.py]
    B --> C[data/interim]
    C --> D[data/processed]
    D --> E[src/train_qlora.py]
    E --> F[models/adapter]
    F --> G[merge + GGUF]
    G --> H[Ollama]
    H --> I[src/app.py]
    D --> J[src/evaluate.py]
    E --> J
    J --> K[reports/]
```

## Komponen

| Komponen | Fungsi |
|---|---|
| `prepare_data.py` | Ekstraksi, cleaning, dedup, split |
| `baseline_dictionary.py` | Baseline non-LLM |
| `train_qlora.py` | Training QLoRA |
| `evaluate.py` | Metrik dan error analysis |
| `export_gguf.py` | Merge, convert, quantize |
| `app.py` | UI Streamlit |
| Ollama | Runtime model lokal |

## Keputusan desain

- Qwen2.5-3B-Instruct karena ukuran realistis untuk QLoRA dan dukungan bahasa Indonesia.
- QLoRA 4-bit untuk VRAM 8 GB.
- Ollama untuk deployment lokal tanpa API cloud.
- Streamlit untuk demo side-by-side.
- Dataset dipisah raw/interim/processed untuk audit trail.

Detail keputusan: `docs/decisions.md`.
