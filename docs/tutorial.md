# Tutorial BAKUIN

> Template. Lengkapi setiap bagian dengan screenshot dan output aktual.

## 1. Pendahuluan

- Masalah: slang dan bahasa informal sulit dinormalisasi.
- Tujuan: penerjemah lokal informal → baku.
- Demo singkat.

## 2. Prasyarat

- OS, Python, GPU/VRAM, Ollama.
- Cek:

```bash
python --version
nvidia-smi
ollama --version
```

## 3. Instalasi

```bash
git clone <URL_REPO>
cd bakuin
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Dataset

- Sumber: `data/SOURCES.md`.
- Skema: `docs/DATA_CONTRACT.md`.
- Jalankan:

```bash
python src/prepare_data.py --dry-run
```

## 5. Baseline

```bash
python src/baseline_dictionary.py --lexicon data/lexicon/combined_slang.json --text "gw gak ngerti"
```

## 6. Fine-tuning

```bash
python src/train_qlora.py --config configs/qlora_qwen3b.yaml --dry-run
```

Isi dengan log, kurva loss, dan hyperparameter aktual.

## 7. Evaluasi

```bash
python src/evaluate.py --predictions reports/eval_predictions.csv
```

## 8. Export GGUF

```bash
python src/export_gguf.py
```

## 9. Deployment

```bash
ollama create bakuin-tuned -f demo/Modelfile.tuned
ollama run bakuin-tuned "gw gak ngerti maksud lo"
streamlit run src/app.py
```

## 10. Demo before/after

Isi tabel base vs tuned dan screenshot.

## 11. Troubleshooting

- CUDA OOM.
- Model tidak ditemukan.
- Ollama tidak berjalan.
- UI tidak connect.

## 12. Keterbatasan

- Slang berubah.
- Domain terbatas.
- Bukan pengganti editor profesional.

## 13. Referensi
