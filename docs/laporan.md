# LAPORAN PROYEK 2 — BAKUIN v2

## Sistem Normalisasi & Audit Kebahasaan Indonesia Multi-Domain Berbasis Neuro-Symbolic Local LLM

| Informasi Proyek | Keterangan |
|---|---|
| **Nama Sistem** | **BAKUIN v2** (*Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku + Neuro-Symbolic Guardrail*) |
| **Mata Kuliah** | CAK4KBB3 — Kecerdasan Buatan (Proyek 2, Semester 2026-1) |
| **Program Studi** | S1 Informatika, Telkom University |
| **Kelompok** | **Ethereal** |
| **Repositori GitHub** | <https://github.com/AI-IF-TelU/-Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-> |
| **Info Deployment** | Lokal 100% Offline (Ollama GGUF `Q4_K_M` + Streamlit 4-Tab + FastAPI REST API) · Paket Docker siap-deploy (`deploy/hf_space/`) · Bobot Model Merged (Google Drive Publik): <https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing> |
| **Model & Kuantisasi** | `Qwen/Qwen2.5-3B-Instruct` + QLoRA 4-bit NF4 → GGUF `Q4_K_M` (`1,797 GiB`) |
| **Dataset** | `v1.1-mit-clean` (`2.359` pasang kalimat, **100% MIT**, `0` kebocoran lintas split) |
| **Tanggal Finalisasi** | 31 Desember 2026 |

### Tim Pengembang — Kelompok Ethereal

| Kode | Peran | Nama Lengkap | NIM | Fokus Kontribusi |
|---|---|---|---|---|
| **A1** | Data Engineer & Prep Specialist | Samuel Aaron | `103012580024` | Audit lisensi, pipeline pembersihan `v1.1-mit-clean`, anotasi OOD, review valid 190/190 |
| **A2** | ML / Fine-Tuning Engineer & Repo Admin | Marthin M. Tambunan | `103012580055` | QLoRA v1 & v2, evaluasi otomatis, merge `bfloat16`, diversifikasi Neuro-Symbolic Guardrail, REST API & paket deployment publik |
| **A3** | Deployment & Integration Specialist | Hafiz Fajar Ramadhan | `103012430027` | Konversi GGUF `Q4_K_M` (`llama.cpp`), Modelfile Ollama, UI Streamlit awal, benchmark RTX 3050 6GB |
| **A4** | Technical Writer & QA Engineer | Muhammad Rafiq Abdurrasyid | `103012400240` | Tutorial replikasi (`docs/tutorial.pdf`), template *human evaluation*, aset visual, slide presentasi |

---

## Ringkasan Eksekutif

**BAKUIN v2** adalah sistem normalisasi dan audit kebahasaan bahasa Indonesia informal/slang ke bahasa Indonesia baku berbasis **Local LLM Neuro-Symbolic**. Proyek ini melatih model **Qwen2.5-3B-Instruct** menggunakan **QLoRA 4-bit** pada dataset berlisensi **100% MIT** (`v1.1-mit-clean`, 2.359 pasangan kalimat) dan mengekspornya ke format **GGUF `Q4_K_M` (1,797 GiB)** untuk inferensi lokal berlatensi rendah (**0,27–0,66 detik**, ~72 tok/s pada RTX 3050 6GB) sekaligus deployment web publik via **Hugging Face Spaces Docker SDK** dan **FastAPI REST API**.

Sebagai **diversifikasi utama** dibandingkan proyek penerjemah bahasa gaul konvensional (yang umumnya hanya menyediakan terjemahan tunggal 1-kalimat tanpa mitigasi error), BAKUIN v2 memperkenalkan **Neuro-Symbolic Hybrid Guardrail** (`src/hybrid_normalizer.py`) yang dibangun langsung dari temuan *error analysis* nyata (`E1`–`E8` pada 190 sampel validasi). Evaluasi ablasi deterministik di atas 442 sampel uji terkunci membuktikan peningkatan nyata pada seluruh split tanpa *retraining* ulang:

- **In-Domain Customer Service (`n = 342`):** `chrF++` **73,56** (QLoRA v1 `73,39` vs Base `40,86` vs Kamus `64,46`), `BLEU` **52,11** (vs Base `9,41`), `BERTScore F1` QLoRA v1 **0,9041**, *Entity Preservation* **100,0%**.
- **Out-of-Domain Gabungan (`n = 100`, Kampus & Gaming):** `chrF++` melonjak dari `44,25` (QLoRA v1) menjadi **49,03 (+4,78)** dan mengungguli Base Qwen 3B (`40,63`) sebesar **+8,40 chrF++**; `BLEU` meningkat dari `19,89` menjadi **24,34 (+4,45)**.
- **Domain Gaming OOD (`n = 50`):** Mengatasi bias domain latih CS (`min 1` → `kurang 1`, bukan `admin 1`); `chrF++` naik **33,76 → 38,96 (+5,20)** dan `BLEU` naik **11,62 → 16,16 (+4,54)** sehingga berbalik mengungguli Base Qwen 3B (`12,26`).
- **Mitigasi Halusinasi `E8`:** Memotong 100% insiden *repetition loop* 12× (`slang-001814`) secara deterministik.

---

## Bab 1 — Pendahuluan & Strategi Diversifikasi

### 1.1 Latar Belakang dan Rumusan Masalah

Komunikasi digital berbahasa Indonesia di layanan pelanggan (*customer service*), lingkungan kampus, dan komunitas *gaming* didominasi singkatan ekstrem (`gw, gak, pdhl, nyampe2`), ambiguitas lintas domain (`min` berarti *admin* di CS tetapi *kurang* di gaming; `dl` berarti *dulu* di chat umum tetapi *tenggat waktu / deadline* di kampus), serta campur kode (*code-switching*) bahasa Inggris (`dm, cashback, lag, ping, waiting list`).

Pengujian baseline menunjukkan dua masalah mendasar pada pendekatan konvensional:
1. **Kamus kata (*longest-match*)** gagal menangkap konteks kalimat, tata bahasa, dan polisemi lintas domain (`chrF++ 39,45` di OOD).
2. **Base LLM (`Qwen2.5-3B-Instruct`) tanpa fine-tuning** mengalami *instruction drift* — sering membalas pesan pengguna seolah-olah chatbot CS atau berhalusinasi alih-alih menerjemahkannya (`BLEU 9,41` dan `chrF++ 40,86` pada `test_indomain`).

### 1.2 Diversifikasi BAKUIN v2 vs Proyek Penerjemah Bahasa Gaul Sejenis

Karena topik normalisasi bahasa gaul Indonesia dikerjakan oleh beberapa kelompok serupa, Kelompok Ethereal melakukan **diversifikasi arsitektural, fungsional, dan operasional** agar BAKUIN v2 bukan sekadar antarmuka *1-to-1 single-sentence translator*, melainkan **platform normalisasi & audit kebahasaan multi-domain siap integrasi**:

| Dimensi Pembeda | Penerjemah Bahasa Gaul Konvensional | **BAKUIN v2 (Kelompok Ethereal)** |
|---|---|---|
| **Arsitektur Inferensi** | Pure LLM (rawan bias domain & halusinasi pengulangan) | **Neuro-Symbolic Hybrid:** Fine-tuned `Qwen2.5-3B` QLoRA + Deterministic Guardrail (`src/hybrid_normalizer.py`) |
| **Penanganan Domain & Polisemi** | Satu mode umum; gagal saat pindah domain (`min 1` → `admin 1`) | **Domain-Aware Disambiguation** (`auto`, `customer-service`, `kampus`, `gaming`, `umum`) dengan deteksi domain otomatis & penanganan enklitik `-nya` |
| **Kontrol Gaya & Campur Kode** | Tidak dapat diatur | **Dual Register Control:** `Baku Natural CS` (sesuai gaya STIF) vs `PUEBI / EYD V Ketat` (Indonesiakan istilah asing, menjawab temuan `E5 = 79`) |
| **Keamanan Output & Audit** | Tanpa verifikasi entitas/ejaan | **Automated Entity Integrity Audit (`E4`)**, perbaikan EYD V (`di` preposisi vs awalan `di-`), **Anti-Repetition Loop (`E8`)**, skor kebakuan heuristik, & penjelasan tiap kata berubah |
| **Skala Pemakaian & Integrasi** | Demo 1 kalimat di web saja | **Batch Normalizer** (upload/download CSV & TXT untuk log tiket CS) + **FastAPI REST API** (`/v1/normalize`, `/v1/batch`, `/v1/audit`, `/v1/benchmarks` + OpenAPI `/docs`) |
| **Transparansi Riset & Deployment** | Lokal saja atau bergantung API cloud berbayar | **Dual Deployment:** 100% Lokal (Ollama RTX 3050 `< 1s`) + **Publik** (Hugging Face Spaces Docker 16 GB RAM CPU) + **Benchmark Explorer 442 Test Terkunci** di UI |

---

## Bab 2 — Arsitektur Sistem & Metodologi Kerja

### 2.1 Arsitektur End-to-End Neuro-Symbolic

```mermaid
flowchart LR
    A["Dataset Mentah<br/>STIF & Lexicon (100% MIT)"] --> B["src/prepare_data.py<br/>Sanitasi PII, Dedup, Split"]
    B --> C["data/processed/<br/>v1.1-mit-clean (2.359)"]
    C --> D["src/train_qlora.py<br/>QLoRA Qwen2.5-3B (Colab L4)"]
    D --> E["src/evaluate.py & finalize_model.py<br/>Eval 442 Test + Merge bfloat16"]
    E --> F["src/export_gguf.py / llama.cpp<br/>GGUF Q4_K_M (1,797 GiB)"]
    F --> G["src/llm_backend.py<br/>Ollama Lokal / llama.cpp Publik"]
    G --> H["src/hybrid_normalizer.py<br/>Domain Guardrail + EYD V + Audit Entitas"]
    H --> I["src/app.py (Streamlit 4-Tab)<br/>& src/api.py (FastAPI REST API)"]
```

### 2.2 Kontrak Satu Prompt & Tata Kelola Waterfall (`G0`–`G4`)

Seluruh tahapan training, evaluasi, Modelfile Ollama, dan backend inferensi mengunci satu sumber kebenaran prompt di `prompts/system_id.txt` (SHA-256 `9f69045755a98f0c3e51bafef858bcaf705a3a521e182ac5cec59c7136c447c2`) dengan *zero-shot ChatML* (`temperature=0`, `max_new_tokens=128`).

Pekerjaan tim dikelola melalui metode **Waterfall 4 Tahap Berurutan (`A1 → A2 → A3 → A4`)** dengan lima gerbang kualitas (*quality gate*) yang terdokumentasi di `docs/handoffs/`:
- **Gate G0 (A1 → A2):** Dataset `v1.1-mit-clean` disetujui dan dibekukan (`frozen`).
- **Gate G1 (A2):** Training QLoRA v1 (`checkpoint-200`, `val_loss 0,4879`) lulus.
- **Gate G2 (A2 → A3):** Review valid 190/190, perbandingan `v1` vs `v2`, evaluasi test terkunci 442 baris, dan merge `bfloat16` terverifikasi reload.
- **Gate G3 (A3 → A4):** Export GGUF `Q4_K_M` terverifikasi SHA-256, Ollama lokal, UI Streamlit awal, dan benchmark RTX 3050 6GB lulus.
- **Gate G4 (A4 + A2 Finalisasi 31 Des):** Tutorial PDF, slide presentasi revisi, diversifikasi Neuro-Symbolic + REST API + Batch + Deployment Publik, serta Dokumen Laporan PDF ini.

