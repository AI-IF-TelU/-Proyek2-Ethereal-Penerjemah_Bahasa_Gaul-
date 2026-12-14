# BAKUIN

**Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku — oleh Kelompok Ethereal**

BAKUIN adalah proyek fine-tuning Local LLM oleh **Kelompok Ethereal** untuk mengubah kalimat bahasa Indonesia informal/slang menjadi bahasa Indonesia baku yang tetap mempertahankan makna. Model utama yang direncanakan adalah **Qwen2.5-3B-Instruct** dengan **QLoRA** (dilatih di **Google Colab** melalui `notebooks/01_colab_finetune_and_export.ipynb`), lalu diekspor ke **GGUF** dan dijalankan **100% lokal** melalui **Ollama** + **Streamlit**.

> Status: dataset frozen **`v1.1-mit-clean`**; **G1 PASS diterima pengguna** setelah training Colab Qwen 3B dan review checkpoint terbaik. Pekerjaan aktif A2 adalah **T-005**: evaluasi, error analysis, kandidat v2, dan merge. Lihat [`docs/PROGRESS.md`](docs/PROGRESS.md) serta [`reports/training_report.md`](reports/training_report.md).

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
make baseline   # baseline kamus + model base pada valid (GPU untuk Qwen 3B)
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
├── docs/                  # tutorial, arsitektur, progress, task, handoff, prompt_logs
├── reports/               # hasil training/evaluasi
└── video/                 # link publikasi
```

## Dataset

Sumber yang pernah ditinjau (tidak semuanya digunakan pada dataset final `v1.1-mit-clean`):

- [STIF-Indonesia](https://github.com/haryoa/stif-indonesia) — MIT, parallel informal-formal domain customer service.
- [IndoCollex](https://github.com/haryoa/indo-collex) — MIT, lexicon dan pasangan transformasi.
- [Parallel corpus for lexical normalization](https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization) — 4.910 pasangan; lisensi tidak eksplisit.
- [Kamus Alay](https://github.com/nasalsabila/kamus-alay) — lexicon; lisensi tidak jelas.
- [NLP Bahasa Resources](https://github.com/louisowen6/NLP_bahasa_resources) — MIT, combined slang words.

Detail ada di [`data/SOURCES.md`](data/SOURCES.md) dan [`data/DATASET_CARD.md`](data/DATASET_CARD.md). Jangan commit data mentah yang lisensinya tidak jelas.

### Menjalankan T-004

Buka [`notebooks/01_colab_finetune_and_export.ipynb`](notebooks/01_colab_finetune_and_export.ipynb) pada Google Colab, aktifkan GPU, lalu jalankan sel berurutan. Karena repo private, notebook memakai upload ZIP sumber dari checkout `feat/T-004-training`, bukan clone anonim atau token tertanam. Petunjuk ZIP ada di [`notebooks/README.md`](notebooks/README.md). Notebook meminta izin mount Drive dan memanggil CLI proyek; checkpoint, adapter, prediksi, serta laporan disimpan di Drive. Notebook T-004 tidak menjalankan evaluasi test, merge, atau ekspor GGUF.

Untuk baseline kamus tanpa GPU:

```bash
python src/run_baselines.py --config configs/qlora_qwen3b.yaml --method dictionary
```

Dependensi training terkunci berada di `configs/requirements-training.txt` dan direferensikan oleh `requirements.txt`. Dataset MIT tidak mengubah lisensi Qwen 3B: model memakai [Qwen Research License](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/LICENSE) untuk riset/evaluasi nonkomersial.

### Menjalankan T-005 setelah G1 PASS

Gunakan [`notebooks/02_colab_evaluate_and_merge.ipynb`](notebooks/02_colab_evaluate_and_merge.ipynb), bukan menjalankan ulang training v1. Repo private memakai ZIP sumber T-005; petunjuk packaging dan fase ada di [`notebooks/README.md`](notebooks/README.md).

Jalankan setup dan **Fase 1 (valid-v1)** terlebih dahulu, kemudian tinjau `error_analysis.csv` berdasarkan [taksonomi E1-E8](docs/evaluation.md). Notebook meminta review serta rationale manusia sebelum v2, memilih model hanya dari valid, mengunci selection sebelum test, lalu merge/reload model penuh. Jangan Run all atau memakai test untuk tuning. Bobot tetap di Drive; model merged baru diserahkan ke A3 setelah G2 diterima.

Hasil Fase 1 sudah tersedia: [`reports/t005-valid-v1-review/`](reports/t005-valid-v1-review/), run Colab `20261214T101316Z`. Worksheet lokal masih **0/190 berlabel review**. Langkah berikutnya review dan rationale Fase 2A, bukan mengulang v1; petunjuk estafet A1 ada di [handoff G2](docs/handoffs/G2-model-to-deploy.md). Ini belum G2 PASS.



## Tim — Kelompok Ethereal

> **Metode & Tenggat:** Waterfall 4 Tahap Berurutan (`A1 → A2 → A3 → A4`, 7–24 Des 2026) · Presentasi & Demo Live **17 Desember 2026** · Commit Final **24 Desember 2026**.

| Kode | Peran | Nama | NIM | Fokus |
|---|---|---|---|---|
| A1 | Data Engineer & Prep Specialist | Samuel Aaron | `103012580024` | Dataset, cleaning, anotasi, split |
| A2 | ML/Fine-Tuning Engineer | Marthin M. Tambunan | `103012580055` | Training, evaluasi otomatis, merge model |
| A3 | Deployment & Integration | Hafiz Fajar Ramadhan | `103012430027` | Konversi GGUF, Ollama, UI, benchmark |
| A4 | Technical Writer & QA | Muhammad Rafiq Abdurrasyid | `103012400240` | Tutorial, human eval, testing, publikasi |

## Untuk anggota dan AI

1. Baca [`AGENTS.md`](AGENTS.md).
2. Cek [`PROJECT_STATE.yaml`](PROJECT_STATE.yaml) dan [`docs/PROGRESS.md`](docs/PROGRESS.md).
3. Baca task packet di [`docs/tasks/`](docs/tasks/).
4. Jangan mengubah data frozen, test set, atau file milik role lain tanpa handoff.

## Lisensi

Kode proyek belum ditetapkan lisensinya. Dataset mengikuti lisensi masing-masing sumber. Tambahkan `LICENSE` sebelum publikasi jika diperlukan.
