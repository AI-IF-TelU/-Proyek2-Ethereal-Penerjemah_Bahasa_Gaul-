# BAKUIN — Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku

**Rencana Proyek 2 — Fine-Tuning Local LLM**

| Item | Keterangan |
|---|---|
| Mata kuliah | CAK4KBB3 2026-1 |
| Jenis tugas | Proyek kelompok, 4 anggota |
| Studi kasus | Penerjemah bahasa Indonesia informal/slang → bahasa Indonesia baku |
| Model | Qwen2.5-3B-Instruct (utama), Qwen2.5-7B-Instruct (opsional jika VRAM cukup) |
| Metode | QLoRA 4-bit + LoRA adapter |
| Deployment | Ollama + Streamlit/Gradio, berjalan lokal |
| Output | Model fine-tuned, aplikasi demo, tutorial replikasi, repo Git, video/slide |

> Dokumen ini adalah rencana kerja. Nama anggota, tenggat resmi, dan pilihan media publikasi dapat disesuaikan.

---

## Daftar Isi

1. [Ringkasan Proyek](#1-ringkasan-proyek)
2. [Tujuan dan Kriteria Sukses](#2-tujuan-dan-kriteria-sukses)
3. [Ruang Lingkup](#3-ruang-lingkup)
4. [Arsitektur dan Alur Kerja](#4-arsitektur-dan-alur-kerja)
5. [Rencana Dataset](#5-rencana-dataset)
6. [Metode Fine-Tuning](#6-metode-fine-tuning)
7. [Deployment dan Demo](#7-deployment-dan-demo)
8. [Evaluasi dan Pembuktian Before/After](#8-evaluasi-dan-pembuktian-beforeafter)
9. [Pembagian Tugas 4 Anggota](#9-pembagian-tugas-4-anggota)
10. [Timeline Kerja](#10-timeline-kerja)
11. [Struktur Repositori](#11-struktur-repositori)
12. [Dokumentasi dan Media Publikasi](#12-dokumentasi-dan-media-publikasi)
13. [Pemetaan ke Rubrik Penilaian](#13-pemetaan-ke-rubrik-penilaian)
14. [Manajemen Risiko](#14-manajemen-risiko)
15. [Checklist Final](#15-checklist-final)
16. [Lampiran Teknis](#16-lampiran-teknis)

---

## 1. Ringkasan Proyek

BAKUIN adalah aplikasi lokal yang mengubah kalimat bahasa Indonesia informal — termasuk bahasa gaul, singkatan, dan campuran istilah Inggris — menjadi bahasa Indonesia baku yang tetap mempertahankan makna.

Contoh:

| Input informal | Output baku |
|---|---|
| `gw tadi gak sengaja liat story lo` | `Saya tadi tidak sengaja melihat cerita Anda.` |
| `dia tuh bucin banget` | `Dia sangat terobsesi dengan pasangannya.` |
| `mending kita mabar aja` | `Sebaiknya kita bermain bersama saja.` |
| `skena ini vibe-nya udah beda` | `Suasana komunitas ini sudah berbeda.` |

Masalah yang diselesaikan bukan sekadar mengganti kata, tetapi menangani:

- ambiguitas makna slang,
- konteks kalimat,
- singkatan dan variasi ejaan,
- campuran bahasa Indonesia–Inggris,
- nama entitas dan angka yang harus dipertahankan,
- gaya bahasa baku yang tetap natural, tidak kaku.

Pendekatan yang dipakai:

1. Mengumpulkan dan membersihkan dataset paralel informal → baku.
2. Melatih Qwen2.5-3B-Instruct dengan QLoRA.
3. Membandingkan model base dan model fine-tuned pada prompt yang sama.
4. Men-deploy model ke Ollama dan UI Streamlit/Gradio.
5. Menulis tutorial replikasi lengkap beserta analisis error.

---

## 2. Tujuan dan Kriteria Sukses

### 2.1 Tujuan teknis

1. Menghasilkan model yang mampu menerjemahkan kalimat slang ke bahasa baku dengan makna tetap.
2. Menunjukkan peningkatan yang terukur dibanding model base dan baseline kamus.
3. Menyediakan deployment lokal yang bisa dijalankan ulang.
4. Menyediakan dokumentasi yang cukup detail agar orang lain dapat mereplikasi seluruh proses.

### 2.2 Kriteria sukses

| Kriteria | Target |
|---|---|
| Dataset | Minimal 2.000 pasangan kalimat bersih; target 2.500–3.500 |
| Test set | 200–300 kalimat, termasuk 100+ kasus sulit/OOD |
| Baseline | Kamus, model base, dan model fine-tuned dibandingkan |
| Metrik | chrF++/BLEU, BERTScore, akurasi istilah, penilaian manusia |
| Peningkatan | Model fine-tuned lebih baik pada test sulit, terutama ambiguitas dan konteks |
| Deployment | Berjalan lokal via Ollama + Streamlit |
| Repositori | Dapat di-clone dan dijalankan dari instruksi README |
| Dokumentasi | Tutorial step-by-step, screenshot, error handling, troubleshooting |

### 2.3 Definisi “selesai”

Proyek dinyatakan selesai jika:

- [ ] Dataset final memiliki dataset card, lisensi, statistik, dan contoh.
- [ ] Training menghasilkan log dan kurva loss yang bisa dipertanggungjawabkan.
- [ ] Model diekspor ke GGUF dan berjalan di Ollama.
- [ ] UI demo menampilkan perbandingan base vs fine-tuned.
- [ ] Evaluasi before/after terdokumentasi dengan prompt dan output yang sama.
- [ ] Tutorial dapat diikuti dari fresh clone.
- [ ] Gate G0–G4 lulus dan bukti handoff tersimpan.
- [ ] Progress board dan `docs/PROGRESS.md` final.
- [ ] Pembagian kontribusi 4 anggota terbukti di repo dan presentasi.

---

## 3. Ruang Lingkup

### 3.1 Termasuk

- Teks bahasa Indonesia informal/slang pada level kalimat.
- Singkatan umum, variasi ejaan, pengulangan huruf, partikel (`sih`, `dong`, `deh`).
- Slang perkotaan dan sebagian slang regional yang ada di dataset.
- Code-switching terbatas: istilah Inggris yang umum (`vibe`, `mindset`, `support`).
- Normalisasi ke bahasa Indonesia baku netral.

### 3.2 Tidak termasuk

- Terjemahan bahasa daerah secara penuh.
- Audio/speech-to-text.
- Penerjemahan dokumen panjang sekaligus.
- Bahasa hukum/medis resmi.
- Konten dewasa, ujaran kebencian, atau data pribadi.
- Klaim bahwa model dapat menggantikan editor profesional.

### 3.3 Batasan yang harus ditulis di laporan

- Slang berubah cepat; model hanya mengenali pola yang ada di data.
- Kata baru di luar data bisa gagal atau ditebak secara keliru.
- Bahasa baku tidak selalu satu jawaban; beberapa parafrase bisa sama-sama benar.
- Model kecil 3B memiliki keterbatasan penalaran konteks panjang.

---

## 4. Arsitektur dan Alur Kerja

```mermaid
flowchart LR
    A[Dataset mentah<br/>STIF, parallel corpus, lexicon] --> B[Cleaning & dedup]
    B --> C[Anotasi & verifikasi]
    C --> D[Split train/valid/test]
    D --> E[QLoRA Qwen2.5-3B]
    E --> F[Evaluasi & error analysis]
    F -->|belum layak| E
    F --> G[Merge adapter]
    G --> H[Konversi GGUF Q4_K_M]
    H --> I[Ollama]
    I --> J[Streamlit UI]
    J --> K[Demo before/after]
    F --> L[Laporan & tutorial]
    K --> L
```

### 4.1 Alur data

1. **Raw** — unduh data dari sumber resmi; catat URL, lisensi, tanggal akses.
2. **Interim** — ekstrak pasangan kalimat, buang metadata yang tidak perlu.
3. **Processed** — bersihkan, deduplikasi, anotasi, split.
4. **Training** — format chat template; train QLoRA.
5. **Evaluation** — bandingkan base, kamus, dan fine-tuned.
6. **Deployment** — merge, GGUF, Ollama, UI.
7. **Documentation** — tutorial, screenshot, video.

### 4.2 Prinsip kerja

- Semua eksperimen harus dapat diulang dari skrip, bukan langkah manual di notebook saja.
- Notebook boleh dipakai untuk eksplorasi, tetapi skrip final harus ada di `src/`.
- Setiap keputusan data dan hyperparameter dicatat di `docs/experiments.md`.
- Tidak ada data uji yang masuk ke training.

### 4.3 Metode kerja stage-gate: urutan inti 1 → 2 → 3 → 4

Rencana ini memakai **stage-gate**, bukan waterfall murni. Pekerjaan inti berurutan agar tidak ada anggota yang mengerjakan bagian yang belum siap:

```text
A1 Data → G0 → A2 Training → G1/G2 → A3 Deployment → G3 → A4 QA & Dokumentasi → G4 → Submit
```

Namun, agar tidak ada anggota yang menganggur, **pekerjaan persiapan** boleh berjalan paralel. Yang tidak boleh adalah pekerjaan final yang bergantung pada artefak gate sebelumnya.

| Gate | Fase | Owner | Entry criteria | Exit criteria / artefak | Setelah lulus |
|---|---|---|---|---|---|
| **G0** | Dataset siap | A1 | Sumber data dan lisensi diketahui | `train/valid/test` JSONL, dataset card, statistik, panduan anotasi, audit leakage | A2 mulai training; A3 boleh buat UI mock; A4 boleh tulis outline |
| **G1** | Baseline & training v1 | A2 | G0 lulus | Config QLoRA, log training, kurva loss, baseline base + kamus, evaluasi valid | A3 integrasi model v1; A4 siapkan rubric evaluasi |
| **G2** | Model final | A2 | G1 lulus dan ada error analysis | Adapter/merged model, eval in-domain + OOD, tabel before/after, rekomendasi model | A3 finalisasi deployment |
| **G3** | Deployment siap | A3 | G2 lulus | Ollama berjalan, UI side-by-side, screenshot, latency, panduan deploy | A4 final QA dan tutorial |
| **G4** | QA & dokumentasi siap | A4 | G3 lulus | Test report, tutorial lengkap, troubleshooting, video/slide, checklist rubrik | Submit |

Aturan gate:

1. Setiap gate direview 15 menit oleh owner dan minimal satu anggota lain.
2. Gate dinyatakan lulus hanya jika artefak ada dan acceptance criteria terpenuhi.
3. Jika gagal, status di `docs/PROGRESS.md` menjadi `BLOCKED`, dan issue dibuat.
4. Pekerjaan **final** di hilir tidak dimulai sebelum gate lulus.
5. Pekerjaan **persiapan** di hilir boleh dimulai, tetapi harus ditandai `PREP`, bukan `SELESAI`.
6. Setiap keputusan gate dicatat di `docs/handoffs/Gx-*.md`.

### 4.4 Pekerjaan paralel yang aman

| Fase | A1 Data | A2 ML | A3 Deployment | A4 Writer/QA |
|---|---|---|---|---|
| A1 mengumpulkan data | Fokus utama | Setup environment, baseline base | Riset Ollama, buat UI mock | Susun outline tutorial dan test plan |
| A1 cleaning/anotasi | Fokus utama | Baseline kamus, cek prompt | UI mock dengan output dummy | Dokumentasi dataset |
| A2 training v1 | Audit data | Fokus utama | Integrasi model v1 ke UI | Siapkan human evaluation |
| A2 evaluasi/v2 | Dataset card final | Fokus utama | Uji latency dan error UI | Mulai human eval |
| A3 deployment | Arsip data | Error analysis | Fokus utama | Tutorial deployment |
| A4 QA | Cek reproduksi data | Dukungan teknis | Perbaikan bug | Fokus utama |

**Critical path:** `A1 → G0 → A2 → G1 → G2 → A3 → G3 → A4 → G4`.

A3 dan A4 memang boleh mulai lebih awal, tetapi hasil finalnya tetap menunggu gate. Ini mencegah dua masalah sekaligus: anggota menganggur dan pekerjaan yang dibangun di atas data/model yang belum valid.

---

## 5. Rencana Dataset

### 5.1 Bentuk data final

Format JSONL, satu contoh per baris:

```json
{"id":"slang-0001","input":"gw tadi gak sengaja liat story lo, ternyata lo lagi di Bandung ya?","output":"Saya tadi tidak sengaja melihat cerita Anda; ternyata Anda sedang di Bandung, ya?","slang_terms":["gw","gak","liat","story","lo"],"formal_terms":["saya","tidak","melihat","cerita","Anda"],"domain":"media sosial","source":"parallel-corpus","license":"research-only","split":"train"}
```

Field wajib:

| Field | Tipe | Keterangan |
|---|---|---|
| `id` | string | Unik, mis. `slang-0001` |
| `input` | string | Kalimat informal |
| `output` | string | Kalimat baku |
| `slang_terms` | list[string] | Istilah yang dinormalisasi |
| `formal_terms` | list[string] | Padanan baku |
| `domain` | string | `media-sosial`, `customer-service`, `kampus`, `gaming`, `ecommerce`, `umum` |
| `source` | string | Nama dataset |
| `license` | string | MIT, CC BY 4.0, research-only, unknown |
| `split` | string | `train`, `valid`, `test_indomain`, `test_ood` |
| `notes` | string | Ambiguitas, entitas, code-switching |

### 5.2 Sumber data yang sudah tersedia

| Sumber | Level | Ukuran | Lisensi | Fungsi |
|---|---|---:|---|---|
| [STIF-Indonesia](https://github.com/haryoa/stif-indonesia) | Kalimat | 1.922 train, 214 dev, 363 test | MIT | Seed utama; domain customer service |
| [Parallel corpus for lexical normalization](https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization) | Kalimat | 4.910 pasang | Tidak ada lisensi eksplisit | Tambahan; wajib dibersihkan |
| [IndoCollex](https://github.com/haryoa/indo-collex) | Kata/frasa | ~2.100 pasangan + 2.600+ entri kamus | MIT | Kamus, augmentasi, evaluasi |
| [Kamus Alay](https://github.com/nasalsabila/kamus-alay) | Kata | 3.592 kata slang | Tidak jelas | Referensi; jangan redistribusi mentah |
| [Combined slang words](https://github.com/louisowen6/NLP_bahasa_resources) | Kata | 1.018 entri | MIT | Augmentasi |
| [Social Media Slang Word Dataset KBBI](https://data.mendeley.com/datasets/2682hdcnd9/1) | Kata + contoh | Bervariasi | CC BY 4.0 | Referensi kata dan contoh |
| [Indonesian Regional Slang](https://data.mendeley.com/datasets/mrfc9mb2yt/1) | Kata | Bervariasi | CC BY 4.0 | Slang regional |

Catatan:

- **STIF** adalah sumber kalimat paling siap, tetapi domainnya customer service. Model bisa overfit ke gaya CS jika hanya memakai ini.
- **Parallel corpus 4.910** berasal dari komentar Instagram. Banyak pasangan hanya berbeda kapitalisasi/tanda baca, bukan slang → baku. Filter agresif.
- **IndoCollex** dan **Kamus Alay** adalah level kata, bukan kalimat. Gunakan untuk augmentasi dan evaluasi istilah.
- **Kamus Alay** lisensinya tidak jelas. Untuk repo publik, cantumkan sumber dan tautan; jangan commit data mentahnya.
- **Parallel corpus** tidak punya lisensi eksplisit. Untuk tugas akademik, sitasi paper; jangan redistribusi mentah; hubungi penulis jika perlu.

### 5.3 Target ukuran

| Split | Target | Isi |
|---|---:|---|
| Train | 2.000–2.500 | Campuran domain, sudah diverifikasi |
| Valid | 300–400 | Untuk hyperparameter dan early stopping |
| Test in-domain | 300–363 | Gunakan test STIF |
| Test OOD | 200–300 | Kalimat sulit dari domain lain, dikurasi manual |

Total data final: **2.500–3.500 pasangan**. Kualitas lebih penting daripada jumlah.

### 5.4 Pipeline pengumpulan dan pembersihan

```mermaid
flowchart LR
    A[Unduh sumber] --> B[Ekstrak pasangan]
    B --> C[Buang duplikat & PII]
    C --> D[Filter kualitas]
    D --> E[Anotasi & adjudikasi]
    E --> F[Split]
    F --> G[Dataset card]
```

Aturan cleaning:

1. Hapus pasangan yang `input == output` setelah lowercase dan buang tanda baca.
2. Hapus pasangan yang hanya mengganti `@mention`, angka, atau kapitalisasi.
3. Ganti placeholder `xxxuserxxx`, `xxxnumberxxx`, `xxxdatexxx`; jangan simpan data pribadi.
4. Buang kalimat kurang dari 3 token, kecuali data word-level.
5. Buang pasangan yang maknanya berubah atau tidak align.
6. Deduplikasi exact dan near-duplicate (MinHash/SimHash).
7. Normalisasi Unicode, spasi ganda, dan tanda baca berulang.
8. Simpan `raw` → `interim` → `processed` agar audit trail jelas.

### 5.5 Panduan anotasi

Setiap annotator harus mengikuti aturan berikut:

1. **Makna utama**: output harus menyampaikan makna yang sama, bukan kalimat baru.
2. **Tidak menambah informasi**: jangan menambahkan alasan, opini, atau detail yang tidak ada.
3. **Baku tetapi natural**: gunakan tata bahasa baku; hindari gaya hukum yang berlebihan.
4. **Konsisten**: `gw/aku` → `saya`; `lo/kamu` → `Anda`; jangan campur.
5. **Pertahankan entitas**: nama orang, tempat, produk, angka, tautan, dan tanggal.
6. **Singkatan**: `dgn` → `dengan`, `yg` → `yang`, `bgt` → `sekali`.
7. **Pengulangan huruf**: `bangettt` → `sekali`; `iyaaa` → `iya`.
8. **Code-switching**: terjemahkan istilah Inggris yang umum; jika tidak ada padanan, pertahankan dengan ejaan yang wajar.
9. **Ambiguitas**: pilih makna paling masuk akal; tandai `notes` jika ada lebih dari satu interpretasi.
10. **Profanity**: netralkan makna; jangan mempertahankan kata kasar di output.

Proses:

- Setiap anggota mengannotasi bagiannya.
- 10% sampel di-review silang.
- Konflik dibahas dan diputuskan oleh Data Engineer + QA.
- Ukur inter-annotator agreement dan laporkan.

### 5.6 Aturan split dan anti-leakage

- Split berdasarkan **sumber/domain**, bukan random baris.
- Hapus near-duplicate lintas split.
- Test OOD harus berasal dari domain yang tidak ada di training.
- Jangan memakai test untuk memilih hyperparameter; gunakan valid.
- Simpan daftar ID test dan jangan mengubahnya setelah training dimulai.

### 5.7 Dataset card

Buat `data/DATASET_CARD.md` berisi:

- Sumber dan URL.
- Lisensi per sumber.
- Jumlah data per split.
- Distribusi domain.
- Proses cleaning.
- Panduan anotasi.
- Contoh data.
- Bias dan keterbatasan.
- Data pribadi yang dihapus.
- Intended use dan out-of-scope.

---

## 6. Metode Fine-Tuning

### 6.1 Model

| Kebutuhan | Model |
|---|---|
| VRAM 8 GB | Qwen2.5-3B-Instruct |
| VRAM 12–16 GB | Qwen2.5-7B-Instruct |
| Alternatif | Gemma 2 2B/9B |

Alasan memilih Qwen2.5:

- Dukungan bahasa Indonesia cukup baik.
- Tersedia varian Instruct.
- Ukuran 3B realistis untuk QLoRA di laptop.
- Ekosistem Hugging Face, PEFT, TRL, dan Ollama memadai.

### 6.2 Format training

Gunakan chat template model:

```text
<|im_start|>system
Anda adalah penerjemah bahasa Indonesia informal ke bahasa Indonesia baku.
Pertahankan makna, nama entitas, angka, dan tautan. Jangan menambah informasi.
<|im_start|>user
{input}
<|im_start|>assistant
{output}<|im_end|>
```

Latih hanya pada token completion (mask prompt), bukan seluruh percakapan.

### 6.3 Konfigurasi awal QLoRA

```yaml
model_name_or_path: Qwen/Qwen2.5-3B-Instruct
load_in_4bit: true
bnb_4bit_quant_type: nf4
bnb_4bit_compute_dtype: bfloat16
lora_r: 16
lora_alpha: 32
lora_dropout: 0.05
target_modules:
  - q_proj
  - k_proj
  - v_proj
  - o_proj
  - gate_proj
  - up_proj
  - down_proj
learning_rate: 2.0e-4
num_train_epochs: 3
per_device_train_batch_size: 1
gradient_accumulation_steps: 8
max_seq_length: 1024
warmup_ratio: 0.03
lr_scheduler_type: cosine
logging_steps: 10
eval_strategy: steps
save_strategy: steps
```

Catatan:

- Jika OOM: turunkan `max_seq_length` ke 512/768, kurangi batch, atau gradient checkpointing.
- Jika loss tidak turun: cek format chat, masking, learning rate, dan kualitas data.
- Jika overfit: tambah dropout, kurangi epoch, atau tambah data.
- Simpan log training dan kurva loss.

### 6.4 Baseline

Wajib ada tiga pembanding:

1. **Dictionary baseline** — normalisasi kata memakai kamus (longest match).
2. **Base model** — Qwen2.5-3B-Instruct tanpa fine-tuning, prompt yang sama.
3. **Fine-tuned model** — model hasil QLoRA.

Dictionary baseline penting karena task ini terlihat sederhana; model harus terbukti lebih baik pada konteks, bukan hanya mengganti kata.

### 6.5 Eksperimen minimum

| Eksperimen | Tujuan |
|---|---|
| Base prompt | Baseline |
| Dictionary | Baseline non-LLM |
| QLoRA v1 | Model utama |
| QLoRA v2 | Perbaikan setelah error analysis |
| Tanpa augmentasi | Ablation |
| Dengan augmentasi | Ablation |

Jika waktu memungkinkan, bandingkan 3B vs 7B dan LoRA rank 8 vs 16.

### 6.6 Export

1. Merge LoRA adapter ke model base.
2. Konversi ke GGUF `f16`.
3. Kuantisasi ke `Q4_K_M`.
4. Buat `Modelfile` Ollama.
5. Uji dengan prompt yang sama seperti evaluasi.

---

## 7. Deployment dan Demo

### 7.1 Arsitektur deployment

```mermaid
flowchart LR
    A[Streamlit UI] --> B[Ollama API localhost:11434]
    B --> C[Model base]
    B --> D[Model fine-tuned]
    C --> E[Side-by-side output]
    D --> E
```

### 7.2 Komponen

| Komponen | Fungsi |
|---|---|
| Ollama | Menjalankan model GGUF secara lokal |
| `bakuin-base` | Model base untuk pembanding |
| `bakuin-tuned` | Model fine-tuned |
| Streamlit/Gradio | UI input, output, perbandingan |
| `difflib` | Highlight kata yang berubah |
| FastAPI (opsional) | API lokal untuk integrasi |

### 7.3 Fitur UI

- Input teks informal.
- Tombol **Terjemahkan**.
- Dua panel: **Base** dan **Fine-tuned**.
- Highlight perbedaan kata.
- Salin output.
- Waktu respons.
- Contoh prompt yang bisa diklik.
- Mode penjelasan: daftar slang yang dinormalisasi.

### 7.4 Skenario demo

| No | Kategori | Input | Yang ingin ditunjukkan |
|---|---|---|---|
| 1 | Slang umum | `gw gak ngerti maksud lo` | Base bisa benar; tuned konsisten |
| 2 | Ambiguitas | `dia tuh bucin banget` | Tuned memberi makna, bukan sekadar mengganti kata |
| 3 | Regional | `aku nggeh setuju` | Tuned menangani variasi regional |
| 4 | Code-switching | `vibe-nya udah beda` | Tuned memadankan istilah Inggris |
| 5 | Entitas | `gue ketemu Budi di Bandung jam 3` | Nama dan angka dipertahankan |
| 6 | Singkatan | `besok kita otw jam 8 ya` | Ekspansi singkatan |
| 7 | Partikel | `makan dulu deh, nanti aja` | Normalisasi partikel |
| 8 | Kalimat panjang | 2–3 klausa | Kestabilan konteks |
| 9 | OOD | Istilah gaming/kampus | Generalisasi |
| 10 | Gagal terkontrol | Slang baru | Tunjukkan keterbatasan secara jujur |

### 7.5 Perintah deployment

```bash
# Setelah GGUF tersedia
ollama create bakuin-tuned -f Modelfile

# Uji CLI
ollama run bakuin-tuned "gw tadi gak sengaja liat story lo"

# Jalankan UI
streamlit run src/app.py
```

Target: demo berjalan **offline** setelah model dan dependensi terpasang.

---

## 8. Evaluasi dan Pembuktian Before/After

### 8.1 Test set

| Test | Jumlah | Isi |
|---|---:|---|
| In-domain | 300–363 | Test STIF |
| OOD | 200–300 | Media sosial, kampus, gaming, e-commerce |
| Word-level | 500 | Kata dari IndoCollex/Kamus Alay |
| Human evaluation | 100 | Sampel acak dari test |

### 8.2 Metrik

| Metrik | Fungsi |
|---|---|
| chrF++ | Metrik utama untuk fleksibilitas parafrase |
| BLEU | Pembanding standar; jangan jadi satu-satunya |
| BERTScore | Kemiripan semantik |
| Akurasi istilah | Persentase slang yang dinormalisasi benar |
| Human adequacy | Makna tersampaikan |
| Human fluency | Output baku dan natural |
| Human formality | Tingkat kebakuan |
| OOD accuracy | Generalisasi |

### 8.3 Protokol human evaluation

- 100 sampel acak, stratified per kategori.
- Dua penilai per sampel.
- Skala 1–5 untuk adequacy, fluency, formality.
- Hitung rata-rata dan kappa/agreement.
- Simpan CSV penilaian di `reports/human_eval.csv`.

### 8.4 Error taxonomy

| Kode | Jenis error | Contoh |
|---|---|---|
| E1 | Slang tidak diterjemahkan | `bucin` tetap muncul |
| E2 | Makna bergeser | “terobsesi” → “cinta” |
| E3 | Over-formalization | Output seperti surat resmi |
| E4 | Entitas berubah | Nama orang/tempat hilang |
| E5 | Code-switching gagal | `vibe` tidak dipadankan |
| E6 | Ambiguitas salah | Makna kedua dipilih |
| E7 | Grammar | Kalimat baku tidak gramatikal |
| E8 | Halusinasi | Menambah informasi |

### 8.5 Tabel before/after

Simpan hasil dengan prompt, temperature, dan seed yang sama:

| ID | Input | Base output | Fine-tuned output | Benar? | Catatan |
|---|---|---|---|---|---|
| 1 | ... | ... | ... | ... | ... |

Aturan:

- Jalankan base **sebelum** training dan simpan outputnya.
- Jangan mengubah prompt antara base dan tuned.
- Gunakan `temperature=0` atau seed tetap untuk perbandingan.
- Simpan screenshot UI untuk bukti visual.

### 8.6 Analisis yang harus ada di laporan

- Perbandingan agregat base vs tuned.
- Contoh kemenangan tuned.
- Contoh kegagalan tuned.
- Analisis per kategori error.
- Analisis per domain.
- Dampak augmentasi.
- Keterbatasan model.

---

## 9. Pembagian Tugas 4 Anggota

### 9.1 Ringkasan peran

| Peran | Anggota | Fokus | Deliverable utama |
|---|---|---|---|
| Data Engineer & Prep Specialist | [Nama 1] | Dataset, cleaning, anotasi, split | `data/processed/*.jsonl`, dataset card |
| ML/Fine-Tuning Engineer | [Nama 2] | Training, evaluasi model, export | Adapter, log, kurva loss, model GGUF |
| Deployment & Integration Specialist | [Nama 3] | Ollama, UI, API, benchmark | Aplikasi demo, README deployment |
| Technical Writer & QA Engineer | [Nama 4] | Pengujian, tutorial, presentasi | Laporan tutorial, test report, video/slide |

### 9.2 RACI

| Aktivitas | Data | ML | Deploy | Writer/QA |
|---|---|---|---|---|
| Pengumpulan dataset | A/R | C | I | C |
| Cleaning & anotasi | A/R | C | I | C |
| Baseline & training | C | A/R | I | C |
| Evaluasi model | C | C | C | A/R |
| Export & deployment | I | C | A/R | C |
| Dokumentasi | C | C | C | A/R |
| Presentasi | R | R | R | A/R |

Keterangan: **A** = accountable, **R** = responsible, **C** = consulted, **I** = informed.

### 9.3 Anggota 1 — Data Engineer & Prep Specialist

**Tujuan:** menyediakan dataset bersih, terdokumentasi, dan bebas leakage.

Tugas:

- [ ] Unduh STIF, parallel corpus, IndoCollex, combined slang, dan dataset Mendeley.
- [ ] Catat URL, lisensi, tanggal akses di `data/SOURCES.md`.
- [ ] Buat skrip `src/prepare_data.py`.
- [ ] Ekstrak pasangan kalimat dari STIF dan parallel corpus.
- [ ] Bersihkan PII, placeholder, duplikat, dan pasangan tidak align.
- [ ] Buat statistik: jumlah per sumber, domain, panjang kalimat, kata slang.
- [ ] Susun panduan anotasi.
- [ ] Koordinasikan anotasi 4 anggota.
- [ ] Buat split train/valid/test in-domain/test OOD.
- [ ] Buat `data/DATASET_CARD.md`.

Acceptance criteria:

- Semua file JSONL valid.
- Tidak ada near-duplicate lintas split.
- Dataset card lengkap.
- Skrip dapat dijalankan ulang dari raw data.
- Jumlah data memenuhi target.

### 9.4 Anggota 2 — ML/Fine-Tuning Engineer

**Tujuan:** menghasilkan model yang lebih baik dari baseline secara terukur.

Tugas:

- [ ] Siapkan environment: Python, CUDA, PyTorch, Transformers, PEFT, TRL, bitsandbytes.
- [ ] Pilih jalur: Unsloth via WSL2/Linux atau TRL+PEFT yang kompatibel Windows.
- [ ] Jalankan baseline base model pada test set.
- [ ] Implementasikan dictionary baseline.
- [ ] Buat `configs/qlora_qwen3b.yaml`.
- [ ] Latih QLoRA v1; simpan log dan kurva loss.
- [ ] Evaluasi di valid dan test in-domain/OOD.
- [ ] Lakukan error analysis; latih v2.
- [ ] Simpan adapter, merged model, dan skrip export.
- [ ] Buat `reports/training_report.md`.

Acceptance criteria:

- Loss menurun logis dan tidak divergen.
- Hyperparameter terdokumentasi.
- Ada perbandingan base vs tuned.
- Ada analisis error, bukan hanya skor.
- Model dapat diekspor ke GGUF.

### 9.5 Anggota 3 — Deployment & Integration Specialist

**Tujuan:** membuat model dapat dijalankan dan didemokan secara lokal.

Tugas:

- [ ] Konversi model ke GGUF `f16`, lalu `Q4_K_M`.
- [ ] Buat `Modelfile` untuk `bakuin-base` dan `bakuin-tuned`.
- [ ] Uji Ollama via CLI.
- [ ] Bangun UI Streamlit/Gradio.
- [ ] Tampilkan side-by-side base vs tuned.
- [ ] Tambahkan highlight diff dan waktu respons.
- [ ] Buat `src/app.py` dan `requirements.txt`.
- [ ] Uji di mesin bersih/fresh clone.
- [ ] Catat latency, RAM/VRAM, dan troubleshooting.
- [ ] Buat `docs/deployment.md`.

Acceptance criteria:

- `ollama run bakuin-tuned` berfungsi.
- UI berjalan lokal.
- Demo menampilkan perbedaan base vs tuned.
- Ada screenshot dan instruksi instalasi.
- Tidak ada ketergantungan API cloud.

### 9.6 Anggota 4 — Technical Writer & QA Engineer

**Tujuan:** memastikan kualitas dan dokumentasi memenuhi rubrik.

Tugas:

- [ ] Susun test plan 70+ kasus.
- [ ] Uji fungsionalitas UI dan model.
- [ ] Buat human evaluation rubric dan rekap.
- [ ] Kumpulkan error taxonomy.
- [ ] Tulis tutorial utama `docs/tutorial.md`.
- [ ] Lengkapi arsitektur, instalasi, training, export, deployment, testing.
- [ ] Tambahkan screenshot, diagram, dan expected output.
- [ ] Tulis troubleshooting.
- [ ] Rapikan `README.md` dan link video/slide.
- [ ] Koordinasikan presentasi dan pembagian bicara.

Acceptance criteria:

- Tutorial dapat diikuti dari fresh clone.
- Semua langkah punya perintah dan expected output.
- Ada error handling dan troubleshooting.
- Ada bukti before/after.
- Semua anggota punya bagian presentasi.

### 9.7 Kolaborasi

- Weekly sync 30 menit: gate berikutnya, blocker, progres data, metrik training, status demo, dokumentasi.
- Gunakan GitHub Issues/Projects sesuai [bagian 11.1](#111-progress-tracking-di-repositori).
- Setiap task punya owner, gate, acceptance criteria, dan path artefak.
- Branch per fitur; PR minimal direview satu anggota lain.
- Meeting notes di `docs/meetings/YYYY-MM-DD.md`.
- Update `docs/PROGRESS.md` setiap Jumat.
- Jangan commit model besar; gunakan Git LFS atau rilis terpisah.
- Jangan commit dataset dengan lisensi tidak jelas.

### 9.8 Handoff antaranggota

Setiap perpindahan tahap wajib punya artefak dan checklist. Jangan hanya mengandalkan pesan chat.

| Dari | Ke | Artefak wajib | Kriteria siap |
|---|---|---|---|
| A1 → A2 | Data → ML | `train.jsonl`, `valid.jsonl`, `test_indomain.jsonl`, `test_ood.jsonl`, `DATASET_CARD.md`, `SOURCES.md`, statistik | Skrip `prepare_data.py` bisa dijalankan ulang; tidak ada leakage; lisensi tercatat |
| A2 → A3 | ML → Deploy | Adapter/merged model, tokenizer, config, `training_report.md`, `evaluation_report.md`, prompt template | Model bisa di-load; output contoh tersedia; metrik base vs tuned ada |
| A3 → A4 | Deploy → QA | `app.py`, `Modelfile`, `requirements.txt`, screenshot, latency, known bugs | UI berjalan lokal; base vs tuned tampil; fresh clone berhasil |
| A4 → All | QA → Final | Test report, human eval, tutorial, troubleshooting, checklist rubrik | Semua acceptance criteria terpenuhi; tidak ada blocker kritis |

Template handoff disimpan di `docs/handoffs/`:

```text
docs/handoffs/
├── G0-data-to-ml.md
├── G1-baseline-to-eval.md
├── G2-model-to-deploy.md
├── G3-deploy-to-qa.md
└── G4-final-signoff.md
```

Isi minimal setiap handoff:

```markdown
# Handoff G0 — Data ke ML

- Tanggal:
- Owner:
- Reviewer:
- Status: PASS / FAIL
- Artefak:
- Acceptance criteria:
  - [ ] ...
- Known issues:
- Keputusan:
- Next owner:
```

### 9.9 Definition of Ready dan Definition of Done

**Definition of Ready (DoR)** — task boleh mulai jika:

- [ ] Owner jelas.
- [ ] Input/dependency tersedia.
- [ ] Acceptance criteria jelas.
- [ ] Artefak output ditentukan.
- [ ] Gate sebelumnya sudah lulus atau task ditandai `PREP`.

**Definition of Done (DoD)** — task selesai jika:

- [ ] Artefak ada di path yang disepakati.
- [ ] Acceptance criteria terpenuhi.
- [ ] Sudah direview minimal satu anggota lain.
- [ ] Test/smoke run dijalankan.
- [ ] Dokumentasi terkait diperbarui.
- [ ] `docs/PROGRESS.md` diperbarui.
- [ ] Issue GitHub ditutup.

---

## 10. Timeline Kerja

> Timeline contoh 6 minggu. Sesuaikan dengan tenggat resmi.

| Minggu | Gate | Fokus | Data | ML | Deploy | Writer/QA |
|---|---|---|---|---|---|---|
| 1 | — | Setup & audit data | Unduh, cek lisensi, statistik awal | Setup environment, baseline base | Riset Ollama/UI | Susun outline tutorial & test plan |
| 2 | **G0** | Dataset siap | Cleaning, anotasi, split, dataset card | Baseline dictionary | Prototipe UI dengan data dummy | Dokumentasi dataset |
| 3 | **G1** | Training v1 | Finalisasi train/valid | QLoRA v1, log loss | UI dummy | Dokumentasi training |
| 4 | **G2** | Evaluasi & model final | Audit leakage | Error analysis, QLoRA v2, export | Integrasi model | Human eval |
| 5 | **G3** | Deployment siap | Dataset card final | Model card | Demo final, benchmark | Tutorial lengkap, troubleshooting |
| 6 | **G4** | QA & finalisasi | Arsip data | Dukungan teknis | Uji fresh clone | Video/slide, presentasi, cek rubrik |

Aturan timeline:

- Gate direview di akhir minggu yang ditentukan.
- Pekerjaan final di hilir tidak dimulai sebelum gate lulus.
- Pekerjaan persiapan boleh berjalan paralel dan ditandai `PREP`.
- Buffer: sisakan 2–3 hari sebelum deadline untuk perbaikan.

---

## 11. Struktur Repositori

```text
bakuin/
├── README.md
├── AGENTS.md
├── CONTRIBUTING.md
├── PROJECT_STATE.yaml
├── Makefile
├── CHANGELOG.md
├── requirements.txt
├── .env.example
├── .gitignore
├── .github/
│   ├── CODEOWNERS
│   ├── ISSUE_TEMPLATE/
│   │   ├── task.md
│   │   └── bug.md
│   └── PULL_REQUEST_TEMPLATE.md
├── data/
│   ├── SOURCES.md
│   ├── DATASET_CARD.md
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   │   ├── train.jsonl
│   │   ├── valid.jsonl
│   │   ├── test_indomain.jsonl
│   │   └── test_ood.jsonl
│   └── lexicon/
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_baseline.ipynb
│   ├── 03_finetune_qlora.ipynb
│   └── 04_evaluation.ipynb
├── src/
│   ├── prepare_data.py
│   ├── baseline_dictionary.py
│   ├── train_qlora.py
│   ├── evaluate.py
│   ├── export_gguf.py
│   └── app.py
├── configs/
│   └── qlora_qwen3b.yaml
├── prompts/
│   ├── system_id.txt
│   ├── few_shot.json
│   └── README.md
├── schemas/
│   ├── dataset.schema.json
│   └── model_output.schema.json
├── tests/
│   ├── test_data_schema.py
│   ├── test_prompt_format.py
│   └── smoke_test.py
├── models/
│   └── .gitkeep
├── demo/
│   ├── Modelfile.base
│   └── Modelfile.tuned
├── docs/
│   ├── PROGRESS.md
│   ├── DATA_CONTRACT.md
│   ├── GLOSSARY.md
│   ├── tutorial.md
│   ├── architecture.md
│   ├── deployment.md
│   ├── evaluation.md
│   ├── experiments.md
│   ├── decisions.md
│   ├── tasks/
│   │   ├── T-001-dataset-audit.md
│   │   ├── T-002-cleaning.md
│   │   └── TEMPLATE.md
│   ├── handoffs/
│   │   ├── G0-data-to-ml.md
│   │   ├── G1-baseline-to-eval.md
│   │   ├── G2-model-to-deploy.md
│   │   ├── G3-deploy-to-qa.md
│   │   └── G4-final-signoff.md
│   ├── meetings/
│   └── images/
├── reports/
│   ├── training_report.md
│   ├── evaluation_report.md
│   └── human_eval.csv
└── video/
    └── link.md
```

Aturan repo:

- `AGENTS.md` adalah sumber aturan utama untuk semua AI; file pointer tool lain hanya mengarah ke sana.
- `PROJECT_STATE.yaml` diperbarui saat gate berubah, bukan setiap commit.
- `models/` dan file GGUF masuk `.gitignore`.
- Dataset dengan lisensi tidak jelas tidak di-commit mentah.
- Prompt disimpan di `prompts/`, bukan di-hardcode di script.
- Schema data dan output disimpan di `schemas/` dan harus lulus `tests/`.
- Screenshot disimpan di `docs/images/`.
- README utama memuat quickstart dan link ke dokumen detail.

### 11.1 Progress tracking di repositori

Agar semua anggota bisa melihat **selesai / sedang berjalan / belum mulai**, gunakan tiga lapis:

| Lapis | Lokasi | Fungsi |
|---|---|---|
| Board operasional | GitHub Projects | Status real-time per task |
| Snapshot mingguan | `docs/PROGRESS.md` | Rekap untuk semua anggota dan bukti rubrik |
| Keputusan gate | `docs/handoffs/Gx-*.md` | Bukti handoff dan sign-off |

**Satu sumber kebenaran:** GitHub Projects untuk status harian; `docs/PROGRESS.md` adalah snapshot yang diperbarui setiap Jumat. Jangan membuat status terpisah di banyak tempat.

#### Status yang dipakai

| Status | Arti |
|---|---|
| `BELUM` | Belum masuk tahap pengerjaan |
| `PREP` | Persiapan paralel; belum final, menunggu gate |
| `SEDANG` | Sedang dikerjakan |
| `REVIEW` | Menunggu review anggota lain |
| `SELESAI` | Acceptance criteria terpenuhi dan artefak ada |
| `BLOCKED` | Terhambat; butuh keputusan atau artefak lain |

#### Kolom GitHub Projects

```text
Backlog → Ready → In Progress → Review → Done
                         ↘ Blocked
```

Label yang disarankan:

```text
role:data
role:ml
role:deploy
role:qa
gate:G0
gate:G1
gate:G2
gate:G3
gate:G4
status:belum
status:prep
status:sedang
status:review
status:selesai
status:blocked
```

Milestone: `G0 Dataset`, `G1 Training v1`, `G2 Model Final`, `G3 Deployment`, `G4 Final`.

#### Template `docs/PROGRESS.md`

```markdown
# Progress Proyek BAKUIN

Terakhir diperbarui: YYYY-MM-DD
Oleh: [Nama]

## Ringkasan Gate

| Gate | Owner | Status | Bukti | Reviewer | Tanggal |
|---|---|---|---|---|---|
| G0 Dataset | A1 | BELUM | - | - | - |
| G1 Training v1 | A2 | BELUM | - | - | - |
| G2 Model final | A2 | BELUM | - | - | - |
| G3 Deployment | A3 | BELUM | - | - | - |
| G4 QA & docs | A4 | BELUM | - | - | - |

## Task

| ID | Task | Owner | Gate | Status | Artefak | Blocker | Update |
|---|---|---|---|---|---|---|---|
| T-001 | Unduh dan audit dataset | A1 | G0 | SEDANG | `data/SOURCES.md` | - | 2026-01-01 |
| T-002 | Cleaning dan dedup | A1 | G0 | BELUM | `data/processed/` | - | - |
| T-003 | Setup environment | A2 | G1 | SELESAI | `docs/experiments.md` | - | 2026-01-01 |
| T-004 | UI mock | A3 | G3 | PREP | `demo/mock.png` | - | 2026-01-01 |
| T-005 | Test plan | A4 | G4 | PREP | `docs/evaluation.md` | - | 2026-01-01 |
```

#### Aturan update

1. Setiap task harus punya issue GitHub dengan owner, gate, acceptance criteria, dan path artefak.
2. Setiap Jumat, owner memperbarui status di board dan `docs/PROGRESS.md`.
3. Task tidak boleh `SELESAI` tanpa link artefak dan review.
4. Jika `BLOCKED`, tulis penyebab, siapa yang bisa membuka, dan target resolusi.
5. Gate review dilakukan di akhir minggu; hasilnya ditulis di `docs/handoffs/`.
6. README utama menampilkan link ke `docs/PROGRESS.md` dan board.

#### Cara anggota melihat progress

1. Buka GitHub Projects, filter `gate:G0` atau `role:data`.
2. Buka `docs/PROGRESS.md` untuk ringkasan dan blocker.
3. Buka `docs/handoffs/` untuk melihat gate mana yang sudah lulus.
4. Cek issue yang di-assign ke dirinya.
5. Weekly sync membahas hanya `BLOCKED`, `REVIEW`, dan gate berikutnya.

Dengan cara ini, pertanyaan “sudah sampai mana?” tidak dijawab lewat chat, tetapi lewat board dan file yang bisa dilihat semua anggota.

### 11.2 Kesiapan vibe coding multi-model

Struktur sebelumnya **cukup untuk manusia, tetapi belum optimal untuk beberapa AI berbeda**. AI tidak otomatis tahu konteks, aturan, file mana yang boleh diubah, atau perintah apa yang harus dijalankan. Tanpa panduan eksplisit, setiap model akan menebak dan gaya kodenya akan berbeda.

Prinsip yang harus dipenuhi:

| Prinsip | Arti |
|---|---|
| **Self-describing** | Repo menjelaskan dirinya lewat `AGENTS.md`, README, dan task file |
| **Deterministic** | Perintah training/evaluasi selalu sama, tidak menebak |
| **Bounded** | Setiap task punya file yang boleh diubah dan yang read-only |
| **Stateful** | Status gate dan task bisa dibaca dari file, bukan dari chat |
| **Guarded** | Data uji, data frozen, secrets, dan model weights dilindungi |
| **Handoff-friendly** | Setiap sesi AI meninggalkan catatan perubahan dan langkah berikutnya |

#### File tambahan untuk AI

| File | Fungsi |
|---|---|
| `AGENTS.md` | **Pintu masuk utama AI**: ringkasan proyek, urutan baca, perintah, aturan, ownership, guardrails |
| `CONTRIBUTING.md` | Konvensi kode, commit, branch, review, dan larangan |
| `PROJECT_STATE.yaml` | State mesin: gate aktif, owner, task berikutnya, path frozen, perintah |
| `Makefile` | Perintah deterministik: `make data`, `make train`, `make eval`, `make app`, `make check` |
| `CHANGELOG.md` | Ringkasan perubahan per gate |
| `.env.example` | Contoh environment variable tanpa secrets |
| `.github/CODEOWNERS` | Menentukan reviewer/owner per folder |
| `prompts/` | System prompt dan few-shot; jangan hardcode di script |
| `schemas/` | JSON Schema untuk dataset dan output model |
| `tests/` | Smoke test dan validasi schema |
| `docs/DATA_CONTRACT.md` | Kontrak field, tipe, invariant, dan aturan split |
| `docs/GLOSSARY.md` | Definisi istilah proyek: gate, baku, slang, OOD, frozen |
| `docs/tasks/` | Task packet per pekerjaan; AI hanya membaca task yang relevan |

#### Urutan baca wajib untuk AI

Setiap model — ChatGPT, Claude, Gemini, Cursor, Copilot, atau lainnya — harus membaca dengan urutan:

1. `AGENTS.md`
2. `README.md`
3. `PROJECT_STATE.yaml` dan `docs/PROGRESS.md`
4. Task packet di `docs/tasks/T-xxx.md`
5. `docs/DATA_CONTRACT.md` dan schema terkait
6. File kode/data yang relevan
7. Jalankan `make check`
8. Update progress dan handoff setelah selesai

Jangan meminta AI membaca seluruh repo sekaligus. Beri task packet yang sempit.

#### Template task packet

````markdown
# T-002 — Cleaning dan deduplikasi dataset

- Gate: G0
- Owner: A1
- Status: BELUM
- Dependency: T-001 selesai

## Tujuan
Menghasilkan data interim yang bersih dan siap dianotasi.

## File yang boleh diubah
- `src/prepare_data.py`
- `data/interim/`
- `docs/tasks/T-002-cleaning.md`

## File read-only
- `data/raw/`
- `data/processed/`
- `prompts/system_id.txt`

## Input
- `data/raw/stif/`
- `data/raw/parallel/`

## Output
- `data/interim/stif_pairs.csv`
- `data/interim/parallel_pairs.jsonl`
- laporan statistik di `reports/`

## Acceptance criteria
- [ ] Tidak ada duplikat exact
- [ ] Tidak ada PII
- [ ] Jumlah pasangan dilaporkan
- [ ] `make check` lulus

## Perintah
```bash
make data
make check
```

## Known issues
- Parallel corpus mengandung pasangan yang hanya berbeda kapitalisasi.

## Handoff
- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
````

#### Aturan sesi AI

Sebelum mengubah kode:

- Baca `AGENTS.md` dan task packet.
- Tulis rencana singkat di task/issue.
- Cek branch dan status Git.
- Jangan mengubah file di luar daftar “file yang boleh diubah”.

Saat mengerjakan:

- Buat perubahan sekecil mungkin.
- Jangan mengubah data uji atau data frozen.
- Jangan mengarang hasil evaluasi.
- Jangan menambahkan dependency tanpa memperbarui `requirements.txt`.
- Jangan menyimpan secrets atau data pribadi.

Setelah selesai:

- Jalankan `make check` dan smoke test.
- Update `docs/PROGRESS.md` dan `PROJECT_STATE.yaml` jika gate berubah.
- Update `CHANGELOG.md`.
- Tulis handoff: apa yang berubah, apa yang belum, blocker, perintah yang dijalankan.
- Buka PR dengan checklist.

#### Mencegah konflik antar-AI

- Satu task = satu branch = satu owner.
- Gunakan `CODEOWNERS`; AI tidak boleh merge file milik role lain tanpa review.
- Jangan biarkan dua AI mengedit file yang sama bersamaan.
- Pecah pekerjaan menjadi PR kecil.
- File generated (`models/`, `reports/`) tidak diedit manual; hasilkan lewat script.
- Data `processed/` dan test set dianggap **frozen** setelah gate G0.
- Perubahan schema harus memperbarui `schemas/` dan `DATA_CONTRACT.md` dalam PR yang sama.

#### Contoh `PROJECT_STATE.yaml`

```yaml
project: bakuin
current_gate: G0
gate_status: in_progress
owner: A1
next_task: T-002
frozen_paths:
  - data/processed/
  - prompts/system_id.txt
  - data/processed/test_ood.jsonl
commands:
  prepare: python src/prepare_data.py
  baseline: python src/baseline_dictionary.py
  train: python src/train_qlora.py --config configs/qlora_qwen3b.yaml
  eval: python src/evaluate.py
  app: streamlit run src/app.py
  check: pytest -q
```

Update file ini hanya saat gate berubah atau task berpindah owner, bukan setiap commit.

Catatan Windows: jika `make` tidak tersedia, sediakan `scripts/run.ps1` atau dokumentasikan perintah Python langsung di README. AI harus memakai perintah yang benar-benar ada, bukan menebak.

#### File pointer untuk tool tertentu

Jika tool AI membutuhkan file khusus, buat pointer yang isinya hanya mengarah ke `AGENTS.md`, bukan menduplikasi aturan:

```text
CLAUDE.md
GEMINI.md
.github/copilot-instructions.md
.cursor/rules/project.mdc
```

Contoh isi:

```markdown
Baca `AGENTS.md` sebagai sumber aturan utama. Jangan menyalin aturan di sini.
```

Dengan struktur ini, anggota dengan model AI berbeda tetap membaca konteks yang sama, menjalankan perintah yang sama, dan meninggalkan jejak yang bisa dilanjutkan.

---

## 12. Dokumentasi dan Media Publikasi

### 12.1 Struktur tutorial

1. **Cover & ringkasan** — judul, anggota, demo GIF/screenshot.
2. **Latar belakang** — masalah slang dan tujuan.
3. **Arsitektur** — diagram alur data dan model.
4. **Prasyarat** — hardware, OS, Python, CUDA/Ollama.
5. **Instalasi** — clone, venv, dependensi.
6. **Dataset** — sumber, lisensi, schema, cleaning, anotasi, split.
7. **Baseline** — kamus dan base model.
8. **Fine-tuning** — QLoRA, config, log, kurva loss.
9. **Evaluasi** — metrik, hasil, error analysis.
10. **Export** — merge, GGUF, kuantisasi.
11. **Deployment** — Ollama, Streamlit.
12. **Demo before/after** — prompt dan screenshot.
13. **Troubleshooting** — OOM, chat template, GGUF, Ollama, UI.
14. **Keterbatasan & etika** — bias, privasi, slang berubah.
15. **Referensi**.
16. **Lampiran** — prompt, config, contoh data, log.

### 12.2 Media publikasi

Pilih minimal dua:

- [ ] `README.md` komprehensif di GitHub.
- [ ] Laporan PDF.
- [ ] Video demo 5–8 menit.
- [ ] Slide presentasi.
- [ ] Artikel blog/Medium.

Rekomendasi: **README + PDF + video**. Video memperlihatkan:

1. Masalah dan contoh input.
2. Dataset dan arsitektur.
3. Training singkat.
4. Demo base vs tuned.
5. Kesimpulan dan keterbatasan.

### 12.3 Bukti visual yang wajib

- Diagram arsitektur.
- Screenshot dataset dan statistik.
- Screenshot training/loss curve.
- Screenshot Ollama CLI.
- Screenshot UI base vs tuned.
- Tabel hasil evaluasi.

---

## 13. Pemetaan ke Rubrik Penilaian

| Kriteria | Bobot | Yang dinilai | Bukti yang harus disiapkan |
|---|---:|---|---|
| Kualitas & struktur dokumen tutorial | 25% | Terstruktur, arsitektur, replikasi, screenshot, error handling | `docs/tutorial.md`, diagram, screenshot, troubleshooting, video |
| Persiapan & preprocessing dataset | 20% | Dataset bersih, format benar, jumlah memadai, analisis | `data/processed/*.jsonl`, dataset card, statistik, panduan anotasi, lisensi |
| Proses fine-tuning & teknis AI | 25% | Training berhasil, loss logis, parameter tepat, log/kurva | Config QLoRA, log training, kurva loss, tabel hyperparameter, baseline, error analysis |
| Deployment & demo sistem | 20% | Lokal, responsif, perbedaan output nyata | Ollama, UI, screenshot, latency, tabel before/after |
| Kontribusi & kerja kelompok | 10% | Peran jelas, kontribusi merata, terbukti saat presentasi | RACI, commit history, `docs/PROGRESS.md`, gate sign-off, meeting notes, pembagian presentasi |

### 13.1 Strategi memaksimalkan setiap kriteria

**Dokumen tutorial (25%)**

- Tulis dari sudut pandang orang yang belum pernah menjalankan proyek.
- Setiap langkah punya perintah, output yang diharapkan, dan screenshot.
- Sertakan error umum dan solusinya.
- Jelaskan arsitektur, bukan hanya langkah copy-paste.
- Sertakan batasan dan alasan desain.

**Dataset (20%)**

- Tunjukkan proses cleaning, bukan hanya hasil akhir.
- Sertakan statistik dan contoh sebelum/sesudah.
- Jelaskan lisensi dan etika.
- Tunjukkan split dan anti-leakage.
- Lampirkan panduan anotasi.

**Fine-tuning (25%)**

- Tampilkan kurva loss train/validation.
- Jelaskan LoRA rank/alpha dan alasan pemilihan.
- Bandingkan base, kamus, dan tuned.
- Lakukan error analysis dan iterasi v2.
- Simpan log yang bisa diverifikasi.

**Deployment (20%)**

- Demo lokal yang benar-benar berjalan.
- Side-by-side base vs tuned.
- Ukur latency dan catat hardware.
- Sertakan screenshot dan perintah reproduksi.
- Uji dari fresh clone.

**Kontribusi (10%)**

- RACI dan job desk jelas.
- Commit history menunjukkan kontribusi.
- Meeting notes.
- Semua anggota bicara saat presentasi.
- Tunjukkan artefak masing-masing.

---

## 14. Manajemen Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Dataset tidak cukup | Model lemah | Gunakan STIF + parallel corpus + augmentasi; target 2.500 |
| Data noisy | Metrik rendah | Filter, dedup, anotasi ulang |
| Lisensi tidak jelas | Repo bermasalah | Commit skrip/link, bukan data mentah; gunakan MIT/CC BY |
| Overfit domain CS | Gagal di media sosial | Campur domain; test OOD |
| Base model sudah bagus | Before/after tidak terlihat | Test set sulit, ambiguitas, regional, code-switching |
| VRAM tidak cukup | Training gagal | 3B QLoRA, seq 1024, gradient checkpointing |
| Loss tidak turun | Model gagal | Cek chat template, masking, LR, data |
| UI/demo macet | Nilai deployment turun | Uji fresh clone; fallback CLI |
| Waktu mepet | Tidak selesai | MVP lebih awal; buffer 2–3 hari |
| Kontribusi tidak merata | Nilai kelompok turun | RACI, weekly sync, issue board |

---

## 15. Checklist Final

### Dataset

- [ ] Semua sumber tercatat dan disitasi.
- [ ] Lisensi jelas per sumber.
- [ ] Tidak ada PII.
- [ ] Tidak ada duplikat lintas split.
- [ ] JSONL valid.
- [ ] Dataset card lengkap.
- [ ] Statistik dan contoh ada.

### Training

- [ ] Config tersimpan.
- [ ] Log training tersimpan.
- [ ] Kurva loss ada.
- [ ] Baseline base dan kamus ada.
- [ ] Evaluasi in-domain dan OOD ada.
- [ ] Error analysis ada.
- [ ] Model card ada.

### Deployment

- [ ] GGUF berjalan di Ollama.
- [ ] UI berjalan lokal.
- [ ] Base vs tuned tampil.
- [ ] Screenshot ada.
- [ ] Latency tercatat.
- [ ] Fresh clone berhasil.

### Dokumentasi

- [ ] Tutorial step-by-step.
- [ ] Arsitektur.
- [ ] Screenshot tiap tahap.
- [ ] Troubleshooting.
- [ ] Keterbatasan.
- [ ] Referensi.
- [ ] Video/slide.
- [ ] README utama rapi.

### Kelompok

- [ ] RACI.
- [ ] Commit history.
- [ ] Meeting notes.
- [ ] Pembagian presentasi.
- [ ] Semua anggota bisa menjelaskan bagiannya.
- [ ] GitHub Projects berisi status terbaru.
- [ ] `docs/PROGRESS.md` final dan sinkron dengan board.
- [ ] Semua gate G0–G4 punya file handoff dan sign-off.
- [ ] Tidak ada task `SELESAI` tanpa artefak dan review.

---

## 16. Lampiran Teknis

### 16.1 Perintah awal

```bash
git clone <URL_REPO>
cd bakuin
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/WSL
source .venv/bin/activate

pip install -r requirements.txt
```

### 16.2 Contoh `requirements.txt`

```text
torch
transformers
datasets
accelerate
peft
trl
bitsandbytes
sentencepiece
protobuf
scikit-learn
pandas
streamlit
requests
evaluate
bert-score
```

### 16.3 Prompt template

```text
Anda adalah penerjemah bahasa Indonesia informal ke bahasa Indonesia baku.
Aturan:
1. Pertahankan makna asli.
2. Jangan menambah informasi.
3. Pertahankan nama orang, tempat, produk, angka, dan tautan.
4. Gunakan bahasa Indonesia baku yang natural.
5. Jangan mempertahankan kata slang jika ada padanan baku.

Teks informal:
{input}

Terjemahan baku:
```

### 16.4 Format evaluasi

Simpan `reports/eval_predictions.csv`:

```csv
id,input,reference,base_output,tuned_output,dictionary_output,chrf_base,chrf_tuned,correct_base,correct_tuned,notes
```

### 16.5 Troubleshooting yang harus didokumentasikan

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| CUDA OOM | Sequence/batch terlalu besar | Turunkan seq, batch, gradient checkpointing |
| Loss tidak turun | Chat template/masking salah | Cek format, label mask, LR |
| Output mengulang | Overfit/data kecil | Tambah data, kurangi epoch |
| GGUF gagal | Adapter belum di-merge | Merge lalu convert |
| Ollama tidak menemukan model | Modelfile/path salah | Cek `ollama list`, path GGUF |
| UI tidak connect | Ollama tidak berjalan | Jalankan `ollama serve` |
| Unicode rusak | Encoding | Gunakan UTF-8 |

### 16.6 Referensi

- Panduan Proyek 2 — Local LLM, CAK4KBB3 2026-1.
- [STIF-Indonesia](https://github.com/haryoa/stif-indonesia)
- [IndoCollex](https://github.com/haryoa/indo-collex)
- [Parallel corpus for lexical normalization](https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization)
- [Kamus Alay](https://github.com/nasalsabila/kamus-alay)
- [NLP Bahasa Resources](https://github.com/louisowen6/NLP_bahasa_resources)
- [Qwen2.5](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct)
- [Ollama](https://ollama.com/)
- [Streamlit](https://streamlit.io/)

---

**Catatan akhir:** dokumen ini menekankan bukti, bukan klaim. Setiap nilai rubrik harus punya artefak yang bisa dilihat: file data, log training, kurva, screenshot, tabel evaluasi, dan tutorial yang benar-benar bisa dijalankan.
