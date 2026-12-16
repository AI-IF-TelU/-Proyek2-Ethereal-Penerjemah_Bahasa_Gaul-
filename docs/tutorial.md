# Tutorial Lengkap BAKUIN — Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku

> **Kelompok Ethereal (CAK4KBB3 2026-1):**
> - **A1 — Data Engineer:** Samuel Aaron (`103012580024`)
> - **A2 — ML Engineer:** Marthin M. Tambunan (`103012580055`)
> - **A3 — Deployment:** Hafiz Fajar Ramadhan (`103012430027`)
> - **A4 — Technical Writer & QA:** Muhammad Rafiq Abdurrasyid (`103012400240`)

Panduan ini ditulis supaya siapa pun — bahkan dari *fresh clone* — bisa memahami arsitektur, mereplikasi proses pembersihan dataset, melatih ulang QLoRA **Qwen2.5-3B-Instruct**, mengevaluasi hasilnya, mengekspor ke **GGUF `Q4_K_M`**, sampai menjalankan demo **100% lokal** lewat **Ollama + Streamlit**.

![Ringkasan Dataset dan Skor Evaluasi BAKUIN](images/dataset_stats.png)

---

## 1. Latar Belakang & Tujuan

Bahasa gaul Indonesia di media sosial dan chat punya banyak tantangan yang tidak cukup diselesaikan dengan *find-and-replace* kamus kata:

- **Ambiguitas konteks:** kata `min` bisa berarti *admin* di chat layanan pelanggan, atau *kurang/minus* (`min 1`) di chat *gaming*.
- **Singkatan & variasi ejaan:** `gw/gue`, `gak/gk/ga`, `kemaren`, `nyampe2`, `pdhl`, `sm org`.
- **Campur kode** (*code-switching*): istilah Inggris yang sering diselipkan di tengah kalimat (`story`, `error`, `ping`, `lag`).
- **Drift pada model base:** tanpa *fine-tuning*, model instruksi umum sering **menjawab** pesan user alih-alih **menerjemahkannya** ke bahasa baku.

**Tujuan BAKUIN:** menghasilkan penerjemah lokal kalimat informal/slang → bahasa Indonesia baku yang natural, mempertahankan makna dan entitas (nama, tempat, angka, tautan), sekaligus berjalan ringan di laptop/PC tanpa API cloud.

---

## 2. Arsitektur Sistem

Pipeline BAKUIN dibagi menjadi dua jalur utama: **jalur training & evaluasi di Google Colab** (GPU T4/L4) dan **jalur inferensi 100% lokal** via Ollama + Streamlit.

```mermaid
flowchart LR
    A["Data Mentah<br/>STIF & Lexicon (MIT)"] --> B["src/prepare_data.py<br/>Cleaning, Dedup, Split"]
    B --> C["data/processed/<br/>v1.1-mit-clean (2.359)"]
    C --> D["src/train_qlora.py<br/>QLoRA Qwen2.5-3B (Colab L4)"]
    D --> E["models/adapter/<br/>Checkpoint-200 (v1)"]
    E --> F["src/evaluate.py & finalize_model.py<br/>Eval Valid/Test + Merge bfloat16"]
    F --> G["src/export_gguf.py / llama.cpp<br/>Kuantisasi GGUF Q4_K_M"]
    G --> H["Ollama Lokal<br/>bakuin-base & bakuin-tuned"]
    H --> I["src/app.py (Streamlit)<br/>Side-by-side + Word Diff + Latency"]
```

Kenapa pilihan arsitekturnya seperti ini?
1. **`Qwen/Qwen2.5-3B-Instruct` + QLoRA 4-bit (`NF4`):** cukup ringan untuk dilatih di Colab T4/L4 dan diekspor ke ukuran `~1,8 GiB` (`Q4_K_M`) agar muat di GPU laptop 6 GB VRAM (seperti RTX 3050 6GB).
2. **Satu system prompt** (`prompts/system_id.txt`): dipakai identik di training, evaluasi, Modelfile Ollama, dan UI agar perbandingan *base vs tuned* adil.
3. **Word-level diff di Python (`difflib`):** bukan meminta LLM menjelaskan perubahannya, supaya output model tetap bersih hanya kalimat terjemahan baku.

