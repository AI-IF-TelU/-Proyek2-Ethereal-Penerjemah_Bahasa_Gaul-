# Slide Presentasi BAKUIN — Kelompok Ethereal

> **Presentasi & Demo Live:** 17 Desember 2026 · **Mata Kuliah:** CAK4KBB3 2026-1  
> **Metode:** Waterfall 4 Tahap Berurutan (`A1 → A2 → A3 → A4`)  
> **Versi PDF siap tampil (16:9):** [`video/slides.pdf`](slides.pdf)

---

## Slide 1 — Judul & Tim (Pembicara: A4 — Muhammad Rafiq Abdurrasyid)

- **Judul:** **BAKUIN: Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku Berbasis Local LLM (`Qwen2.5-3B-Instruct` + QLoRA)**
- **Kelompok Ethereal:**
  - **A1 — Data Engineer:** Samuel Aaron (`103012580024`)
  - **A2 — ML/Fine-Tuning Engineer:** Marthin M. Tambunan (`103012580055`)
  - **A3 — Deployment & Integration:** Hafiz Fajar Ramadhan (`103012430027`)
  - **A4 — Technical Writer & QA:** Muhammad Rafiq Abdurrasyid (`103012400240`)
- **Tagline:** *100% lokal via Ollama + Streamlit, bebas API cloud, respons < 1 detik.*

---

## Slide 2 — Masalah & Tujuan (Pembicara: A4 — Muhammad Rafiq Abdurrasyid)

- **Mengapa kamus kata saja tidak cukup?**
  - **Ambiguitas konteks:** `min` bisa berarti *admin* (CS) atau *minus* (`min 1` di gaming).
  - **Singkatan & reduplikasi:** `gw`, `gak`, `kemaren`, `nyampe2`, `pdhl`, `sm org`.
  - **Code-switching:** istilah Inggris di tengah kalimat (`story`, `error`, `ping`, `lag`).
  - **Instruction drift pada Base LLM:** tanpa fine-tuning, model umum sering **menjawab** pesan user alih-alih menerjemahkannya.
- **Tujuan BAKUIN:** mengubah kalimat informal/slang → bahasa Indonesia baku yang natural, mempertahankan makna & entitas (nama, angka, tautan), dan berjalan lokal di laptop.

---

## Slide 3 — Arsitektur & Alur Kerja (Pembicara: A1 — Samuel Aaron)

- **Alur End-to-End:**
  `Data Mentah (MIT)` → `prepare_data.py` → `v1.1-mit-clean (2.359)` → `QLoRA Qwen2.5-3B (Colab L4)` → `Merge bfloat16` → `GGUF Q4_K_M (llama.cpp)` → `Ollama + Streamlit Lokal`
- **Kontrak Satu Prompt (`prompts/system_id.txt`):** dipakai identik di training, evaluasi, Modelfile Ollama, dan UI Streamlit agar perbandingan *base vs tuned* adil.

---

## Slide 4 — Persiapan Dataset `v1.1-mit-clean` (Pembicara: A1 — Samuel Aaron)

![Ringkasan Dataset dan Evaluasi BAKUIN](../docs/images/dataset_stats.png)

- **Sumber & Lisensi:** 100% **`MIT`** (`STIF-Indonesia` 2.259 baris + kurasi manual tim `test_ood` 100 baris). Sumber non-MIT (`parallel-corpus`, 410 baris) dieksklusi penuh pasca-audit A2.
- **Total Bersih:** **2.359 pasangan** (`train=1.727`, `valid=190`, `test_indomain=342`, `test_ood=100`: 50 `kampus` + 50 `gaming`) + kamus **3.506 entri** (`combined_slang.json`).
- **Sanitasi & Anti-Leakage:** buang PII/alamat RT-RW, kode resi/invoice (`31` baris), inkonsistensi angka (`46` baris), dan deduplikasi Jaccard 3-gram $\ge 0{,}90$ → **0 kebocoran lintas split**.

---

## Slide 5 — Fine-Tuning QLoRA `v1` vs `v2` (Pembicara: A2 — Marthin M. Tambunan)

- **Konfigurasi Utama (`configs/qlora_qwen3b.yaml`):**
  - `Qwen/Qwen2.5-3B-Instruct`, 4-bit `nf4` + *double quant*, LoRA `r=16`, `alpha=32`, `dropout=0.05`, *assistant-only masking*, Colab NVIDIA L4 (`bfloat16`).
- **Perbandingan Kandidat (`valid`, n = 190):**
  - **QLoRA `v1` (`checkpoint-200`, lr `2e-4`, 3 epoch):** `val_loss` turun `1,7123 → 0,4879`, **`chrF++ 75,85`**, `BLEU 53,42`, `BERTScore F1 0,9196` → **Terpilih & dikunci**.
  - **QLoRA `v2` (`1 epoch`, lr `1e-4`):** `val_loss 0,5150`, `chrF++ 75,38`, `BLEU 53,78` (sedikit *underfit*).
- **Kurva Loss v1 & v2:**

![Kurva Loss v1](../docs/images/loss_v1.png)
![Kurva Loss v2](../docs/images/loss_v2.png)

---

## Slide 6 — Hasil Evaluasi Test Final & Error Analysis (Pembicara: A2 — Marthin M. Tambunan)

