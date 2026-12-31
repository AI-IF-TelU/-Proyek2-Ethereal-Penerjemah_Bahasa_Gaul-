# Slide Presentasi BAKUIN v2 (Revisi Final + Diversifikasi) — Kelompok Ethereal

> **Mata Kuliah:** CAK4KBB3 2026-1 · **S1 Informatika, Telkom University**  
> **Metode:** Waterfall 4 Tahap Berurutan (`A1 → A2 → A3 → A4`) + Diversifikasi Neuro-Symbolic  
> **File Presentasi:** [`video/slides_revisi.pptx`](slides_revisi.pptx) · **PDF Siap Tampil:** [`video/slides_revisi.pdf`](slides_revisi.pdf) · **Laporan Lengkap:** [`docs/laporan.pdf`](../docs/laporan.pdf)

---

## Slide 1 — Judul & Tim (`A4 · Muhammad Rafiq Abdurrasyid`)
- **BAKUIN v2:** Sistem Normalisasi & Audit Kebahasaan Indonesia Multi-Domain Berbasis **Neuro-Symbolic Local LLM** (`Qwen2.5-3B-Instruct + QLoRA + Hybrid Guardrail`)
- **Kelompok Ethereal:**
  - **A1 · Data Engineer:** Samuel Aaron (`103012580024`)
  - **A2 · ML / Fine-Tuning & Repo Admin:** Marthin M. Tambunan (`103012580055`)
  - **A3 · Deployment & Integration:** Hafiz Fajar Ramadhan (`103012430027`)
  - **A4 · Tech Writer & QA:** Muhammad Rafiq Abdurrasyid (`103012400240`)

---

## Slide 2 — Masalah Bahasa Gaul & Tantangan Baseline (`A4 · Muhammad Rafiq Abdurrasyid`)
- **Mengapa Kamus Kata & Base LLM Belum Cukup?**
  1. **Ambiguitas Lintas Domain:** `min` berarti *admin* di CS tetapi *kurang 1* (`min 1`) di gaming; `dl` berarti *dulu* vs *tenggat waktu* di kampus.
  2. **Singkatan & Reduplikasi Ekstrem:** `gw, gak, nyampe2, pdhl, sm org`.
  3. **Code-Switching Bahasa Inggris:** `dm, cashback, waiting list, lag, ping` bercampur dengan kalimat informal Indonesia.
  4. **Instruction Drift pada Base LLM:** tanpa fine-tuning, `Qwen2.5-3B-Instruct` menjawab pesan sebagai chatbot (`BLEU 9,41`, `chrF++ 40,86` pada CS).
- **Target BAKUIN v2:** Baku & Natural · Entitas 100% Utuh · Multi-Domain · Lokal (`< 1s`) + Publik (HF Spaces & REST API).

---

## Slide 3 — Diversifikasi BAKUIN v2 vs Proyek Sejenis (`A2 · Marthin M. Tambunan`)
- **Mengapa BAKUIN v2 Berbeda dari Penerjemah Bahasa Gaul Konvensional?**
  1. **Arsitektur Neuro-Symbolic Hybrid (`src/hybrid_normalizer.py`):** QLoRA LLM + Deterministic Guardrail berbasis temuan *error analysis* `E1`–`E8`.
  2. **Domain-Aware Disambiguation:** Mode `auto / customer-service / kampus / gaming / umum` untuk mengatasi bias domain (`min 1 → kurang 1`, `dospem → dosen pembimbing`).
  3. **Dual Register Control (`E5`):** Pilih `Baku Natural CS` vs `PUEBI / EYD V Ketat` (Indonesiakan istilah asing).
  4. **Audit Integritas Entitas (`E4`) & Anti-Loop (`E8`):** Verifikasi angka/URL otomatis + pemotong *repetition loop*.
  5. **Siap Produksi Helpdesk & Riset:** **Batch CSV/TXT Normalizer** + **FastAPI REST API (`/docs`)** + **Explorer 442 Test Terkunci**.
  6. **Dual Deployment (Lokal + Publik):** Ollama RTX 3050 (`< 1s`) + Hugging Face Spaces Docker SDK (`16 GB RAM CPU`).

---

