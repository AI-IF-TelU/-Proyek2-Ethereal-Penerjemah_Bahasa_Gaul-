# Deployment BAKUIN v2 (Publik & 100% Lokal)

BAKUIN v2 mendukung **dua mode deployment** dengan satu kontrak prompt *frozen* (`prompts/system_id.txt`) dan lapisan **Neuro-Symbolic Hybrid Guardrail** (`src/hybrid_normalizer.py`):

1. **Deployment Publik (Bisa Diakses Publik via Browser):** Hugging Face Spaces Docker SDK (`deploy/hf_space/`, 2 vCPU / **16 GB RAM gratis**) yang menjalankan **Streamlit 4-Tab UI** (`:7860`) sekaligus **FastAPI REST API** (`:8000`) dan memuat `bakuin-tuned-q4_k_m.gguf` melalui `llama-cpp-python` (dengan *fallback* transparan ke Mode Simbolik bila `HF_MODEL_REPO` belum diset).
2. **Deployment 100% Lokal (Offline):** Ollama (`bakuin-base` & `bakuin-tuned`, GGUF `Q4_K_M` `1,797 GiB`) + Streamlit UI (`localhost:8501`) + FastAPI (`localhost:8000`), mencatat latensi warm **0,27–0,66 detik (~72 tok/s)** di RTX 3050 6GB.

---

## 0. Info Deployment Publik & Artefak Model

| Layanan / Artefak | Akses / Lokasi | Keterangan |
|---|---|---|
| **Repositori Publik GitHub** | <https://github.com/AI-IF-TelU/-Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-> | Kode penuh, dataset `v1.1-mit-clean`, laporan PDF, slide revisi, paket Docker HF Spaces |
| **Bobot Model Merged (`bfloat16`, ~6,17 GB)** | <https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing> | 14/14 file terverifikasi SHA-256 (`merge_manifest.json`) + `LICENSE`/`NOTICE` Qwen |
| **Paket Deployment Publik (Hugging Face Spaces)** | [`deploy/hf_space/`](../deploy/hf_space/) & [`scripts/deploy_hf_space.py`](../scripts/deploy_hf_space.py) | Docker Python 3.11 + Streamlit `:7860` + FastAPI `:8000` + `llama-cpp-python` CPU wheel |
| **Streamlit Community Cloud (Alternatif Cepat)** | Entrypoint `src/app.py` · dependensi `requirements-app.txt` | Deploy langsung dari GitHub dalam ~2 menit (Mode Simbolik + Batch + Benchmark Explorer 442 Test, atau sambungkan `BAKUIN_API_URL`) |

### Cara Publish Live ke Hugging Face Spaces (1 Perintah)

```bash
# 1. Login akun Hugging Face (atau set environment variable HF_TOKEN)
hf auth login

# 2. Deploy aplikasi publik (UI 4-Tab + FastAPI) ke Space publik
python scripts/deploy_hf_space.py --space-id <hf-username>/bakuin

# 3. (Direkomendasikan) Unggah sekaligus file bakuin-tuned-q4_k_m.gguf agar LLM Qwen 3B jalan LIVE
python scripts/deploy_hf_space.py --space-id <hf-username>/bakuin \
  --model-repo <hf-username>/bakuin-qwen2.5-3b-gguf \
  --gguf-path models/gguf/bakuin-tuned-q4_k_m.gguf
```

Setelah selesai, aplikasi dapat langsung dibuka publik di:
`https://huggingface.co/spaces/<hf-username>/bakuin`

### Variabel Lingkungan Multi-Backend (`src/llm_backend.py`)

| Variabel | Default | Fungsi |
|---|---|---|
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Endpoint server Ollama lokal (prioritas 1 jika aktif) |
| `MODEL_BASE` / `MODEL_TUNED` | `bakuin-base` / `bakuin-tuned` | Nama model pada Ollama |
| `GGUF_MODEL_PATH` | `models/gguf/bakuin-tuned-q4_k_m.gguf` | Path lokal file `.gguf` untuk `llama-cpp-python` |
| `HF_MODEL_REPO` / `HF_MODEL_FILE` | *(kosong)* / `bakuin-tuned-q4_k_m.gguf` | Auto-download GGUF dari Hugging Face Hub saat Space dijalankan |
| `BAKUIN_API_URL` / `BAKUIN_API_KEY` | *(kosong)* | Opsional: endpoint LLM kompatibel OpenAI |
| `BAKUIN_BACKEND` | *(auto)* | Opsional: paksa `ollama`, `llama_cpp`, `openai_compat`, atau `symbolic_hybrid` |

---

## 1. Prasyarat Deployment Lokal (Ollama)

- Ollama terpasang (`ollama --version`).
- Model GGUF `Q4_K_M` tersedia di `models/gguf/` (tidak di-commit ke Git):
  - `models/gguf/bakuin-tuned-q4_k_m.gguf`
  - `models/gguf/bakuin-base-q4_k_m.gguf`
- Dependensi web/API terpasang: `pip install -r requirements-app.txt`.

## 1.5 Reproduksi Konversi GGUF `Q4_K_M` (T-006 — `llama.cpp`)

Model `merged/` hasil Gate G2 berformat standar HuggingFace 2-shard `bfloat16` `safetensors`, sehingga konversi dilakukan dengan **`llama.cpp`** (`convert_hf_to_gguf.py --outtype bf16` lalu `llama-quantize ... Q4_K_M`).