- **Test Terkunci (`n = 442`, `reports/evaluation_report.md`):**

| Split | n | Dictionary `chrF++` | Base Qwen 3B `chrF++` | Tuned v1 `chrF++` | Tuned v1 `BLEU` | Tuned v1 `BERTScore F1` |
|---|---:|---:|---:|---:|---:|---:|
| `test_indomain` (`CS`) | 342 | 64,46 | 40,86 | **73,39** *(+32,52 vs Base)* | **51,29** | **0,9041** |
| `test_ood` (`kampus` + `gaming`) | 100 | 39,45 | 40,63 | **44,25** *(+3,63 vs Base)* | **19,89** | **0,8225** |

- **Breakdown OOD:** `kampus` (`54,71` vs Base `48,25`), `gaming` (`33,76` vs Base `32,77`).
- **Error Analysis `valid` (`190/190`, 1 penilai):** `OK=50`, `E5=79` (istilah CS seperti `dm`/`login`/`cashback` yang memang dipertahankan data STIF), `E7=73`, `E1=55`, `E2=32`, `E4=8`, `E8=3`, `E6=2`, `E3=0`.

---

## Slide 7 — Deployment Lokal: GGUF, Ollama & UI Streamlit (Pembicara: A3 — Hafiz Fajar Ramadhan)

![Demo UI Streamlit Side-by-Side](../docs/images/ui_demo_side_by_side.png)

- **Konversi & Kuantisasi (`llama.cpp`):** model `merged` (`bfloat16`) dikonversi ke **`Q4_K_M`** (`1,797 GiB` untuk `bakuin-tuned` dan `bakuin-base`), terverifikasi SHA-256 (`docs/deployment.md`).
- **Ollama + Streamlit (`src/app.py`):** perbandingan *side-by-side*, contoh cepat lintas domain, *word-level diff* (`difflib`), metrik latensi & kecepatan token, serta normalisasi `OLLAMA_HOST`.
- **Benchmark RTX 3050 6GB (`Ollama v0.40.22`):** inferensi *warm* `bakuin-tuned` **`0,27–0,66` detik** (`71,3–73,3 tok/s`), 100% lokal tanpa internet.

---

## Slide 8 — Bukti *Before / After* & Skenario Demo Live (Pembicara: A3 — Hafiz Fajar Ramadhan)

- **Perbandingan Nyata (`reports/eval_predictions.csv` & UI Demo):**
  1. **Customer Service:** `min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org`
     - **Base:** *"Maaf Pak, paket pesanan Anda belum sampai..."* (salah peran menjadi CS)
     - **Tuned:** *"Admin, paket saya dari kemarin belum sampai, padahal di resi tulisannya sudah diterima oleh pihak lain."*
  2. **Gaming (OOD):** `sinyal di kosan lagi lag parah nih, ping gw merah mulu wak`
     - **Base:** *"...Sinyal GPS kamu mati total, ya?"* (halusinasi GPS)
     - **Tuned:** *"Sinyal di kosan lagi lambat parah. Ping saya merah terus."*
  3. **Kegagalan Terkontrol (Jujur):** `ood-0001` (`masih min 1 mau push rank`) → `min` diterjemahkan jadi `admin` karena bias domain latih CS.

---

## Slide 9 — QA, Dokumentasi & Kolaborasi Tim (Pembicara: A4 — Muhammad Rafiq Abdurrasyid)

- **Quality Assurance:** `pytest -q` lulus (`97 passed, 35 skipped` lokal tanpa stack GPU), kontrak schema & checksum dataset/prompt tervalidasi.
- **Dokumentasi Replikasi:** [`docs/tutorial.md`](../docs/tutorial.md) & [`docs/tutorial.pdf`](../docs/tutorial.pdf) lengkap dari *fresh clone*, diagram, kurva loss, tabel *before/after*, dan troubleshooting.
- **Human Evaluation (`T-008`):** lembar 40 sampel *stratified* (20 CS, 10 kampus, 10 gaming) siap di [`reports/human_eval.csv`](../reports/human_eval.csv) untuk penilaian 2 orang skala 1–5.
- **Jejak Kolaborasi Waterfall:** seluruh handoff `G0`–`G3` berstatus `PASS`, progres tercatat di `docs/PROGRESS.md` & log prompting `docs/prompt_logs/`.

---

## Slide 10 — Keterbatasan & Rencana Finalisasi 18–24 Des (Pembicara: A4 — Muhammad Rafiq Abdurrasyid)

- **Keterbatasan Model:**
  - Data latih 100% domain CS → *domain shift* muncul pada istilah OOD (`gaming`).
  - *Unseen slang* (`dospem`, `tb tb`, `ngeblink`) cenderung dipertahankan apa adanya.
  - Bobot `Qwen2.5-3B-Instruct` tunduk pada *Qwen Research License* (riset nonkomersial).
- **Rencana Sebelum Commit Final (24 Desember 2026):**
  1. Melengkapi penilaian 2 penilai pada `reports/human_eval.csv` + rekap *agreement*.
  2. Menambahkan tangkapan layar Ollama CLI ke `docs/images/`.
  3. Merekam video demo 5–8 menit & menautkan URL di `video/link.md`, lalu menutup **Gate G4 `PASS`**.
