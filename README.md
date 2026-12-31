# BAKUIN v2

**Sistem Normalisasi & Audit Kebahasaan Indonesia Multi-Domain Berbasis Neuro-Symbolic Local LLM — oleh Kelompok Ethereal**

BAKUIN v2 mengembangkan fine-tuning Local LLM **Qwen2.5-3B-Instruct** dengan **QLoRA** (dataset `v1.1-mit-clean`, 100% MIT, 2.359 pasangan kalimat) yang diekspor ke **GGUF `Q4_K_M` (`1,797 GiB`)** dan diperkuat lapisan **Neuro-Symbolic Hybrid Guardrail** (`src/hybrid_normalizer.py`), **Batch Normalizer CS**, **FastAPI REST API**, serta **Dual-Mode Deployment** (100% lokal via **Ollama + Streamlit** dan publik via **Hugging Face Spaces Docker SDK**).

## Ringkasan Kelengkapan Tugas Proyek 2 (CAK4KBB3 2026-1)

| Komponen Wajib | Tautan Langsung di Repositori | Status |
|---|---|---|
| **(1) Info Deployment** | [`docs/deployment.md`](docs/deployment.md) · Lokal 100% Offline (Ollama GGUF `Q4_K_M` + Streamlit 4-Tab + FastAPI REST API) · Paket Docker/Cloud siap-deploy [`deploy/hf_space/`](deploy/hf_space/) · Bobot Model Merged (Google Drive Publik, 14/14 SHA-256): [Download Folder `merged/`](https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing) | Lengkap & Reproducible |
| **(2) Dokumen Laporan** | **Laporan Proyek 2 Resmi:** [`docs/laporan.pdf`](docs/laporan.pdf) ([Markdown](docs/laporan.md)) · **Tutorial Replikasi:** [`docs/tutorial.pdf`](docs/tutorial.pdf) ([Markdown](docs/tutorial.md)) · **Evaluasi & Ablasi:** [`reports/evaluation_report.md`](reports/evaluation_report.md) & [`reports/hybrid_ablation.md`](reports/hybrid_ablation.md) | Lengkap (PDF + MD) |
| **(3) Slide Presentasi** | **Slide Revisi Final (12 Slide, 16:9):** [`video/slides_revisi.pdf`](video/slides_revisi.pdf) · [`video/slides_revisi.pptx`](video/slides_revisi.pptx) · [`video/slides_revisi.md`](video/slides_revisi.md) | Lengkap (PDF + PPTX) |

---

## Diversifikasi BAKUIN v2 (Pembeda dari Penerjemah Bahasa Gaul Konvensional)

Untuk membedakan BAKUIN secara substantif dari proyek penerjemah bahasa gaul 1-kalimat biasa, BAKUIN v2 menggabungkan **QLoRA Fine-Tuned LLM** dengan **6 pilar diversifikasi terukur**:

1. **Neuro-Symbolic Hybrid Guardrail ([`src/hybrid_normalizer.py`](src/hybrid_normalizer.py)):** dibangun langsung dari hasil *error analysis* manual 190/190 (`E1`–`E8`) untuk memperbaiki *domain shift*, ejaan EYD V, dan *repetition loop* secara deterministik.
2. **Domain-Aware Disambiguation (`auto` / `customer-service` / `kampus` / `gaming` / `umum`):** mengatasi polisemi lintas domain yang sebelumnya gagal pada model CS murni — misalnya `min 1` di gaming diterjemahkan menjadi **`kurang 1`** (bukan `admin 1`), `dl` di kampus menjadi **`tenggat waktu`**, serta istilah *unseen slang* (`dospem`, `asdosnya`, `hima`, `proker`, `mabar`, `push rank`, `respawn`).
3. **Dual Register & Kontrol Campur Kode (`E5`):** pengguna dapat memilih **`Baku Natural CS`** (mempertahankan istilah digital umum seperti `DM`, `login`, `cashback`) atau **`PUEBI / EYD V Ketat`** (mengindonesiakan istilah asing ke `pesan langsung`, `masuk akun`, `uang kembali`, `galat`).
4. **Automated Entity Integrity Audit (`E4`) & Anti-Repetition Loop (`E8`):** verifikasi otomatis keutuhan angka/URL/email (**100,0% Entity Pass Rate** di semua split), pemotong *repetition loop* 12× (`slang-001814`), skor kebakuan heuristik, dan tabel penjelasan tiap kata yang berubah.
5. **Siap Integrasi Produksi Helpdesk & Riset:**
   - **Batch Normalizer (`src/app.py` Tab 2):** unggah log tiket `.csv`/`.txt`, proses massal, dan unduh hasil `.csv` + laporan audit `.json`.
   - **FastAPI REST API ([`src/api.py`](src/api.py)):** endpoint `GET /health`, `POST /v1/normalize`, `POST /v1/batch`, `POST /v1/audit`, `GET /v1/benchmarks` dengan dokumentasi OpenAPI otomatis di `/docs`.
