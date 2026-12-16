# Slide Presentasi BAKUIN (Revisi) — Kelompok Ethereal

> **Presentasi & Demo Live:** 17 Desember 2026 · **Mata Kuliah:** CAK4KBB3 2026-1  
> **Metode:** Waterfall 4 Tahap Berurutan (`A1 → A2 → A3 → A4`)  
> **File Presentasi:** [`video/slides_revisi.pptx`](slides_revisi.pptx) · **PDF Siap Tampil:** [`video/slides_revisi.pdf`](slides_revisi.pdf)

---

## Slide 1 — Judul & Tim (`A4 · Muhammad Rafiq Abdurrasyid`)
- **BAKUIN:** Penerjemah Bahasa Gaul ke Bahasa Indonesia Baku Berbasis **Local LLM** (`Qwen2.5-3B-Instruct + QLoRA`)
- **Kelompok Ethereal:**
  - **A1 · Data Engineer:** Samuel Aaron (`103012580024`)
  - **A2 · ML / Fine-Tuning:** Marthin M. Tambunan (`103012580055`)
  - **A3 · Deployment & UI:** Hafiz Fajar Ramadhan (`103012430027`)
  - **A4 · Tech Writer & QA:** Muhammad Rafiq A. (`103012400240`)

---

## Slide 2 — Masalah & Tujuan BAKUIN (`A4 · Muhammad Rafiq Abdurrasyid`)
- **Mengapa Kamus Kata & Base LLM Belum Cukup?**
  1. **Ambiguitas Konteks:** kata `min` bisa berarti *admin* (CS) atau *kurang 1* (`min 1` di gaming); kamus kata tidak mengenal konteks.
  2. **Singkatan & Reduplikasi Ekstrem:** `gw, gak, nyampe2, pdhl, sm org` sangat bervariasi.
  3. **Code-Switching Bahasa Inggris:** istilah Inggris (`story, error, lag, ping`) bercampur di tengah kalimat informal Indonesia.
  4. **Instruction Drift pada Base LLM:** tanpa fine-tuning, model umum sering membalas pesan user alih-alih menerjemahkannya.
- **Tujuan BAKUIN:** Baku & Natural · Makna & Entitas Utuh · 100% Lokal & Cepat (`< 1` detik via Ollama `Q4_K_M` + Streamlit).

---

## Slide 3 — Alur Kerja BAKUIN (`A1 · Samuel Aaron`)
- **Alur Data Mentah → Aplikasi Lokal:**
  1. `01 · A1 (G0)` **Data Prep** → `v1.1-mit-clean` (2.359 pasang)
  2. `02 · A2 (G1)` **QLoRA Train** → Adapter v1 (`val_loss 0,4879`)
  3. `03 · A2 (G2)` **Eval & Merge** → `merged/` `bfloat16` (~6,17 GB Drive)
  4. `04 · A3 (G3)` **Export GGUF** → GGUF `Q4_K_M` (`1,797 GiB`)
  5. `05 · A3 (G3)` **Ollama + UI** → `localhost:8501` (`0,27–0,66` dtk)
- **Kontrak Satu Prompt (`prompts/system_id.txt`):** *frozen* di semua tahap (`temperature=0`).
- **Alur Waterfall (`G0 → G4`):** tiap tahap dicek lewat `pytest`, checksum, dan handoff di `docs/handoffs/`.

---

## Slide 4 — Persiapan Dataset `v1.1-mit-clean` (`A1 · Samuel Aaron`)
- **Ringkasan:** **2.359** Pasangan Data Bersih · **100% MIT** · **3.506** Entri Kamus Slang · **0** Kebocoran Lintas Split.
- **Distribusi 4 Split (`data/processed/`):** `train` 1.727 (`73,2%`), `test_indomain` 342 (`14,5%`), `valid` 190 (`8,1%`), `test_ood` 100 (`4,2%`: 50 Kampus + 50 Gaming).
- **Audit Lisensi:** 410 baris `parallel-corpus` (non-MIT) dieksklusi penuh pasca-audit A2.
- **Pembersihan Data (`prepare_data.py`):** 47 PII/kontak, 31 resi/invoice, 46 mismatch angka, 113 identik/Inggris, deduplikasi exact + Jaccard 3-gram $\ge 0{,}90$.

---

## Slide 5 — Fine-Tuning QLoRA (`v1` vs `v2`) (`A2 · Marthin M. Tambunan`)
- **Konfigurasi (Colab NVIDIA L4 · `bfloat16`):** `Qwen2.5-3B-Instruct`, 4-bit NF4 (double quant), LoRA `r=16, α=32, dropout 0,05`, *assistant-only loss masking*, batas 512 token (0 truncation).
- **Seleksi Valid (`n = 190`):**
  - **QLoRA v1 (Terpilih — 3 epoch, LR `2e-4`, `ckpt-200`):** `val_loss 0,4879`, **`chrF++ 75,85`**, `BLEU 53,42`, **`BERTScore F1 0,9196`**.
  - **QLoRA v2 (1 epoch, LR `1e-4`):** `val_loss 0,5150`, `chrF++ 75,38`, `BLEU 53,78`, `BERTScore F1 0,9158`.