---

## Bab 3 — Persiapan & Audit Dataset (`v1.1-mit-clean`)

Untuk menjaga kepatuhan hukum dan kebersihan data, audit lintas tahap antara A1 dan A2 mengecualikan penuh 410 baris `parallel-corpus` yang tidak memiliki lisensi eksplisit serta menyaring artefak berbahaya melalui `src/prepare_data.py`:
- **Pembersihan otomatis:** menghapus 47 entri PII/kontak (termasuk alamat RT/RW), 31 kode resi/invoice alfanumerik, 46 baris *mismatch* angka antara input dan output (sambil tetap mempertahankan reduplikasi angka `2` seperti `bisa2` → `bisa-bisa`), 113 baris identik/bahasa Inggris penuh, serta deduplikasi *exact* dan *near-duplicate* (Jaccard 3-gram $\ge 0{,}90$).
- **Kamus slang MIT:** `data/lexicon/combined_slang.json` memuat **3.506 entri** gabungan berlisensi MIT (IndoCollex + NLP Bahasa Resources).

| Split | Jumlah | Proporsi | Domain | Sumber & Lisensi | Rata-rata Kata (`In / Out`) | Kebocoran Lintas Split |
|---|---:|---:|---|---|---:|---:|
| `train` | 1.727 | 73,2% | `customer-service` | STIF-Indonesia (`MIT`) | 12,7 / 12,5 | 0 |
| `valid` | 190 | 8,1% | `customer-service` | STIF-Indonesia (`MIT`) | 12,3 / 12,2 | 0 |
| `test_indomain` | 342 | 14,5% | `customer-service` | STIF-Indonesia (`MIT`) | 13,0 / 12,9 | 0 |
| `test_ood` | 100 | 4,2% | `kampus` (50) & `gaming` (50) | Kurasi Tim A1 + A2 (`MIT`) | 10,8 / 12,4 | 0 |
| **Total** | **2.359** | **100%** | **3 domain** | **100% `MIT`** | **12,6 / 12,5** | **0** |

![Statistik Dataset dan Skor Evaluasi BAKUIN](images/dataset_stats.png)

---

## Bab 4 — Fine-Tuning QLoRA (`Qwen2.5-3B-Instruct`)

### 4.1 Konfigurasi Training

Model `Qwen/Qwen2.5-3B-Instruct` (revisi terkunci `aa8e72537993ba99e69dfaafa59ed015b17504d1`) dilatih di **Google Colab (NVIDIA L4, `bfloat16`)** menggunakan **QLoRA 4-bit NF4** (*double quantization*) dengan adapter LoRA pada seluruh 7 proyeksi linear (`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`), rank `r = 16`, `lora_alpha = 32`, `lora_dropout = 0.05`, `max_seq_length = 512` (0 truncation; panjang maksimum token 267), effective batch `8` (`1 × 8`), serta *assistant-only completion loss masking*.

### 4.2 Eksperimen `v1` vs `v2` & Seleksi Valid Terkunci

| Metode (`valid`, `n = 190`) | Val Loss | BLEU | chrF++ *(Metrik Utama)* | BERTScore F1 | Exact Match | Keputusan |
|---|---:|---:|---:|---:|---:|---|
| Dictionary Baseline | — | 34,28 | 65,35 | 0,8383 | 0,0000 | Pembanding non-LLM |
| Base Qwen2.5-3B (L4 `bf16`) | 1,7123 | 10,07 | 42,65 | 0,7868 | 0,0000 | Baseline neural |
| **QLoRA v1** (`3 epoch`, LR `2e-4`, `ckpt-200`) | **0,4879** | 53,42 | **75,85** | **0,9196** | 0,0895 | **Terpilih & Dikunci** |
| QLoRA v2 (`1 epoch`, LR `1e-4`) | 0,5150 | **53,78** | 75,38 | 0,9158 | **0,1105** | Sedikit *underfit* |