6. **Interactive Benchmark Explorer (442 Test Terkunci) & Dual-Mode Deployment:** eksplorasi langsung seluruh 442 sampel uji (`test_indomain` + `test_ood`) di Tab 3 UI, berjalan 100% lokal (Ollama RTX 3050 `< 1s`, atau langsung tanpa GPU lewat Mode Simbolik Transparan) sekaligus dilengkapi paket kontainer Docker (`deploy/hf_space/`) yang siap di-host ke cloud/server publik kapan saja.

### Ringkasan Hasil Evaluasi Terkunci & Ablasi Hybrid (`n = 442` Test)

| Split / Domain | n | Dictionary chrF++ | Base Qwen 3B chrF++ | QLoRA v1 chrF++ | **BAKUIN v2 Hybrid chrF++** | Delta vs v1 | QLoRA v1 BLEU | **Hybrid BLEU** | Entity Pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `valid` (`customer-service`) | 190 | 65,35 | 42,93 | 75,85 | **76,21** | +0,36 | 53,42 | **54,29** | 100,0% |
| `test_indomain` (`customer-service`) | 342 | 64,46 | 40,86 | 73,39 | **73,56** | +0,17 | 51,29 | **52,11** | 100,0% |
| `test_ood` (Gabungan OOD) | 100 | 39,45 | 40,63 | 44,25 | **49,03** | **+4,78** | 19,89 | **24,34** | 100,0% |
| `test_ood` (`kampus`) | 50 | 49,95 | 48,25 | 54,71 | **59,07** | **+4,36** | 27,73 | **32,32** | 100,0% |
| `test_ood` (`gaming`) | 50 | 28,88 | 32,77 | 33,76 | **38,96** | **+5,20** | 11,62 | **16,16** | 100,0% |

![Evaluasi Ablasi Neuro-Symbolic Hybrid Guardrail BAKUIN v2](docs/images/hybrid_ablation_comparison.png)

*(Detail metrik BERTScore F1 kanonik T-005 di [`reports/evaluation_report.md`](reports/evaluation_report.md) dan ablasi lengkap di [`reports/hybrid_ablation.md`](reports/hybrid_ablation.md); reproduksi: `python src/eval_hybrid.py`.)*

---

## Quickstart (Web UI, REST API & Deployment Publik)

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux / macOS / WSL
source .venv/bin/activate

# Instalasi ringan untuk Web UI, REST API, Ablasi & Test (tanpa PyTorch/CUDA)
pip install -r requirements-app.txt
pip install pytest jsonschema httpx

# 1. Jalankan Streamlit Web App (4 Tab: Penerjemah, Batch CS, Benchmark Explorer, API)
streamlit run src/app.py

# 2. Jalankan FastAPI REST API (Swagger UI tersedia di http://127.0.0.1:8000/docs)
uvicorn src.api:app --host 0.0.0.0 --port 8000

# 3. Reproduksi evaluasi ablasi Hybrid Guardrail (442 test + 190 valid)
python src/eval_hybrid.py

# 4. Jalankan seluruh suite pengujian
python -m pytest -q
```

Jika memakai Windows tanpa `make`, gunakan `.\scripts\run.ps1 app`, `.\scripts\run.ps1 api`, `.\scripts\run.ps1 ablation`, atau `.\scripts\run.ps1 check`.

### Deploy Publik ke Hugging Face Spaces (1 Perintah)

```bash
# Login sekali ke Hugging Face
hf auth login

# Deploy aplikasi web publik + FastAPI (Docker SDK, 16 GB RAM CPU gratis)
python scripts/deploy_hf_space.py --space-id <hf-username>/bakuin

