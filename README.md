# BAKUIN

**Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku — oleh Kelompok Ethereal**

BAKUIN adalah proyek fine-tuning Local LLM oleh **Kelompok Ethereal** untuk mengubah kalimat bahasa Indonesia informal/slang menjadi bahasa Indonesia baku yang tetap mempertahankan makna. Model utama yang direncanakan adalah **Qwen2.5-3B-Instruct** dengan **QLoRA**, diekspor ke **GGUF** dan dijalankan lokal melalui **Ollama** + **Streamlit**.

> Status: **scaffold**. Model, dataset, dan hasil evaluasi belum diisi. Lihat [`docs/PROGRESS.md`](docs/PROGRESS.md) untuk status terbaru.

## Quickstart

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/WSL
source .venv/bin/activate

pip install -r requirements.txt
python src/prepare_data.py --help
python src/baseline_dictionary.py --help
```

Jika memakai Windows tanpa `make`, gunakan `scripts/run.ps1` atau perintah Python langsung.

## Perintah utama

```bash
make data       # raw -> interim -> processed
make baseline   # baseline kamus
make train      # QLoRA
make eval       # evaluasi base vs tuned vs dictionary
make app        # Streamlit UI
make check      # pytest + validasi schema
```

## Struktur singkat

```text
bakuin/
├── AGENTS.md              # aturan utama untuk anggota dan AI
├── PROJECT_STATE.yaml     # gate, owner, task berikutnya
├── data/                  # raw, interim, processed, lexicon
├── src/                   # pipeline dan aplikasi
├── configs/               # konfigurasi QLoRA
├── prompts/               # system prompt dan few-shot
├── schemas/               # kontrak data dan output
├── tests/                 # smoke test dan validasi
├── demo/                  # Modelfile Ollama
├── docs/                  # tutorial, arsitektur, progress, task, handoff
├── reports/               # hasil training/evaluasi
└── video/                 # link publikasi
```

## Dataset

Rencana sumber data:

- [STIF-Indonesia](https://github.com/haryoa/stif-indonesia) — MIT, parallel informal-formal domain customer service.
- [IndoCollex](https://github.com/haryoa/indo-collex) — MIT, lexicon dan pasangan transformasi.
- [Parallel corpus for lexical normalization](https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization) — 4.910 pasangan; lisensi tidak eksplisit.
- [Kamus Alay](https://github.com/nasalsabila/kamus-alay) — lexicon; lisensi tidak jelas.
- [NLP Bahasa Resources](https://github.com/louisowen6/NLP_bahasa_resources) — MIT, combined slang words.

Detail ada di [`data/SOURCES.md`](data/SOURCES.md) dan [`data/DATASET_CARD.md`](data/DATASET_CARD.md). Jangan commit data mentah yang lisensinya tidak jelas.

## Tim — Kelompok Ethereal

| Peran | Nama | Fokus |
|---|---|---|
| Data Engineer & Prep Specialist | [Nama 1] | Dataset, cleaning, anotasi, split |
| ML/Fine-Tuning Engineer | [Nama 2] | Training, evaluasi otomatis, merge model |
| Deployment & Integration | [Nama 3] | Konversi GGUF, Ollama, UI, benchmark |
| Technical Writer & QA | [Nama 4] | Tutorial, testing, publikasi |

## Untuk anggota dan AI

1. Baca [`AGENTS.md`](AGENTS.md).
2. Cek [`PROJECT_STATE.yaml`](PROJECT_STATE.yaml) dan [`docs/PROGRESS.md`](docs/PROGRESS.md).
3. Baca task packet di [`docs/tasks/`](docs/tasks/).
4. Jangan mengubah data frozen, test set, atau file milik role lain tanpa handoff.

## Lisensi

Kode proyek belum ditetapkan lisensinya. Dataset mengikuti lisensi masing-masing sumber. Tambahkan `LICENSE` sebelum publikasi jika diperlukan.