Pada `v1`, *validation loss* turun tajam dari `1,7123` ke titik optimal `0,4879` pada `checkpoint-200` (epoch 0,93), kemudian mulai *overfit* hingga `0,5696` di langkah 648 — sehingga `load_best_model_at_end` otomatis memuat ulang `checkpoint-200`. Penggabungan penuh (`bfloat16`, non-4-bit) diverifikasi reload nyata dari disk (`reloaded_full_model=true`, `generation_matches=true`, `max_abs_logit_difference=0.203125` pada `atol=0.25`).

![Kurva Training & Validation Loss QLoRA v1](images/loss_v1.png)

![Kurva Training & Validation Loss QLoRA v2](images/loss_v2.png)

---

## Bab 5 — Evaluasi Kuantitatif, Error Analysis & Ablasi Diversifikasi

### 5.1 Error Analysis Valid `v1` (190/190) — Dasar Ilmiah Guardrail

Review manual menyeluruh terhadap 190 sampel validasi (`Samuel Aaron`, rubrik `E5` ketat) menghasilkan peta kegagalan spesifik yang langsung ditargetkan oleh arsitektur diversifikasi BAKUIN v2:

| Kode | Kategori Error | Jumlah (dari 190) | Solusi Arsitektur BAKUIN v2 |
|---|---|---:|---|
| **E5** | Campur kode istilah CS/Inggris (`dm, login, cashback`) | 79 | **Register Control** (`cs_natural` vs `puebi_ketat`) |
| **E7** | Ejaan/tata bahasa (`dimana`, `di filter`, `silahkan`, `respon`) | 73 | **EYD V / KBBI Orthography Guardrail** |
| **E1** | Slang/singkatan tersisa (`dospem, mabar, ketuker`) | 55 | **Domain Glossary + Enklitik `-nya` + Residual Slang Layer** |
| **E2** | Makna bergeser | 32 | Ditangani secara jujur & dianalisis pada tabel kegagalan |
| **E4** | Entitas berubah/hilang | 8 | **Automated Entity Integrity Auditor** (angka, URL, email) |
| **E8** | Halusinasi / *repetition loop* (12× pada `slang-001814`) | 3 | **Deterministic Repetition Loop Detector & Truncator** |
| **E6** | Ambiguitas lintas domain (`min 1` → `admin 1`) | 2 | **Domain-Aware Disambiguation Layer** |
| **E3** | *Over-formalization* | 0 | Tidak terjadi (gaya baku tetap natural) |
| **OK** | Bersih tanpa error (rubrik ketat) | 50 | — |

### 5.2 Hasil Test Final Terkunci (`n = 442`) & Ablasi Neuro-Symbolic Hybrid

Seluruh angka di bawah ini direproduksi deterministik melalui `python src/eval_hybrid.py` di atas prediksi terkunci `reports/eval_predictions.csv` (442 baris) dan `reports/t005-final/reports/valid-v1/predictions.csv` (190 baris):

| Split / Domain | n | Dictionary chrF++ | Base Qwen 3B chrF++ | QLoRA v1 chrF++ | **BAKUIN Hybrid chrF++** | Delta Hybrid vs v1 | Base BLEU | QLoRA v1 BLEU | **BAKUIN Hybrid BLEU** | Entity Pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `valid` (`customer-service`) | 190 | 65,35 | 42,93 | 75,85 | **76,21** | **+0,36** | 10,78 | 53,42 | **54,29** | **100,0%** |
| `test_indomain` (`customer-service`) | 342 | 64,46 | 40,86 | 73,39 | **73,56** | **+0,17** | 9,41 | 51,29 | **52,11** | **100,0%** |
| `test_ood` (Gabungan OOD) | 100 | 39,45 | 40,63 | 44,25 | **49,03** | **+4,78** | 16,00 | 19,89 | **24,34** | **100,0%** |
| `test_ood` (`kampus`) | 50 | 49,95 | 48,25 | 54,71 | **59,07** | **+4,36** | 19,08 | 27,73 | **32,32** | **100,0%** |
| `test_ood` (`gaming`) | 50 | 28,88 | 32,77 | 33,76 | **38,96** | **+5,20** | 12,26 | 11,62 | **16,16** | **100,0%** |