# (Opsional) Sekaligus unggah GGUF Q4_K_M agar LLM Qwen2.5-3B fine-tuned jalan LIVE di Space
python scripts/deploy_hf_space.py --space-id <hf-username>/bakuin \
  --model-repo <hf-username>/bakuin-qwen2.5-3b-gguf \
  --gguf-path models/gguf/bakuin-tuned-q4_k_m.gguf
```

Panduan deployment lokal (Ollama + RTX 3050 6GB, latensi **0,27–0,66s**) dan deployment publik lengkap ada di [`docs/deployment.md`](docs/deployment.md).

---

## Struktur Repositori

```text
bakuin/
├── AGENTS.md                 # Aturan utama kolaborasi & AI
├── PROJECT_STATE.yaml        # Status gate, owner, path frozen
├── deploy/hf_space/          # Paket Docker SDK publik untuk Hugging Face Spaces
├── data/                     # raw, interim, processed (v1.1-mit-clean frozen), lexicon (3.506 MIT)
├── src/                      # prepare_data, train_qlora, evaluate, finalize_model, export_gguf,
│                             # hybrid_normalizer, llm_backend, api (FastAPI), app (Streamlit 4-Tab)
├── configs/                  # Konfigurasi QLoRA & lisensi Qwen
├── prompts/                  # System prompt frozen (system_id.txt)
├── schemas/                  # JSON Schema dataset & output
├── tests/                    # Suite pengujian otomatis (pytest)
├── demo/                     # Modelfile Ollama (base & tuned)
├── docs/                     # laporan.pdf, tutorial.pdf, deployment.md, PROGRESS.md, handoffs/, images/
├── reports/                  # evaluation_report.md, hybrid_ablation.md, eval_predictions.csv, t005-final/
├── scripts/                  # run.ps1, deploy_hf_space.py, build_docs_and_slides.py
└── video/                    # slides_revisi.{pptx,pdf,md}, slides.{pdf,md}, link.md
```

## Dataset & Lisensi

- **Dataset final (`v1.1-mit-clean`):** **2.359 pasang** (`train=1.727`, `valid=190`, `test_indomain=342`, `test_ood=100` kampus+gaming) + **3.506 entri kamus slang** — **100% berlisensi `MIT`** (sumber: [STIF-Indonesia](https://github.com/haryoa/stif-indonesia), [IndoCollex](https://github.com/haryoa/indo-collex), [NLP Bahasa Resources](https://github.com/louisowen6/NLP_bahasa_resources)). Detail di [`data/SOURCES.md`](data/SOURCES.md) dan [`data/DATASET_CARD.md`](data/DATASET_CARD.md).
- **Bobot model (`Qwen2.5-3B-Instruct`):** mengikuti **[Qwen Research License Agreement](configs/QWEN_RESEARCH_LICENSE.txt)** untuk riset dan evaluasi nonkomersial (`LICENSE` dan `NOTICE` disertakan pada artefak model).

## Tim — Kelompok Ethereal

> **Mata Kuliah:** CAK4KBB3 2026-1 · **Metode:** Waterfall 4 Tahap Berurutan (`A1 → A2 → A3 → A4`) + Diversifikasi Neuro-Symbolic Finalisasi 31 Desember 2026.

| Kode | Peran | Nama | NIM | Fokus |
|---|---|---|---|---|
| **A1** | Data Engineer & Prep Specialist | Samuel Aaron | `103012580024` | Dataset `v1.1-mit-clean`, cleaning, anotasi OOD, review valid 190/190 |
| **A2** | ML/Fine-Tuning Engineer & Repo Admin | Marthin M. Tambunan | `103012580055` | QLoRA v1/v2, evaluasi, merge `bf16`, Neuro-Symbolic Guardrail, REST API & deployment publik |
| **A3** | Deployment & Integration | Hafiz Fajar Ramadhan | `103012430027` | Konversi GGUF `Q4_K_M`, Ollama, UI awal, benchmark RTX 3050 6GB |
| **A4** | Technical Writer & QA | Muhammad Rafiq Abdurrasyid | `103012400240` | Tutorial PDF, template human eval, aset visual, slide presentasi |

## Untuk Anggota dan AI

1. Baca [`AGENTS.md`](AGENTS.md), [`PROJECT_STATE.yaml`](PROJECT_STATE.yaml), dan [`docs/PROGRESS.md`](docs/PROGRESS.md).
2. Jangan mengubah `data/processed/` atau `prompts/system_id.txt` (*frozen*).
3. Jalankan `python -m pytest -q` sebelum melakukan commit/PR.