---

## 3. Prasyarat Sistem

| Komponen | Untuk Replikasi Demo Lokal (Ollama + UI) | Untuk Training & Evaluasi Penuh (Colab / GPU) |
|---|---|---|
| **OS** | Windows 10/11, macOS, atau Linux/WSL | Linux / Google Colab (`CUDA`) |
| **Python** | Python `3.10+` (teruji di Python `3.13` & `3.14`) | Python `3.11+` (`3.13.18` di Colab L4) |
| **GPU / RAM** | RAM 8–12 GB (GPU VRAM 6 GB untuk inferensi cepat `< 1s`) | GPU NVIDIA VRAM ≥ 16 GB (Colab T4 / L4 `24 GB`) |
| **Runtime** | [Ollama](https://ollama.com/) (`v0.40+`) | PyTorch + `transformers`, `peft`, `trl`, `bitsandbytes` |

Cek lingkungan di terminal sebelum mulai:

```bash
python3 --version
ollama --version
nvidia-smi   # opsional jika memakai GPU NVIDIA
```

---

## 4. Instalasi dari *Fresh Clone*

### Langkah 1 — Clone repositori dan buat virtual environment

```bash
git clone https://github.com/AI-IF-TelU/-Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-.git
cd -Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-
python3 -m venv .venv
```

Aktifkan `.venv`:

```bash
# macOS / Linux / WSL
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

### Langkah 2 — Pasang dependensi

- **Untuk menjalankan test, baseline kamus, dan UI demo lokal (ringan, tanpa PyTorch/CUDA):**

```bash
pip install pytest PyYAML==6.0.3 jsonschema requests streamlit pandas
```

- **Untuk training/evaluasi penuh (GPU / Google Colab):**

```bash
pip install -r requirements.txt
```

### Langkah 3 — Verifikasi suite test (`make check`)

```bash
python -m pytest -q
```

**Expected output (lingkungan lokal tanpa GPU/ML stack):**

```text
........................................ss...........sssssssssssssssssss [ 54%]
....sssss...................................sssssss.......ss             [100%]
97 passed, 35 skipped in 4.65s
```

*(Sebanyak 35 tes bertanda `skipped` adalah tes opsional yang memerlukan `torch`, `transformers`, `peft`, `tokenizers`, dan `sacrebleu`. Di lingkungan GPU/training penuh, seluruh tes berjalan tanpa skip).*

---

## 5. Dataset & Preprocessing (`v1.1-mit-clean`)

Dataset final yang sudah bersih dan *frozen* tersedia langsung di `data/processed/` sehingga kamu tidak wajib mengunduh ulang data mentah untuk melatih atau menguji model.

### Ringkasan Split & Lisensi

| Split | Jumlah | Domain | Sumber & Lisensi | Rata-rata Kata (`in`/`out`) |
|---|---:|---|---|---:|
| `train` | 1.727 | `customer-service` | STIF-Indonesia (`MIT`) | 12,7 / 12,5 |
| `valid` | 190 | `customer-service` | STIF-Indonesia (`MIT`) | 12,3 / 12,2 |
| `test_indomain` | 342 | `customer-service` | STIF-Indonesia (`MIT`) | 13,0 / 12,9 |
| `test_ood` | 100 | `kampus` (50), `gaming` (50) | Kurasi Tim A1 + A2 (`MIT`) | 10,8 / 12,4 |
| **Total** | **2.359** | **3 domain** | **100% `MIT`** | **12,6 / 12,5** |

### Menjalankan ulang skrip persiapan data

Jika kamu baru saja *fresh clone* tanpa mengunduh `data/raw/`:

```bash
python src/prepare_data.py --dry-run
```

**Expected output (tanpa `data/raw/`):**

```text
version   : v1.1-mit-clean
raw       : data/raw
interim   : data/interim
processed : data/processed
Sumber MIT wajib belum tersedia:
  - data/raw/stif
  - data/raw/lexicon
Lihat data/SOURCES.md dan unduh data terlebih dahulu.
```

Untuk mereplikasi `prepare_data.py` dari awal, unduh sumber MIT sesuai [`data/SOURCES.md`](../data/SOURCES.md) ke `data/raw/`, lalu jalankan `python src/prepare_data.py`. Skrip ini otomatis membuang PII (email, telepon, alamat RT/RW), kode resi/invoice, inkonsistensi angka, baris berbahasa Inggris penuh, serta melakukan deduplikasi *exact* & *near-duplicate* (Jaccard 3-gram $\ge 0{,}90$) dengan **0 kebocoran lintas split**. Kamus slang gabungan (`data/lexicon/combined_slang.json`) berisi **3.506** entri unik berlisensi MIT.

---

## 6. Menjalankan Baseline Kamus

Sebelum menyentuh LLM, kita bisa menguji baseline non-LLM (*dictionary longest-match*) secara instan tanpa GPU:

```bash
python src/baseline_dictionary.py --lexicon data/lexicon/combined_slang.json --text "gw gak ngerti maksud lo"
```

**Expected output:**

```text
saya tidak mengerti maksud kamu
```

Untuk menjalankan baseline kamus pada seluruh split `valid` (`190` kalimat):

```bash
python src/run_baselines.py --config configs/qlora_qwen3b.yaml --method dictionary
```

Baseline kamus cocok untuk kata slang tunggal, tetapi sering lemah pada struktur kalimat, partikel, dan ambiguitas konteks (`chrF++ 64,46` di `test_indomain` dan turun ke `39,45` di `test_ood`).

---

## 7. Fine-Tuning QLoRA (`Qwen2.5-3B-Instruct`)

### Langkah 1 — Preflight dry-run di lokal

Cek validitas konfigurasi, checksum dataset *frozen*, dan *system prompt* tanpa memuat bobot model:

```bash
python src/train_qlora.py --config configs/qlora_qwen3b.yaml --dry-run
```

**Expected output:**

```text
Dry-run OK: 1727 train, 190 valid; dataset v1.1-mit-clean.
{
  "files": {
    "train": {
      "path": "data/processed/train.jsonl",
      "sha256": "262d4d5758682d6fc2ee2756449d5222be7211fe83a0419eefcf0bbccc5386ec"
    },
    "valid": {
      "path": "data/processed/valid.jsonl",
      "sha256": "222c5052ab68910c06b4ba754908a3a98d784d724d86eee8b51ad06a09f3faca"
    }
  },
  "system_prompt": {
    "path": "prompts/system_id.txt",
    "sha256": "9f69045755a98f0c3e51bafef858bcaf705a3a521e182ac5cec59c7136c447c2"
  }
}
No model loaded. Token lengths, CUDA, and training dependencies are checked when training starts.
```

### Langkah 2 — Menjalankan training di Google Colab

Karena training QLoRA membutuhkan GPU CUDA (`bfloat16` di L4/A100 atau `float16` di T4):

1. Buka [`notebooks/01_colab_finetune_and_export.ipynb`](../notebooks/01_colab_finetune_and_export.ipynb) di Google Colab (lihat panduan pengemasan ZIP di [`notebooks/README.md`](../notebooks/README.md)).
2. Jalankan sel secara berurutan (mount Google Drive, instal dependensi `configs/requirements-training.txt`, jalankan baseline dan `src/train_qlora.py --config configs/qlora_qwen3b.yaml`).

### Konfigurasi & Hasil Kurva Loss Aktual (`v1` vs `v2`)

Hyperparameter utama pada [`configs/qlora_qwen3b.yaml`](../configs/qlora_qwen3b.yaml):

- **Model base:** `Qwen/Qwen2.5-3B-Instruct` (revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`)
- **Kuantisasi:** 4-bit `nf4`, *double quantization*, `bnb_4bit_compute_dtype: auto` (`bfloat16` di NVIDIA L4)
- **LoRA:** `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, target semua proyeksi linear (`q, k, v, o, gate, up, down`)
- **Training v1:** `lr=2e-4`, `3 epoch` (`648` langkah), effective batch `8` (`1 × 8` gradient accumulation), `max_seq_length=512`, *assistant-only completion masking*

| Eksperimen | Runtime | Langkah Terbaik | Val Loss Awal | Val Loss Terbaik | Catatan |
|---|---|---|---:|---:|---|
| **QLoRA v1 (Terpilih)** | Colab NVIDIA L4 (`bfloat16`) | `checkpoint-200` (epoch 0,93) | 1,7123 | **0,4879** | Setelah step 200 terjadi *overfitting* (naik ke `0,5696` di step 648); checkpoint-200 dimuat ulang |
| **QLoRA v2 (Pembanding)** | Colab NVIDIA L4 (`bfloat16`) | `1 epoch` (`LR 1e-4`) | 1,7123 | 0,5150 | Sedikit *underfit* dibanding `v1` (`valid chrF++ 75,38` vs `75,85`) |

![Kurva Training dan Validation Loss QLoRA v1](images/loss_v1.png)

![Kurva Training dan Validation Loss QLoRA v2](images/loss_v2.png)

---

## 8. Evaluasi & Error Analysis

Evaluasi dijalankan lewat [`notebooks/02_colab_evaluate_and_merge.ipynb`](../notebooks/02_colab_evaluate_and_merge.ipynb) dan [`src/evaluate.py`](../src/evaluate.py) memakai *zero-shot greedy decoding* (`do_sample=False`, `max_new_tokens=128`).

### Hasil Test Final Terkunci (`n = 442`, [`reports/evaluation_report.md`](../reports/evaluation_report.md))

| Split | n | Metode | BLEU | chrF++ *(Utama)* | BERTScore F1 | Exact Match |
|---|---:|---|---:|---:|---:|---:|
| `test_indomain` (`customer-service`) | 342 | Dictionary | 34,94 | 64,46 | 0,8354 | 0,0000 |
| `test_indomain` (`customer-service`) | 342 | Base Qwen 3B | 9,41 | 40,86 | 0,7788 | 0,0000 |
| `test_indomain` (`customer-service`) | 342 | **Tuned v1** | **51,29** | **73,39** | **0,9041** | **0,0556** |
| `test_ood` (`kampus` + `gaming`) | 100 | Dictionary | 14,68 | 39,45 | 0,7578 | 0,0000 |
| `test_ood` (`kampus` + `gaming`) | 100 | Base Qwen 3B | 16,00 | 40,63 | 0,7996 | 0,0000 |
| `test_ood` (`kampus` + `gaming`) | 100 | **Tuned v1** | **19,89** | **44,25** | **0,8225** | 0,0000 |

- **Pecahan domain OOD:** pada `kampus` (`n=50`), Tuned v1 mencapai `chrF++ 54,71` (vs Base `48,25`); pada `gaming` (`n=50`), Tuned v1 mencapai `chrF++ 33,76` (vs Base `32,77`).
- **Error analysis `valid` (`n=190`, 1 penilai):** `OK=50`, `E5=79` (istilah CS Inggris seperti `dm`/`login`/`cashback` yang memang dipertahankan data STIF), `E7=73` (ejaan/imbuhan `di-`), `E1=55`, `E2=32`, `E4=8`, `E8=3`, `E6=2`, `E3=0`.

---

## 9. Merge & Export GGUF (`Q4_K_M`)

Setelah `v1` dikunci, adapter digabungkan ke base `Qwen/Qwen2.5-3B-Instruct` tanpa kuantisasi (`bfloat16`), lalu dikonversi ke GGUF `Q4_K_M` memakai **`llama.cpp`** (`commit 08c00f2becc85024ef5cb4d705e402bf9a65b0a0`) melalui [`notebooks/03_colab_export_gguf.ipynb`](../notebooks/03_colab_export_gguf.ipynb) dan [`src/export_gguf.py`](../src/export_gguf.py).

Letakkan kedua berkas `.gguf` (unduh dari Drive tim atau hasil notebook export) ke `models/gguf/`, lalu verifikasi checksum:

```bash
python src/export_gguf.py --inspect-gguf
```

**Artefak GGUF terverifikasi (lihat [`docs/deployment.md`](deployment.md)):**

- `models/gguf/bakuin-tuned-q4_k_m.gguf` — `1,797 GiB` (`1.929.910.976` B), SHA-256 `e96ef223010dc869acb7771be128d9559c80b702845eebd538adda08957ef881`
- `models/gguf/bakuin-base-q4_k_m.gguf` — `1,797 GiB` (`1.929.911.584` B), SHA-256 `c02a16458331f762cd7ebbe03aa3945d026f131d66d56aa09c545ae0dcd9a3c4`

*(Catatan lisensi: bobot model mengikuti **Qwen Research License Agreement** untuk riset/evaluasi nonkomersial; `LICENSE` & `NOTICE` disertakan di folder model).*

---

## 10. Deployment Lokal (Ollama + Streamlit)

### Langkah 1 — Import kedua model ke Ollama

Pastikan `ollama serve` berjalan (atau aplikasi Ollama aktif), lalu jalankan dari root repo:

```bash
ollama create bakuin-base -f demo/Modelfile.base
ollama create bakuin-tuned -f demo/Modelfile.tuned
ollama list
```

### Langkah 2 — Uji lewat Ollama CLI

```bash
ollama run bakuin-tuned "gw tadi gak sengaja liat story lo"
```

**Expected output (terverifikasi pada T-007):**

```text
Saya tadi tidak sengaja melihat cerita kamu.
```

### Langkah 3 — Jalankan UI Streamlit

```bash
streamlit run src/app.py
```

Buka browser di `http://localhost:8501`.