- **Visual:** `docs/images/loss_v1.png` & `docs/images/loss_v2.png`.

---

## Slide 6 — Hasil Test Final (`n = 442`) & Error Analysis (`A2 · Marthin M. Tambunan`)
- **In-Domain CS (`n = 342`):** Tuned v1 **`73,39` chrF++** (`+32,52 vs Base`), BLEU `51,29`, BERTScore F1 `0,9041`.
- **OOD Agregat (`n = 100`):** Tuned v1 **`44,25` chrF++** (`+3,63 vs Base`) — Kampus `54,71`, Gaming `33,76`.
- **Error Analysis Valid (`190/190`):** `OK=50`, `E3 Over-Formal=0`, `E5=79` (campur kode CS bawaan STIF: `dm/login/cashback`), `E7=73` (tata bahasa), `E1=55` (slang tersisa), `E2=32` (makna bergeser), `E4/E8/E6=8/3/2`.

---

## Slide 7 — GGUF `Q4_K_M`, Ollama & UI Streamlit (`A3 · Hafiz Fajar Ramadhan`)
- **Metrik Lokal (RTX 3050 6GB):** `1,797 GiB` GGUF `Q4_K_M` (−70%) · `0,27–0,66s` latensi warm · `71–73 tok/s`.
- **1. Konversi & Kuantisasi (`llama.cpp`):** model `merged` (6,17 GB) & base Qwen 3B dikompres ke `Q4_K_M` via Colab CPU dengan verifikasi SHA-256 100%.
- **2. Ollama Lokal (`v0.40.22`):** model base dan fine-tuned dimuat via Ollama dengan format percakapan & prompt identik, dijalankan konsisten agar perbandingan adil.
- **3. UI Streamlit (`src/app.py`):** perbandingan Base vs Fine-tuned, 4 contoh cepat, highlight perubahan kata, dan waktu respons (100% lokal).
- **Visual:** `docs/images/ui_demo_side_by_side.png`.

---

## Slide 8 — Bukti *Before / After* (`A3 · Hafiz Fajar Ramadhan`)
1. **Customer Service:** `"min paket saya dr kemaren blm nyampe2, pdhl di resi tulisannya udah diterima sm org"`
   - Base (Salah Peran CS): *"Maaf Pak, paket pesanan Anda belum sampai seperti yang tertera di resi pengiriman..."*
   - Tuned BAKUIN (Akurat): *"Admin, paket saya dari kemarin belum sampai, padahal di resi tulisannya sudah diterima oleh pihak lain."*
2. **Gaming OOD (`ood-0005`):** `"sinyal di kosan lagi lag parah nih, ping gw merah mulu wak"`
   - Base (Halusinasi GPS): *"...Sinyal GPS kamu mati total, ya?"*
   - Tuned BAKUIN (Makna Terjaga): *"Sinyal di kosan lagi lambat parah. Ping saya merah terus."*
3. **Contoh Kegagalan (OOD `ood-0001`):** `"ayo mabar skrng, masih min 1 mau push rank nich"` → Tuned: `"...masih admin 1 mau push rank."` *(Bias domain latih 100% CS: `min → admin`).*

---

## Slide 9 — Testing, Dokumentasi & Kolaborasi (`A4 · Muhammad Rafiq Abdurrasyid`)
- **Testing Otomatis:** `97 Passed, 35 Skipped` (`pytest -q`) — memvalidasi schema dataset, prompt frozen, Modelfile, ekspor GGUF, dan UI Streamlit.
- **Dokumentasi:** Panduan Replikasi (`docs/tutorial.md`, `docs/tutorial.pdf`, `docs/deployment.md`).
- **Human Evaluation (`T-008`):** 40 sampel *stratified* di `reports/human_eval.csv` (2 penilai, skala 1–5: Adequacy, Fluency, Formality).
- **Kolaborasi Tim:** Gate `G0–G3 PASS` (satu task = satu branch = satu PR) dengan handoff, changelog, dan log prompting.

---

## Slide 10 — Keterbatasan & Rencana Finalisasi (`18–24 Des`) (`A4 · Muhammad Rafiq Abdurrasyid`)
- **Keterbatasan Model:** Bias domain latih 100% CS · *Unseen slang* (`dospem, tb tb, ngeblink`) dipertahankan · Lisensi bobot `Qwen2.5-3B-Instruct` nonkomersial (*Qwen Research License*).
- **Rencana Finalisasi (`18–24 Des`):**
  1. Lengkapi Human Eval 2 penilai (`reports/human_eval.csv` + Cohen's κ).
  2. Tangkapan layar Ollama CLI ke `docs/images/`.
  3. Merekam video demo, menautkan URL di `video/link.md`, lalu menutup **Gate G4 PASS**.

---

## Slide 11 — Terima Kasih
- **Terima Kasih — Sesi Demo Live Lokal & Tanya Jawab**
- `streamlit run src/app.py → http://localhost:8501`
- Kelompok Ethereal (`A1` Samuel Aaron · `A2` Marthin M. Tambunan · `A3` Hafiz Fajar Ramadhan · `A4` Muhammad Rafiq A.).