## Slide 4 — Alur Kerja End-to-End & Tata Kelola Waterfall (`A1 · Samuel Aaron`)
- **Pipeline End-to-End:**
  1. `G0 · A1` **Data Prep (`v1.1-mit-clean`):** 2.359 pasang bersih, 100% MIT, 0 leakage.
  2. `G1 · A2` **QLoRA Fine-Tuning:** `Qwen2.5-3B-Instruct` 4-bit NF4 (`ckpt-200`, `val_loss 0,4879`).
  3. `G2 · A2` **Eval 442 Test & Merge `bf16`:** Terverifikasi reload nyata di Google Drive (~6,17 GB).
  4. `G3 · A3` **Export GGUF `Q4_K_M` + Ollama:** 1,797 GiB, latensi warm `0,27–0,66s` (~72 tok/s).
  5. `G4 · A4 + A2` **Diversifikasi Neuro-Symbolic, REST API, Publik HF Spaces & Laporan PDF**.
- **Kontrak Satu Prompt (`prompts/system_id.txt`):** *frozen* di semua tahap (`temperature=0`, greedy).

---

## Slide 5 — Persiapan Dataset `v1.1-mit-clean` (`A1 · Samuel Aaron`)
- **Ringkasan:** **2.359** Pasangan Bersih · **100% MIT** · **3.506** Entri Kamus Slang MIT · **0** Kebocoran Lintas Split.
- **Distribusi 4 Split (`data/processed/`):** `train` 1.727 (`73,2%`), `test_indomain` 342 (`14,5%`), `valid` 190 (`8,1%`), `test_ood` 100 (`4,2%`: 50 Kampus + 50 Gaming).
- **Audit Lisensi & Sanitasi (`src/prepare_data.py`):** 410 baris `parallel-corpus` non-MIT dieksklusi penuh; 47 PII/kontak, 31 resi/invoice, 46 mismatch angka, dan 113 identik/Inggris disaring; dedup exact + Jaccard 3-gram ≥ 0,90.
- **Visual:** `docs/images/dataset_stats.png`.

---

## Slide 6 — Fine-Tuning QLoRA `v1` vs `v2` (`A2 · Marthin M. Tambunan`)
- **Konfigurasi (Colab NVIDIA L4 · `bfloat16`):** `Qwen2.5-3B-Instruct`, 4-bit NF4, LoRA `r=16, α=32, dropout 0,05`, *assistant-only completion masking*, `max_seq_length=512` (0 truncation).
- **Seleksi Valid Terkunci (`n = 190`):**
  - **QLoRA v1 (Terpilih — 3 epoch, LR `2e-4`, `ckpt-200`):** `val_loss 0,4879`, **`chrF++ 75,85`**, `BLEU 53,42`, **`BERTScore F1 0,9196`**.
  - **QLoRA v2 (1 epoch, LR `1e-4`):** `val_loss 0,5150`, `chrF++ 75,38`, `BLEU 53,78`, `BERTScore F1 0,9158`.
- **Visual:** `docs/images/loss_v1.png` & `docs/images/loss_v2.png`.

---

## Slide 7 — Hasil Test Final (`n = 442`) & Error Analysis `E1–E8` (`A2 · Marthin M. Tambunan`)
- **Error Analysis Valid `v1` (`190/190`):** `OK=50`, `E3 Over-Formal=0`, `E5=79` (campur kode CS), `E7=73` (EYD/imbuhan `di-`), `E1=55` (slang tersisa), `E2=32`, `E4=8`, `E8=3` (*repetition loop* 12×), `E6=2` (ambiguitas).
- **Hasil Ablasi Neuro-Symbolic Hybrid (`src/eval_hybrid.py`):**
  - **In-Domain CS (`n = 342`):** `chrF++` Base `40,86` → QLoRA v1 `73,39` → **Hybrid `73,56`** (`BLEU 52,11`, `BERTScore F1 0,9041`).
  - **OOD Gabungan (`n = 100`):** `chrF++` Base `40,63` → QLoRA v1 `44,25` → **Hybrid `49,03` (+4,78 vs v1, +8,40 vs Base)**.
  - **OOD Kampus (`n = 50`):** `chrF++` `54,71` → **`59,07` (+4,36)** · **OOD Gaming (`n = 50`):** `chrF++` `33,76` → **`38,96` (+5,20)**, `BLEU` `11,62` → **`16,16`** (berbalik ungguli Base `12,26`!).
- **Visual:** `docs/images/hybrid_ablation_comparison.png`.

---

## Slide 8 — Bukti *Before → QLoRA v1 → BAKUIN Hybrid* (`A3 · Hafiz Fajar Ramadhan`)
1. **Customer Service:** `"min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org"`
   - Base: *"Maaf Pak, paket pesanan Anda belum sampai..."* (Salah peran chatbot)
   - BAKUIN: **"Admin, paket saya dari kemarin belum sampai, padahal di resi tulisannya sudah diterima oleh pihak lain."**
