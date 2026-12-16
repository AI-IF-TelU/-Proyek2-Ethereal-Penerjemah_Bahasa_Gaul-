# Handoff G2 — Model Final ke Deployment

- Tanggal: 2026-12-15
- Run final: `20261214T101316Z` (Fase 1–4 lengkap)
- Owner: A2 — Marthin M. Tambunan *(penyelesaian review valid 190/190 & eksekusi Colab Fase 2A–4 dibantu A1 — Samuel Aaron)*
- Reviewer: A3 — Hafiz Fajar Ramadhan
- Status: PASS (diverifikasi & diterima oleh A3 pada 2026-12-16; Gate G3 / T-006 dibuka)
- Gate: G2

## Artefak

- **Model merged final (Google Drive, ~6,17 GB, format standar HuggingFace 2-shard `bfloat16` `safetensors`, non-4-bit; total 15 berkas: 14 berkas ter-hash SHA-256 [`12` berkas model/tokenizer + `LICENSE` + `NOTICE`] + `merge_manifest.json`):**
  - <https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing>
  - Path Drive asli: `/content/drive/MyDrive/BAKUIN/T-005/20261214T101316Z/merged`
- **Base model referensi (untuk `bakuin-base-q4_k_m.gguf` pada T-006):**
  - `Qwen/Qwen2.5-3B-Instruct`, revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`
- **Laporan evaluasi & hasil test final:**
  - `reports/evaluation_report.md` *(laporan final kanonik T-005)*
  - `reports/eval_predictions.csv` (442 baris gabungan: `342 test_indomain` + `100 test_ood`)
  - `reports/t005-final/` (43 berkas bukti audit Fase 1–4: `notebook_environment.json`, `valid-v1`, review 190/190, `v2-rationale.json`, `valid-v1-reviewed`, `valid-v2`, `selection.json`, `selection.lock.json`, `test_indomain-v1`, `test_ood-v1`, `v2/training/loss.png`, dan `merged/merge_manifest.json`, `LICENSE`, `NOTICE`)
  - `reports/t005-valid-v1-review/` (arsip Fase 1 asli, dipertahankan utuh)
- **Implementasi & konfigurasi:** `src/evaluate.py`, `src/finalize_model.py`, `notebooks/02_colab_evaluate_and_merge.ipynb`, `configs/qlora_qwen3b.yaml`.
- **File frozen (tidak diubah):** `data/processed/*.jsonl` (`v1.1-mit-clean`) dan `prompts/system_id.txt`.

## Kontrak inferensi (wajib dijaga A3 pada T-006 & T-007)

- **System prompt:** `prompts/system_id.txt` (SHA-256 `9f69045755a98f0c3e51bafef858bcaf705a3a521e182ac5cec59c7136c447c2`, *frozen*).
- **Format prompt:** **zero-shot ChatML** (`system` + `user` → `assistant`) mengikuti `merged/chat_template.jinja` dengan pemisah turn `<|im_end|>\n<|im_start|>`. **`prompts/few_shot.json` TIDAK digunakan** (memuat contoh OOD dan tidak dipakai saat training maupun evaluasi).
- **Decoding:** **greedy** (`do_sample=False`, ekuivalen `temperature=0`, `num_beams=1`) dengan batas panjang evaluasi `max_new_tokens=128`.

## Ringkasan hasil yang diserahkan

- **Seleksi valid (190 kalimat):** **`v1` terpilih dan dikunci** (`chrF++ 75,85`, `BLEU 53,42`, `BERTScore F1 0,9196`, `val_loss 0,4879`) mengungguli kandidat `v2` (`1 epoch`, `LR 1e-4`: `chrF++ 75,38`, `BLEU 53,78`, `BERTScore F1 0,9158`, `val_loss 0,5150`).
- **Error analysis valid v1 (190/190, 1 penilai: Samuel Aaron, rubrik E5 ketat):** `OK=50`, `E5=79`, `E7=73`, `E1=55`, `E2=32`, `E4=8`, `E8=3`, `E6=2`, `E3=0`.
- **Test final terkunci (442 kalimat):**
  - `test_indomain` (n=342): Tuned v1 `chrF++ 73,39` / `BLEU 51,29` / `BERTScore F1 0,9041` vs Base `40,86` / `9,41` / `0,7788` vs Kamus `64,46` / `34,94` / `0,8354`.
  - `test_ood` (n=100): Tuned v1 `chrF++ 44,25` / `BLEU 19,89` / `BERTScore F1 0,8225` vs Base `40,63` / `16,00` / `0,7996` vs Kamus `39,45` / `14,68` / `0,7578` (`kampus` chrF++ `54,71` vs base `48,25`; `gaming` chrF++ `33,76` vs base `32,77`).
- **Verifikasi merge & reload:** `safe_merge=true`, `quantization=false`, `reloaded_full_model=true`, `generation_matches=true`, `max_abs_logit_difference=0.203125` (`dtype=torch.bfloat16`, `atol=0.25`, `rtol=0.05`).

## Acceptance criteria

- [x] Model bisa di-load (terverifikasi reload penuh dari disk di `reports/t005-final/merged/merge_manifest.json`).
- [x] Evaluasi in-domain (342) dan OOD (100) tersedia lengkap (`reports/eval_predictions.csv` & `reports/evaluation_report.md`).
- [x] Error analysis (E1–E8, 190/190) terdokumentasi dan menjadi dasar kandidat v2.
- [x] Model merged valid beserta `LICENSE`/`NOTICE` Qwen dan siap diekspor ke GGUF `Q4_K_M` oleh A3.

## Known issues & catatan penting untuk A3 / A4

- **Lisensi bobot model:** `Qwen/Qwen2.5-3B-Instruct` memakai **Qwen Research License Agreement** (nonkomersial), bukan MIT meskipun dataset `v1.1-mit-clean` 100% MIT. Tetap sertakan `LICENSE` dan `NOTICE` bersama artefak model.
- **Kalibrasi toleransi `bfloat16`:** batas `atol` `torch.bfloat16` di `src/finalize_model.py` disesuaikan dari `0.1` ke `0.25` (1 ULP `bfloat16` pada skala logit 32 untuk model 36-layer 3B; field persisten di `merge_manifest.json` mencatat `max_abs_logit_difference=0.203125`, `reloaded_full_model=true`, `generation_matches=true`; observasi diagnostik interaktif Colab yang tidak dipersist ke `merge_manifest.json` turut mencatat `mean_abs_diff=0.0314` dan `top1_token_same=true`).
- **Pemisahan human evaluation:** review E1–E8 di T-005 dilakukan 1 penilai manusia dan bukan pengganti *human evaluation* dua penilai (30–50 sampel, skala 1–5) pada T-008 oleh A4.
- **Keterbatasan OOD `gaming`:** *unseen gaming slang* dan *domain shift* (`min 1` → `admin 1`) masih muncul karena data latih berasal dari domain CS; layak disampaikan pada demo/slide sebagai keterbatasan model yang jujur.
- **Heads-up berkas milik A3 (sengaja tidak diubah oleh A2):**
  - `docs/tasks/T-006-export-gguf.md`: masih menuliskan Unsloth (`save_pretrained_gguf`) sebagai jalur utama; artefak `merged/` aktual berformat standar HuggingFace `safetensors` dari `transformers`/`peft`, sehingga konversi sebaiknya memakai **`llama.cpp`** (`convert_hf_to_gguf.py` + `llama-quantize ... Q4_K_M`).
  - `demo/Modelfile.base` & `demo/Modelfile.tuned`:
    - `FROM ./models/gguf/...`: Ollama menyelesaikan path relatif `FROM` terhadap direktori file Modelfile (`demo/`), bukan working directory shell (`cwd`); ubah ke `../models/gguf/...` (atau path absolut) agar `ollama create` menemukan berkas `.gguf`.
    - `TEMPLATE` cabang `.Messages`: penggunaan `{{-` pada tag Go template memangkas newline antara `<|im_end|>` dan `<|im_start|>` (`<|im_end|><|im_start|>`), berbeda dengan `merged/chat_template.jinja` (`<|im_end|>\n<|im_start|>`); disarankan menyelaraskannya agar identik dengan format training/evaluasi.
    - `PARAMETER num_predict 256`: berbeda dari batas evaluasi `max_new_tokens=128` (dan `src/app.py` hanya mengirim `options.temperature=0` sehingga mewarisi `num_predict` dari Modelfile); pertimbangkan menyamakan ke `128` atau catat alasannya di `docs/deployment.md`.
    - `tests/test_prompt_format.py`: saat mengedit kedua Modelfile, pastikan blok `SYSTEM` tetap memuat teks persis `prompts/system_id.txt` dan `PARAMETER stop "<|im_end|>"` tetap ada agar `pytest` (`make check`) lulus.
  - `src/export_gguf.py`: scaffold saat ini masih mencetak binary lama `./quantize` (rilis baru `llama.cpp` memakai `llama-quantize`) dan nama berkas lama `bakuin-q4_k_m.gguf` (seharusnya `bakuin-tuned-q4_k_m.gguf` & `bakuin-base-q4_k_m.gguf`).

## Panduan estafet untuk A3 (T-006 & T-007)

0. **Langkah 0 — Sign-off Gate G2 & persiapan branch:**
   - Pastikan branch `feat/T-005-evaluation` sudah di-merge ke `main` (atau checkout langsung `feat/T-005-evaluation` bila belum sempat di-merge), lalu buat branch baru untuk pekerjaan A3 (mis. `feat/T-006-export-gguf`).
   - Verifikasi tautan Drive `merged/`, `reports/evaluation_report.md`, dan `reports/t005-final/merged/merge_manifest.json`. Jika memenuhi kriteria G2, tandai G2 `PASS` dengan memperbarui berkas status berikut:
     1. `docs/handoffs/G2-model-to-deploy.md`: ubah `Status` menjadi `PASS` dan perbarui bagian `## Keputusan`.
     2. `PROJECT_STATE.yaml`: ubah `current_gate: G3`, `gate_status: in_progress` (`owner: A3`, `next_task: T-006`), dan perbarui `notes` agar menyatakan G2 `PASS` serta `G3`/`T-006` sedang berjalan.
     3. `docs/PROGRESS.md`: perbarui `Terakhir diperbarui`, ubah Gate `G2 Model final` menjadi `SELESAI (PASS)`, ubah Gate `G3 Deployment` menjadi `SEDANG`, ubah status `T-006` menjadi `SEDANG`, dan kosongkan kolom blocker `T-006` (`-`).
     4. `docs/tasks/T-006-export-gguf.md`: ubah `Status: BELUM` menjadi `SEDANG` saat mulai mengerjakan ekspor GGUF.
1. **Unduh & verifikasi `merged/` + konversi GGUF `Q4_K_M` via `llama.cpp` (T-006):**
   - Unduh folder `merged/` dari Google Drive (<https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing>) yang berisi **format standar HuggingFace 2-shard `bfloat16` `safetensors`** (total 15 berkas), lalu verifikasi integritas seluruh 14 berkas terhadap SHA-256 pada `reports/t005-final/merged/merge_manifest.json`.
   - Konversi folder `merged/` dan base model `Qwen/Qwen2.5-3B-Instruct` (`rev aa8e72537993ba99e69dfaafa59ed015b17504d1`) ke GGUF `Q4_K_M` menggunakan **`llama.cpp`** (`convert_hf_to_gguf.py --outtype bf16` atau `f16`, lalu `llama-quantize ... Q4_K_M`, bukan Unsloth; dapat dijalankan di Colab CPU tanpa GPU) → simpan lokal ke `models/gguf/bakuin-tuned-q4_k_m.gguf` dan `models/gguf/bakuin-base-q4_k_m.gguf` (jangan commit file `.gguf`).
2. **Integrasi Ollama, Streamlit & dokumentasi deployment (T-007):**
   - Periksa catatan heads-up `demo/Modelfile.{base,tuned}` dan `src/export_gguf.py` di atas, jalankan `ollama create bakuin-base -f demo/Modelfile.base` dan `ollama create bakuin-tuned -f demo/Modelfile.tuned`, uji CLI & `streamlit run src/app.py`, catat ukuran/checksum GGUF serta latency di `docs/deployment.md`, lalu simpan screenshot ke `docs/images/`.

## Keputusan

**PASS (2026-12-16).** Ditinjau dan diterima oleh A3 — Hafiz Fajar Ramadhan (`103012430027`). Seluruh artefak T-005 (`reports/evaluation_report.md`, `reports/eval_predictions.csv`, `reports/t005-final/merged/merge_manifest.json`, dan tautan Drive model `merged/`) lengkap dan memenuhi kriteria G2. Gate G3 (`T-006`) resmi dibuka pada branch `feat/T-006-export-gguf`.

## Next owner

A3 — Hafiz Fajar Ramadhan (`103012430027`) untuk sign-off Gate G2, `T-006` (Export GGUF), dan `T-007` (Ollama + UI).