*(Catatan metrik BERTScore F1 kanonik T-005 untuk QLoRA v1 vs Base: `test_indomain` **0,9041 vs 0,7788**, `test_ood` **0,8225 vs 0,7996**, `kampus` **0,8605 vs 0,8299**, `gaming` **0,7844 vs 0,7692**; bahkan pada mode `domain=auto` tanpa label domain eksplisit, Hybrid Guardrail tetap menaikkan `test_ood` chrF++ dari `44,25` menjadi **48,50 (+4,25)**).*

![Perbandingan Skor chrF++ dan BLEU: Base vs Dictionary vs QLoRA v1 vs BAKUIN Hybrid](images/hybrid_ablation_comparison.png)

### 5.3 Bukti Kualitatif *Before → QLoRA v1 → BAKUIN Hybrid*

| ID (Domain) | Input Informal | Base Qwen 3B *(Before)* | QLoRA v1 *(Neural Only)* | **BAKUIN v2 Hybrid *(Neuro-Symbolic)*** |
|---|---|---|---|---|
| `slang-001975` (`CS`) | `jarang nih dipanggil ganteng wkwk sudah cek dm ya min, thx` | *"Menghadapi panggilan seperti itu sering terjadi, kan? Cek pesan Anda..."* | `Jarang dipanggil ganteng hahaha. Sudah cek dm admin. Terima kasih.` | **Sama di `cs_natural`; di `puebi_ketat` → `pesan langsung`** |
| `ood-0001` (`gaming`) | `ayo mabar skrng, masih min 1 mau push rank nich` | *"Coba kita coba challenge sekarang, masih mau coba push ranking ya?"* | `Ayo mabar sekarang, masih admin 1 mau push rank.` *(bias CS)* | **`Ayo bermain bersama sekarang, masih kurang 1 mau menaikkan peringkat.`** |
| `ood-0010` (`gaming`) | `gw balik dulu ke base mao beli item duls, dikit lagi gold gw cukup` | *"Saya akan kembali ke base Mao, beli item dulu..."* | `Saya balik dulu ke base, beli item dahulu, sedikit lagi gold saya cukup.` | **`Saya balik dulu ke markas, beli perlengkapan dahulu, sedikit lagi koin emas saya cukup.`** |
| `ood-0028` (`kampus`) | `kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap` | Penjelasan chatbot panjang & salah menafsirkan `dospem` → *"dosen pemula"* | `Kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap.` | **`Kata dosen pembimbing harus ganti metode penelitian kalau datanya masih kurang lengkap.`** |
| `ood-0070` (`kampus`) | `rapat hima nanti bahas proker doang atau sekalian anggarannya?` | *"Rapat HIMPA nanti hanya membahas proker saja..."* | `Rapat hima nanti bahas proker saja atau sekalian anggarannya?` | **`Rapat himpunan mahasiswa nanti bahas program kerja saja atau sekalian anggarannya?`** |
| `slang-001814` (`valid`) | Teks campur bahasa Jawa (`enak ae. iku subscription ku yo...`) | Menjawab acak | Terjebak *repetition loop* `"Kalau tidak ada yang baik."` ×12 | **Dipotong otomatis ke 1 kalimat utuh (`repetition_loop_guard`)** |

---

## Bab 6 — Deployment Publik, Lokal, REST API & Benchmark

### 6.1 Artefak Model Terverifikasi & Tautan Publik

