# Deployment

## 1. Prasyarat

- Ollama terpasang (`ollama --version`).
- Model GGUF `Q4_K_M` tersedia di `models/gguf/` (tidak di-commit ke Git):
  - `models/gguf/bakuin-tuned-q4_k_m.gguf`
  - `models/gguf/bakuin-base-q4_k_m.gguf`
- Python dependencies lokal terpasang (`streamlit`, `requests`, `pytest`, `pyyaml`, `jsonschema`).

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
| UI tidak connect | Pastikan `ollama serve` berjalan; `src/app.py` otomatis menormalkan `OLLAMA_HOST=0.0.0.0` ke `http://127.0.0.1:11434` |
| Respons lambat | Cek VRAM/RAM; gunakan Q4_K_M |
| Output kosong | Cek prompt dan log Ollama |
| Port bentrok | Jalankan Streamlit dengan `--server.port` lain |

## 7. Benchmark Lokal & Screenshot UI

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