2. **Gaming OOD (`ood-0001` — Perbaikan Domain Shift!):** `"ayo mabar skrng, masih min 1 mau push rank nich"`
   - QLoRA v1 saja: `"...masih admin 1 mau push rank."`
   - **BAKUIN Hybrid:** **"Ayo bermain bersama sekarang, masih kurang 1 mau menaikkan peringkat."**
3. **Kampus OOD (`ood-0070`):** `"rapat hima nanti bahas proker doang atau sekalian anggarannya?"`
   - **BAKUIN Hybrid:** **"Rapat himpunan mahasiswa nanti bahas program kerja saja atau sekalian anggarannya?"**
4. **Anti-Loop `E8` (`slang-001814`):** Memotong *repetition loop* 12× menjadi 1 kalimat utuh.

---

## Slide 9 — Deployment Dual-Mode: Lokal & Publik (`A3 · Hafiz Fajar Ramadhan`)
- **Mode 1 — Deployment Publik (Hugging Face Spaces Docker SDK, 16 GB RAM CPU):**
  - Menjalankan **Streamlit 4-Tab UI** (`:7860`) + **FastAPI REST API** (`:8000`) + dukungan live `bakuin-tuned-q4_k_m.gguf` via `llama-cpp-python` (fallback transparan Mode Simbolik bila GGUF belum terpasang).
  - Paket deploy 1-perintah: `deploy/hf_space/` & `scripts/deploy_hf_space.py`.
  - Bobot `merged/` publik (Google Drive, 14/14 SHA-256 terverifikasi).
- **Mode 2 — Deployment 100% Lokal (Ollama `v0.40.22` + RTX 3050 6GB):**
  - GGUF `Q4_K_M` (`1,797 GiB`, kompresi −70% dari `6,17 GB`), latensi warm **`0,27–0,66 detik`** (`71–73 tok/s`).
- **Visual:** `docs/images/ui_demo_side_by_side.png`.

---

## Slide 10 — Fitur Produksi: Batch CS, REST API & Explorer (`A2 · Marthin M. Tambunan`)
- **Batch Normalizer (Tab 2):** Upload `.csv`/`.txt` log tiket CS → proses massal + ringkasan skor kebakuan & Entity Pass Rate → download `.csv` & audit `.json`.
- **FastAPI REST API (`src/api.py`, OpenAPI `/docs`):**
  - `GET /health` · `POST /v1/normalize` · `POST /v1/batch` · `POST /v1/audit` · `GET /v1/benchmarks`.
- **Benchmark Explorer (Tab 3):** Penelusuran interaktif 442 sampel uji terkunci (Base vs Dictionary vs QLoRA v1 vs BAKUIN Hybrid).

---

## Slide 11 — QA Testing, Dokumentasi & Keterbatasan (`A4 · Muhammad Rafiq Abdurrasyid`)
- **Pengujian Otomatis (`pytest -q`):** **`107 passed, 34 skipped, 0 failed`** — memvalidasi schema dataset, prompt *frozen*, Modelfile Ollama, export GGUF, UI Streamlit, Neuro-Symbolic Guardrail, dan seluruh endpoint FastAPI REST API.
- **Dokumentasi Lengkap di Repo:**
  - **Dokumen Laporan Proyek:** `docs/laporan.md` & `docs/laporan.pdf`
  - **Panduan Replikasi Teknis:** `docs/tutorial.md` & `docs/tutorial.pdf`
  - **Info Deployment & Evaluasi:** `docs/deployment.md`, `reports/evaluation_report.md`, `reports/hybrid_ablation.md`
- **Keterbatasan Transparan:** Bias domain latih STIF 100% CS · *unseen slang* baru · bobot model memakai *Qwen Research License* (nonkomersial).

---

## Slide 12 — Penutup & Tautan Repo Publik (`A4 · Muhammad Rafiq Abdurrasyid`)
- **BAKUIN v2 — Neuro-Symbolic Indonesian Slang-to-Formal Normalizer**
- **GitHub:** `https://github.com/AI-IF-TelU/-Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-`
- **Quickstart Lokal:** `streamlit run src/app.py` · `uvicorn src.api:app --port 8000`
- **Kelompok Ethereal:** Samuel Aaron (`A1`) · Marthin M. Tambunan (`A2`) · Hafiz Fajar Ramadhan (`A3`) · Muhammad Rafiq Abdurrasyid (`A4`).