- **Model Merged Penuh (`bfloat16`, ~6,17 GB, 14/14 file terverifikasi SHA-256):** <https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing>
- **Kuantisasi GGUF `Q4_K_M` (`llama.cpp` commit `08c00f2becc85024ef5cb4d705e402bf9a65b0a0`):**
  - `bakuin-tuned-q4_k_m.gguf` — `1,797 GiB` (`1.929.910.976` B), SHA-256 `e96ef223010dc869acb7771be128d9559c80b702845eebd538adda08957ef881`
  - `bakuin-base-q4_k_m.gguf` — `1,797 GiB` (`1.929.911.584` B), SHA-256 `c02a16458331f762cd7ebbe03aa3945d026f131d66d56aa09c545ae0dcd9a3c4`

### 6.2 Arsitektur Dual-Mode Deployment (Publik + 100% Lokal)

1. **Deployment Publik — Hugging Face Spaces (Docker SDK, 2 vCPU / 16 GB RAM gratis):**
   - Paket lengkap tersedia di `deploy/hf_space/` (`Dockerfile`, `README.md`, `requirements.txt`, `start.sh`) beserta skrip deployment satu perintah `scripts/deploy_hf_space.py`.
   - Menjalankan **Streamlit Multi-Tab UI** pada port publik `7860` sekaligus **FastAPI REST API** (`src/api.py`) pada port `8000`.
   - Melalui `src/llm_backend.py`, Space memuat `bakuin-tuned-q4_k_m.gguf` via `llama-cpp-python` secara langsung ketika `HF_MODEL_REPO` dikonfigurasi, atau fallback transparan ke **Mode Simbolik** (`MIT Lexicon 3.506 + Hybrid Guardrail`) dengan label status eksplisit tanpa memalsukan output LLM.
   - Detail URL publik & panduan pemeliharaan diperbarui pada `README.md` dan `docs/deployment.md`.
2. **Deployment 100% Lokal — Ollama + Streamlit (`localhost:8501`):**
   - Diuji pada **Intel Core i5-13450HX + NVIDIA RTX 3050 6GB + 12 GB RAM (`Ollama v0.40.22`)**:

| Model | Panjang Input | Latensi (Warm) | Token Output | Kecepatan |
|---|---|---:|---:|---:|
| `bakuin-tuned` (`Q4_K_M`) | Pendek (7 kata) | **0,27 detik** | 15 token | **73,3 tok/s** |
| `bakuin-tuned` (`Q4_K_M`) | Sedang (15 kata) | **0,50 detik** | 32 token | **72,1 tok/s** |
| `bakuin-tuned` (`Q4_K_M`) | Panjang (25 kata) | **0,66 detik** | 44 token | **71,3 tok/s** |
| `bakuin-base` (`Q4_K_M`) | Panjang (25 kata) | 1,12 detik | 76 token | 70,2 tok/s |

### 6.3 Aplikasi Web 4-Tab (`src/app.py`) & REST API (`src/api.py`)

- **Tab 1 — Penerjemah & Audit Real-Time:** contoh lintas domain, pemilih Domain & Register, perbandingan side-by-side, skor kebakuan, audit entitas `E4`, *word-level diff* HTML-escaped, dan tabel penjelasan perubahan.
- **Tab 2 — Batch Normalizer:** unggah `.csv` / `.txt` (atau 10 contoh tiket siap pakai), proses massal dengan ringkasan metrik kualitas, dan unduh hasil `.csv` + audit `.json`.
- **Tab 3 — Benchmark Explorer (442 Test Terkunci):** penelusuran interaktif Base vs Dictionary vs QLoRA v1 vs BAKUIN Hybrid pada seluruh 442 sampel evaluasi.
- **Tab 4 — REST API & Integrasi:** endpoint FastAPI `GET /health`, `POST /v1/normalize`, `POST /v1/batch`, `POST /v1/audit`, `GET /v1/benchmarks` (dokumentasi Swagger otomatis di `/docs`).

![Tampilan Demo Side-by-Side Base vs Fine-Tuned BAKUIN](images/ui_demo_side_by_side.png)