![Demo UI Streamlit Side-by-Side Base vs Fine-tuned](images/ui_demo_side_by_side.png)

### Benchmark Latensi Lokal (RTX 3050 6GB, `Ollama v0.40.22`)

| Model | Panjang Input | Latensi (Warm) | Token Output | Kecepatan |
|---|---|---:|---:|---:|
| `bakuin-tuned` | Pendek (7 kata) | **0,27 detik** | 15 token | 73,3 tok/s |
| `bakuin-tuned` | Sedang (15 kata) | **0,50 detik** | 32 token | 72,1 tok/s |
| `bakuin-tuned` | Panjang (25 kata) | **0,66 detik** | 44 token | 71,3 tok/s |
| `bakuin-base` | Panjang (25 kata) | 1,12 detik | 76 token | 70,2 tok/s |

---

## 11. Bukti *Before / After* Nyata

Tabel berikut diambil langsung dari [`reports/eval_predictions.csv`](../reports/eval_predictions.csv) dan [`reports/evaluation_report.md`](../reports/evaluation_report.md) menggunakan prompt dan decoding yang sama:

| ID (Domain) | Input Informal | Base Qwen 3B *(Before)* | Fine-tuned BAKUIN v1 *(After)* |
|---|---|---|---|
| `slang-001968` (`CS`) | `ada apa denganmu. 3 g loh itu` | `Ada apa? Kamu bilang ada tiga orang. Apa itu membuatmu tidak nyaman?` *(halusinasi)* | `Ada apa denganmu? 3 g itu.` |
| `slang-001975` (`CS`) | `jarang nih dipanggil ganteng wkwk sudah cek dm ya min, thx` | `Menghadapi panggilan seperti itu sering terjadi, kan? Cek pesan Anda, ya. Terima kasih sudah menghargai.` | `Jarang dipanggil ganteng hahaha. Sudah cek dm admin. Terima kasih.` |
| `ood-0005` (`gaming`) | `sinyal di kosan lagi lag parah nih, ping gw merah mulu wak` | `Sinyal di kosan lagi, jadi masalahnya parah. Sinyal GPS kamu mati total, ya?` *(halusinasi GPS)* | `Sinyal di kosan lagi lambat parah. Ping saya merah terus.` |
| `ood-0028` (`kampus`) | `kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap` | Memberi penjelasan chatbot panjang & menafsirkan `dospem` sebagai *"dosen pemula"* | `Kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap.` *(patuh tugas penerjemahan)* |
| UI Demo (`CS`) | `min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org` | Menjawab layaknya petugas CS (*"Maaf Pak, paket pesanan Anda belum sampai..."*) | `Admin, paket saya dari kemarin belum sampai, padahal di resi tulisannya sudah diterima oleh pihak lain.` |