**Jalur utama (Google Colab CPU):**
1. Jalankan `notebooks/03_colab_export_gguf.ipynb` di Google Colab (CPU cukup).
2. Notebook memverifikasi 14 hash SHA-256 `merged/` terhadap `reports/t005-final/merged/merge_manifest.json`, lalu mengekspor `bakuin-tuned-q4_k_m.gguf` dan `bakuin-base-q4_k_m.gguf` (`Qwen/Qwen2.5-3B-Instruct`, rev `aa8e72537993ba99e69dfaafa59ed015b17504d1`).
3. Unduh kedua berkas `.gguf` ke `models/gguf/` lokal, lalu verifikasi checksum:

```bash
python src/export_gguf.py --inspect-gguf
```

**Jalur lokal (`llama.cpp`):**

```bash
python src/export_gguf.py --verify-merged --merged-dir models/merged
python src/export_gguf.py --llama-cpp-dir /path/to/llama.cpp --run
```

**Artefak GGUF `Q4_K_M` terverifikasi (run Colab `2026-12-16T02:48:40Z`, `llama.cpp` commit `08c00f2becc85024ef5cb4d705e402bf9a65b0a0`, intermediate `bf16`):**

| Berkas | Kuantisasi | Ukuran | SHA-256 |
|---|---|---|---|
| `bakuin-tuned-q4_k_m.gguf` | `Q4_K_M` | 1,797 GiB (1.840,51 MiB / `1.929.910.976` B) | `e96ef223010dc869acb7771be128d9559c80b702845eebd538adda08957ef881` |
| `bakuin-base-q4_k_m.gguf` | `Q4_K_M` | 1,797 GiB (1.840,51 MiB / `1.929.911.584` B) | `c02a16458331f762cd7ebbe03aa3945d026f131d66d56aa09c545ae0dcd9a3c4` |

> Lisensi bobot model mengikuti **Qwen Research License Agreement** (`LICENSE` dan `NOTICE` turut disimpan di `models/gguf/` bersama artefak GGUF).

## 2. Import Model ke Ollama

```bash
ollama create bakuin-base -f demo/Modelfile.base
ollama create bakuin-tuned -f demo/Modelfile.tuned
ollama list
```

## 3. Uji CLI Ollama

```bash
ollama run bakuin-tuned "gw tadi gak sengaja liat story lo"
```

## 4. Jalankan UI Streamlit & FastAPI REST API

```bash
# UI Web 4-Tab (Penerjemah + Batch CS + Benchmark Explorer + Info API)
streamlit run src/app.py
# Buka http://localhost:8501

# FastAPI REST API (OpenAPI Swagger di http://127.0.0.1:8000/docs)
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

Contoh pemanggilan REST API:

```bash
curl -X POST http://127.0.0.1:8000/v1/normalize \
  -H "Content-Type: application/json" \
  -d '{"text":"ayo mabar skrng, masih min 1 mau push rank nich","domain":"gaming","register":"cs_natural"}'
```

## 5. Troubleshooting

| Gejala | Solusi |
|---|---|
| `model not found` | Jalankan `ollama list`; cek nama di Modelfile |
| UI tidak connect Ollama | Pastikan `ollama serve` berjalan; `src/app.py` otomatis menormalkan `OLLAMA_HOST=0.0.0.0` ke `http://127.0.0.1:11434` dan menyediakan fallback Mode Simbolik transparan bila server offline |
| Space HF berjalan di Mode Simbolik | Set variabel Space `HF_MODEL_REPO` ke repo model yang berisi `bakuin-tuned-q4_k_m.gguf` lalu restart Space |
| Respons lambat | Cek VRAM/RAM; gunakan `Q4_K_M` |
| Port bentrok | Jalankan Streamlit dengan `--server.port` lain atau Uvicorn `--port` lain |

## 6. Benchmark Lokal & Screenshot UI

### Spesifikasi Pengujian
- **CPU:** Intel Core i5-13450HX (13th Gen)
- **GPU / VRAM:** NVIDIA GeForce RTX 3050 6GB Laptop GPU (`6.144 MiB` VRAM, CUDA 13.0)
- **RAM:** 12 GB (`11,7 GB` usable)
- **Ollama:** `v0.40.22` (`num_predict=128`, `temperature=0`, `Q4_K_M`, 100% lokal)

### Hasil Benchmark Latensi (Warm Inference)

| Model | Panjang Input | Latensi | Token Output | Kecepatan |
|---|---|---:|---:|---:|
| `bakuin-tuned` | Pendek (7 kata) | 0,27 detik | 15 token | 73,3 tok/s |
| `bakuin-tuned` | Sedang (15 kata) | 0,50 detik | 32 token | 72,1 tok/s |
| `bakuin-tuned` | Panjang (25 kata) | 0,66 detik | 44 token | 71,3 tok/s |
| `bakuin-base` | Pendek (7 kata) | 0,33 detik | 17 token | 71,5 tok/s |
| `bakuin-base` | Sedang (15 kata) | 0,54 detik | 34 token | 70,6 tok/s |
| `bakuin-base` | Panjang (25 kata) | 1,12 detik | 76 token | 70,2 tok/s |

*(Catatan: cold-load pertama kali saat berganti model di VRAM memakan ~5–8 detik di UI Streamlit karena Ollama memuat ulang model 1,9 GB ke GPU; inferensi warm berikutnya di bawah 1 detik).*

### Screenshot UI Streamlit

![Demo UI BAKUIN Base vs Fine-tuned](images/ui_demo_side_by_side.png)