---

## Bab 7 — Pengujian Otomatis (QA), Keterbatasan & Etika

### 7.1 Pengujian Otomatis (`pytest`)

Suite pengujian (`python -m pytest -q`) lulus dengan hasil **`107 passed, 34 skipped, 0 failed`** *(34 tes bertanda `skipped` adalah tes opsional yang memerlukan stack GPU `torch`/`transformers`/`peft`)*. Pengujian mencakup validasi schema dataset (`schemas/dataset.schema.json`), kontrak prompt *frozen*, keselarasan Modelfile Ollama, skrip ekspor GGUF, aplikasi Streamlit, seluruh fungsi **Neuro-Symbolic Hybrid Guardrail** (deteksi domain, disambiguasi gaming/kampus, anti-loop `E8`, EYD V, audit entitas), serta pengujian *end-to-end* 5 endpoint **FastAPI REST API** (`tests/test_hybrid_and_api.py`).

### 7.2 Keterbatasan & Kepatuhan Etika

1. **Bias domain data latih:** `100%` split training berasal dari domain *customer service* (STIF MIT). Meski Hybrid Guardrail secara signifikan menaikkan performa OOD (`+4,78 chrF++`), generalisasi neural murni pada slang baru yang belum ada di kamus tetap terbatas.
2. **Status Human Evaluation 2 Penilai:** Lembar 40 sampel *stratified* telah disiapkan di `reports/human_eval.csv` dengan protokol skala 1–5 di `docs/evaluation.md`; sesuai aturan integritas proyek (`AGENTS.md`), skor penilai manusia tidak pernah dikarang secara otomatis oleh AI.
3. **Lisensi & Privasi:** Dataset final `v1.1-mit-clean` 100% berlisensi **MIT** dan telah disanitasi dari PII (email, telepon, resi, alamat RT/RW). Bobot model mengikuti **Qwen Research License Agreement** (khusus riset dan evaluasi nonkomersial; berkas `LICENSE` & `NOTICE` selalu disertakan).

---

## Bab 8 — Kesimpulan & Referensi

Proyek **BAKUIN v2** berhasil menyelesaikan seluruh siklus rekayasa Local LLM dari kurasi dataset bersih 100% MIT (`2.359` pasang), fine-tuning QLoRA `Qwen2.5-3B-Instruct`, evaluasi terkunci in-domain & OOD, ekspor GGUF `Q4_K_M` berlatensi `< 1 detik` lokal, hingga **diversifikasi arsitektur Neuro-Symbolic Hybrid Guardrail, Batch Normalizer CS, FastAPI REST API, dan paket deployment publik Hugging Face Spaces**. Dibandingkan baseline Base Qwen 3B, BAKUIN v2 mencatat lonjakan **+32,70 chrF++** pada `test_indomain` (`40,86 → 73,56`) dan **+8,40 chrF++** pada `test_ood` (`40,63 → 49,03`) dengan tingkat penjagaan entitas **100,0%**.

### Referensi
1. **STIF-Indonesia (MIT):** <https://github.com/haryoa/stif-indonesia>
2. **IndoCollex (MIT):** <https://github.com/haryoa/indo-collex>
3. **NLP Bahasa Resources (MIT):** <https://github.com/louisowen6/NLP_bahasa_resources>
4. **Qwen2.5-3B-Instruct:** <https://huggingface.co/Qwen/Qwen2.5-3B-Instruct>
5. **QLoRA (Dettmers et al., 2023):** *Efficient Finetuning of Quantized LLMs*
6. **Ollama & llama.cpp:** <https://ollama.com/> · <https://github.com/ggml-org/llama.cpp>
7. **Dokumentasi Replikasi Teknis BAKUIN:** [`docs/tutorial.md`](tutorial.md) · [`docs/deployment.md`](deployment.md) · [`reports/hybrid_ablation.md`](../reports/hybrid_ablation.md)