---

## 12. Troubleshooting

| Gejala | Penyebab Umum | Solusi |
|---|---|---|
| `prepare_data.py --dry-run` keluar dengan pesan `Sumber MIT wajib belum tersedia` | Folder `data/raw/` tidak di-commit ke Git | Normal pada *fresh clone*. Untuk training/demo, langsung gunakan `data/processed/`. Jika ingin proses ulang dari raw, unduh sumber sesuai `data/SOURCES.md` |
| `CUDA out of memory` saat training | `max_seq_length` / batch terlalu besar di GPU 8–12 GB | Pastikan `per_device_train_batch_size: 1`, `gradient_checkpointing: true`, atau turunkan `max_seq_length` ke `256` di `configs/qlora_qwen3b.yaml` |
| `val_loss` naik setelah step 200 | Model mulai *overfit* ke distribusi data latih | Gunakan `load_best_model_at_end: true` (di BAKUIN, `checkpoint-200` otomatis dipilih sebagai adapter terbaik) |
| `ollama create` gagal menemukan file `.gguf` | Path `FROM` di `Modelfile` salah relatif terhadap lokasi file | Pastikan GGUF ada di `models/gguf/bakuin-*-q4_k_m.gguf` dan jalankan `ollama create ... -f demo/Modelfile.*` dari root repo (Modelfile memakai `../models/gguf/...`) |
| Output Ollama mengulang/berhenti terlalu lama | `stop` token ChatML atau newline template keliru | Gunakan `demo/Modelfile.tuned` resmi (`PARAMETER stop "<\|im_end\|>"`, pemisah `<\|im_end\|>\n<\|im_start\|>`, `num_predict 128`) |
| UI Streamlit gagal terhubung ke Ollama | Daemon `ollama serve` belum jalan atau `OLLAMA_HOST=0.0.0.0` | Jalankan `ollama serve`; `src/app.py` otomatis menormalkan `0.0.0.0` ke `http://127.0.0.1:11434` |
| Cold-load pertama terasa lambat (~5–8 detik) | Ollama memuat ulang bobot `1,9 GB` ke VRAM saat berganti model | Normal pada inferensi pertama; inferensi *warm* berikutnya berjalan di bawah `1 detik` |
| `pytest` gagal di Windows karena `make` tidak ada | `make` tidak terpasang secara default di Windows | Gunakan `.venv\Scripts\python -m pytest -q` atau `.\scripts\run.ps1 check` |

