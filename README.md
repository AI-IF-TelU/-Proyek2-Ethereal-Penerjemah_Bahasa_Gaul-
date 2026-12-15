# BAKUIN

**Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku — oleh Kelompok Ethereal**

BAKUIN adalah proyek fine-tuning Local LLM oleh **Kelompok Ethereal** untuk mengubah kalimat bahasa Indonesia informal/slang menjadi bahasa Indonesia baku yang tetap mempertahankan makna. Model utama adalah **Qwen2.5-3B-Instruct** dengan **QLoRA** (dilatih dan dievaluasi di **Google Colab** melalui `notebooks/01_colab_finetune_and_export.ipynb` dan `notebooks/02_colab_evaluate_and_merge.ipynb`), lalu diekspor ke **GGUF** dan dijalankan **100% lokal** melalui **Ollama** + **Streamlit**.

> Status: dataset frozen **`v1.1-mit-clean`**; **G1 PASS** dan **T-005 SELESAI** pada run Colab `20261214T101316Z` (Fase 1–4: review valid 190/190, `v1` terpilih & dikunci, evaluasi test in-domain/OOD 442 baris, serta merge/reload `bfloat16` terverifikasi di Google Drive). **Gate G2 berstatus `REVIEW` (siap PASS)** menunggu konfirmasi terima A3 untuk memulai **T-006 (Export GGUF)**. Lihat [`PROJECT_STATE.yaml`](PROJECT_STATE.yaml), [`docs/PROGRESS.md`](docs/PROGRESS.md), [`reports/evaluation_report.md`](reports/evaluation_report.md), serta [`docs/handoffs/G2-model-to-deploy.md`](docs/handoffs/G2-model-to-deploy.md).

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

Seluruh **Fase 1–4 T-005 telah selesai** pada run Colab `20261214T101316Z`: arsip Fase 1 asli dipertahankan utuh di [`reports/t005-valid-v1-review/`](reports/t005-valid-v1-review/), arsip lengkap 43 berkas audit Fase 1–4 tersedia di [`reports/t005-final/`](reports/t005-final/), prediksi test gabungan 442 baris di [`reports/eval_predictions.csv`](reports/eval_predictions.csv), dan laporan kanonik di [`reports/evaluation_report.md`](reports/evaluation_report.md). Model terpilih `v1` telah di-merge (`bfloat16`) dan lulus verifikasi reload di Google Drive. **Gate G2 saat ini berstatus `REVIEW` (menunggu sign-off A3 sebelum `T-006`)**; panduan estafet lengkap untuk A3 ada di [handoff G2](docs/handoffs/G2-model-to-deploy.md).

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