---

## 13. Keterbatasan & Etika

1. **Bias domain training:** `100%` data latih berasal dari domain *customer-service* (STIF MIT), sehingga singkatan lintas domain bisa mengalami *domain shift* (contoh di `test_ood` gaming: `min 1` pada `ood-0001` diterjemahkan menjadi `admin 1`).
2. **Slang baru** (*unseen slang*): istilah baru seperti `dospem`, `tb tb`, `ngeblink` yang tidak ada di data latih cenderung dibiarkan apa adanya.
3. **Bukan pengganti editor profesional & dokumen resmi:** tidak ditujukan untuk dokumen hukum, medis, atau terjemahan bahasa daerah penuh.
4. **Privasi & lisensi:** data pribadi telah disanitasi di `v1.1-mit-clean`, dataset berlisensi `MIT`, sedangkan bobot model mengikuti **Qwen Research License** (nonkomersial).

---

## 14. Referensi & Lampiran

### Referensi
- **STIF-Indonesia (MIT):** <https://github.com/haryoa/stif-indonesia>
- **IndoCollex (MIT):** <https://github.com/haryoa/indo-collex>
- **NLP Bahasa Resources (MIT):** <https://github.com/louisowen6/NLP_bahasa_resources>
- **Model Base:** [`Qwen/Qwen2.5-3B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) (`aa8e72537993ba99e69dfaafa59ed015b17504d1`)
- **Runtime & UI:** [Ollama](https://ollama.com/), [llama.cpp](https://github.com/ggml-org/llama.cpp), [Streamlit](https://streamlit.io/)

### Lampiran: System Prompt Resmi (`prompts/system_id.txt`)

```text
Anda adalah penerjemah bahasa Indonesia informal ke bahasa Indonesia baku.

Aturan:
1. Pertahankan makna asli.
2. Jangan menambah informasi yang tidak ada.
3. Pertahankan nama orang, tempat, produk, angka, dan tautan.
4. Gunakan bahasa Indonesia baku yang natural, bukan gaya surat resmi yang berlebihan.
5. Jangan mempertahankan kata slang jika ada padanan baku yang wajar.
6. Jika ada istilah yang tidak jelas, pilih makna yang paling masuk akal berdasarkan konteks.
```
