# T-005: Laporan Evaluasi Final, Error Analysis, QLoRA v2, dan Merge Model

## Ringkasan Status

- **Run Colab final:** `20261214T101316Z` (Fase 1: 2026-12-14; Fase 2A–4: 2026-12-15)
- **Dataset frozen:** `v1.1-mit-clean` (100% MIT; `train=1.727`, `valid=190`, `test_indomain=342`, `test_ood=100`)
- **Prompt & decoding:** `prompts/system_id.txt`, zero-shot, greedy (`do_sample=False`, ekuivalen `temperature=0`, `max_new_tokens=128`)
- **Base model:** `Qwen/Qwen2.5-3B-Instruct` revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`
- **Model terpilih (dikunci dari `valid`):** **`v1`** (checkpoint-200 T-004)
- **Merged model (Google Drive):** <https://drive.google.com/drive/folders/1bBr56TzIDIuB3kTKmN2OwKFyq7B7cUBs?usp=sharing>
- **Status T-005:** **SELESAI** — seluruh artefak evaluasi, error analysis 190/190, seleksi terkunci, test in-domain & OOD (442 baris), serta merge/reload terverifikasi telah lengkap dan siap untuk review Gate G2 oleh A3.

---

## 1. Review Manusia & Error Analysis Valid v1 (190/190)

Review semantik dilakukan secara menyeluruh pada seluruh 190 contoh split `valid` (`customer-service`) oleh **1 penilai manusia (`Samuel Aaron`)** berdasarkan pembacaan nyata terhadap `input` vs `tuned_output` (bukan label otomatis). Artefak review tersimpan di `reports/t005-final/reports/valid-v1-reviewed/` dan `reports/t005-final/review/valid-v1-annotations.csv`.

> **Catatan metodologi & transparansi:**
> - Penilaian E1–E8 ini dikerjakan oleh **1 penilai manusia** (dengan pengecekan konsistensi berbantuan model sebelum verifikasi final per baris oleh penilai) dan **tidak diklaim** sebagai *human evaluation* dua penilai (protokol dua penilai dengan skala 1–5 tetap berada pada tahap QA A4 / T-008).
> - Penilai menerapkan **rubrik E5 ketat**: istilah asing/campur kode CS yang memiliki padanan bahasa Indonesia (seperti `dm`, `login`, `cashback`, `error`, `checkout`, `update`, `unlimited`) tetap dihitung sebagai `E5` meskipun mayoritas data latih STIF (`train.jsonl`: mis. `dm` 92,7%, `login` 92,3%, `cashback` 91,7%, `unlimited` 100%) dan `reference` mempertahankannya. Kata serapan yang sudah baku di KBBI (`input`, `filter`) dan nama layanan resmi (`Power Merchant`) tidak dihitung `E5`.

| Kode | Definisi | Jumlah kemunculan (dari 190) | Catatan pola utama |
|---|---|---:|---|
| **E1** | Slang tidak diterjemahkan | **55** | Kata cakapan/singkatan tersisa (`kesedot`, `banget`, `duitnya`, `numpang`, `cuma`, `kc`, `jkt`/`jabar`) |
| **E2** | Makna bergeser | **32** | Salah tafsir singkatan/slang (`drtd` → `dari tanggal`, `boro2` → `berapa saja`, `perkb` → `per-kilometer`, `jum ' at` → `jam 'satu`) |
| **E3** | Over-formalization | **0** | Tidak ditemukan gaya surat resmi yang kaku/berlebihan |
| **E4** | Entitas berubah/hilang | **8** | Inisial petugas CS hilang (`rsn`, `jes`), `TIX ID` → `tiket`, serta perubahan ejaan merek (`Gojek` → `Go-jek`, `GoSend` → `go send`) |
| **E5** | Code-switching gagal | **79** | Dominan istilah CS/digital berbahasa Inggris (`dm`, `cashback`, `error`, `login`, `update`, dll.) yang memang dipertahankan pada data latih STIF |
| **E6** | Ambiguitas salah | **2** | `3 min` → `3 menit` (`slang-001805`) dan `tak` (bahasa Jawa: *saya*) → `tidak` (`slang-001883`) |
| **E7** | Grammar / ejaan tidak baku | **73** | Imbuhan `di-` terpisah (`di filter`, `di dm`), `respon` tanpa `s`, `dimana`, tanda hubung, serta kalimat tanya rancu |
| **E8** | Halusinasi / pengulangan | **3** | Pengulangan kalimat beruntun 12× pada `slang-001814`, `bangg` → `Bangga` (`slang-001773`), dan `akakakk` → `Aku` (`slang-001822`) |
| **OK** | Tidak ada kesalahan | **50** | 26,3% dari valid bersih tanpa error di bawah rubrik ketat |

---

## 2. Kandidat QLoRA v2 & Seleksi Valid Terkunci

### Rationale v2 (`reports/t005-final/review/v2-rationale.json`)

Pada kurva training v1 (3 epoch, LR `2e-4`, 648 langkah), *validation loss* terbaik dicapai di **step 200 (epoch 0,93, `eval_loss = 0,4879`)** lalu meningkat (*overfitting*) hingga puncak `0,5699` pada step 600 (epoch 2,78) dan `0,5696` pada step 648 (epoch 3,00). Karena tingginya E5 terutama bersumber dari distribusi data latih STIF yang *frozen*, kandidat **v2** dilatih segar dari base model yang sama dengan **1 epoch** dan **learning rate lebih rendah (`1e-4`)** untuk menguji apakah regularisasi yang lebih konservatif menekan kesalahan E2/E7/E8 dan memperbaiki generalisasi pada `valid`.

### Perbandingan pada `valid` (n = 190, `customer-service`)

| Metode | Val Loss | BLEU | chrF++ *(metrik utama)* | BERTScore F1 | Exact match |
|---|---:|---:|---:|---:|---:|
| Dictionary baseline | - | 34,2829 | 65,3537 | 0,8383 | 0,0000 |
| Base Qwen2.5-3B *(Fase 1, T4 `float16`)* | - | 10,7805 | 42,9343 | 0,7874 | 0,0000 |
| Base Qwen2.5-3B *(Fase 2B, L4 `bfloat16`)* | 1,7123 | 10,0684 | 42,6533 | 0,7868 | 0,0000 |
| **Tuned v1 (Terpilih)** | **0,4879** | 53,4189 | **75,8488** | **0,9196** | 0,0895 |
| Tuned v2 (1 epoch, LR `1e-4`) | 0,5150 | **53,7830** | 75,3840 | 0,9158 | **0,1105** |

- **Keputusan seleksi (`reports/t005-final/selection.json` & `selection.lock.json`):** **`v1` terpilih dan dikunci** sebelum split test dibuka, karena unggul pada metrik utama **chrF++** (`75,85` vs `75,38`), **BERTScore F1** (`0,9196` vs `0,9158`), serta *validation loss* (`0,4879` vs `0,5150`). v2 mencatat BLEU dan exact match sedikit lebih tinggi, tetapi secara keseluruhan sedikit *underfit* pada 1 epoch dengan LR `1e-4`.
- **Provenance lintas GPU & dtype (Fase 1 vs Fase 2B–4):** Fase 1 (`valid-v1`, 2026-12-14) berjalan pada **`Tesla T4`** (`bnb_4bit_compute_dtype: auto` → `torch.float16`), sedangkan Fase 2B–4 (training v2, `valid-v2`, evaluasi test final `test_indomain`/`test_ood`, dan merge `bfloat16`, 2026-12-15) berjalan pada **`NVIDIA L4`** (`bnb_4bit_compute_dtype: auto` → `torch.bfloat16`, sama seperti training v1 G1). Perbedaan presisi komputasi ini menjelaskan selisih kecil skor Base Qwen 3B pada `valid`: **`chrF++ 42,93` / `BLEU 10,78`** pada `valid-v1` (T4 `float16`) vs **`chrF++ 42,65` / `BLEU 10,07`** pada `valid-v2` (L4 `bfloat16`, identik dengan baseline G1 pada `reports/g1-colab/base_metrics.json`). Karena `reports/t005-final/notebook_environment.json` ditulis sekali saat inisialisasi sesi Fase 1 (`20261214T101316Z`), berkas tersebut tetap merekam `gpu: "Tesla T4"` dan SHA-256 `src/finalize_model.py` pra-kalibrasi (`7244d66a...`); bukti aktual runtime L4 `bfloat16` pada Fase 2B–4 tercatat pada `reports/t005-final/v2/training/manifest.json` (`gpu: "NVIDIA L4"`, `dtype: "torch.bfloat16"`) dan `reports/t005-final/merged/merge_manifest.json` (`dtype: "torch.bfloat16"`, `atol: 0.25`).

---

## 3. Hasil Evaluasi Test Final (Terkunci, n = 442)

Prediksi lengkap 442 baris (342 `test_indomain` + 100 `test_ood`, 0 duplikat, 0 kosong) tersedia di [eval_predictions.csv](eval_predictions.csv).

### 3.1 Perbandingan Agregat per Split

| Split | n | Metode | BLEU | chrF++ | BERTScore P | BERTScore R | BERTScore F1 | Exact match |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| **`test_indomain`** | 342 | Dictionary | 34,9404 | 64,4621 | 0,8378 | 0,8332 | 0,8354 | 0,0000 |
| | 342 | Base Qwen 3B | 9,4073 | 40,8637 | 0,7738 | 0,7846 | 0,7788 | 0,0000 |
| | 342 | **Tuned v1** | **51,2909** | **73,3867** | **0,9072** | **0,9012** | **0,9041** | **0,0556** |
| **`test_ood`** | 100 | Dictionary | 14,6830 | 39,4532 | 0,7611 | 0,7547 | 0,7578 | 0,0000 |
| | 100 | Base Qwen 3B | 15,9989 | 40,6267 | 0,8017 | 0,7982 | 0,7996 | 0,0000 |
| | 100 | **Tuned v1** | **19,8921** | **44,2545** | **0,8312** | **0,8143** | **0,8225** | 0,0000 |

### 3.2 Analisis per Domain

| Split | Domain | n | Metode | BLEU | chrF++ | BERTScore F1 | Exact match |
|---|---|---:|---|---:|---:|---:|---:|
| `test_indomain` | `customer-service` | 342 | Dictionary | 34,94 | 64,46 | 0,8354 | 0,0000 |
| | | 342 | Base Qwen 3B | 9,41 | 40,86 | 0,7788 | 0,0000 |
| | | 342 | **Tuned v1** | **51,29** | **73,39** | **0,9041** | **0,0556** |
| `test_ood` | `kampus` | 50 | Dictionary | 20,69 | 49,95 | 0,7987 | 0,0000 |
| | | 50 | Base Qwen 3B | 19,08 | 48,25 | 0,8299 | 0,0000 |
| | | 50 | **Tuned v1** | **27,73** | **54,71** | **0,8605** | 0,0000 |
| `test_ood` | `gaming` | 50 | Dictionary | 8,58 | 28,88 | 0,7169 | 0,0000 |
| | | 50 | Base Qwen 3B | **12,26** | 32,77 | 0,7692 | 0,0000 |
| | | 50 | **Tuned v1** | 11,62 | **33,76** | **0,7844** | 0,0000 |

**Temuan utama:**
- Pada **`test_indomain`**, Tuned v1 mengungguli Base secara masif (**+32,52 chrF++**, **+41,88 BLEU**, **+0,1254 BERTScore F1** dari selisih sebelum pembulatan `0,904108 − 0,778757`) dan mengungguli baseline kamus (**+8,92 chrF++**, **+16,35 BLEU**).
- Pada **`test_ood`**, Tuned v1 tetap unggul di atas Base (**+3,63 chrF++**, **+3,89 BLEU**, **+0,0229 BERTScore F1**) dan kamus (**+4,80 chrF++**). Generalisasi cukup kuat di domain **`kampus`** (**+6,46 chrF++** dan **+8,65 BLEU** atas Base), sedangkan di domain **`gaming`** peningkatannya tipis (**+0,99 chrF++**, BERTScore F1 lebih baik `0,7844` vs `0,7692`, namun BLEU sedikit di bawah Base `11,62` vs `12,26`).

---

## 4. Contoh Kemenangan & Kegagalan Nyata

### 4.1 Contoh Kemenangan Tuned v1

| ID (Domain) | Input | Base Qwen 3B | Tuned v1 | Reference |
|---|---|---|---|---|
| `slang-001968` (`customer-service`) | `ada apa denganmu. 3 g loh itu` | `Ada apa? Kamu bilang ada tiga orang. Apa itu membuatmu tidak nyaman?` *(halusinasi)* | `Ada apa denganmu? 3 g itu.` | `Ada apa denganmu? 3 g itu.` |
| `slang-001975` (`customer-service`) | `jarang nih dipanggil ganteng wkwk sudah cek dm ya min, thx` | `Menghadapi panggilan seperti itu sering terjadi, kan? Cek pesan Anda, ya. Terima kasih sudah menghargai.` | `Jarang dipanggil ganteng hahaha. Sudah cek dm admin. Terima kasih.` | `Jarang dipanggil ganteng hahaha. Sudah cek dm admin. Terima kasih.` |
| `ood-0028` (`kampus`) | `kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap` | Penjelasan chatbot panjang & salah menafsirkan `dospem` → *"dosen pemula"* | `Kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap.` *(patuh format penerjemahan)* | `Menurut dosen pembimbing, metode penelitian harus diganti apabila datanya masih kurang lengkap.` |
| `ood-0030` (`kampus`) | `semester ini lo ngambil berapa sks dan matkul wajib apa aja?` | Menjawab sebagai asisten: *"Untuk pertanyaan Anda, saya membutuhkan informasi lebih lanjut..."* | `Semester ini saya ambil berapa sks dan matkul wajib apa saja?` *(tetap menerjemahkan, meski pronomina bergeser)* | `Pada semester ini, Anda mengambil berapa satuan kredit semester dan mata kuliah wajib apa saja?` |
| `ood-0005` (`gaming`) | `sinyal di kosan lagi lag parah nih, ping gw merah mulu wak` | `Sinyal di kosan lagi, jadi masalahnya parah. Sinyal GPS kamu mati total, ya?` *(halusinasi GPS)* | `Sinyal di kosan lagi lambat parah. Ping saya merah terus.` | `Sinyal di rumah kos sedang melambat parah, indikator latensi koneksi saya terus memerah.` |

### 4.2 Contoh Kegagalan & Keterbatasan Model

1. **Domain shift & ambiguitas CS ke OOD (`ood-0001`, `gaming`):**
   - Input: `ayo mabar skrng, masih min 1 mau push rank nich`
   - Tuned v1: `Ayo mabar sekarang, masih admin 1 mau push rank.`
   - Karena 100% data latih STIF berasal dari domain *customer service*, model mengasosiasikan `min` secara kuat ke `admin`, bukan `minus 1` (*kurang satu orang*).
2. **Unseen slang & pergeseran makna OOD (`gaming` & `kampus`):** istilah seperti `war`, `tb tb`, `cok`, `ngeblink`, `dosbing`, `dospem`, `matkul`, dan `krs` tidak pernah muncul pada data latih STIF (0 kemunculan), sedangkan singkatan `dc` (1× di `train.jsonl` pada `slang-000311` sebagai *Distribution Center* logistik, bukan *disconnect* gaming) dan `dl` (1× di `train.jsonl` pada `slang-000644` sebagai *"dulu"*, bukan *deadline* kampus) hanya muncul dalam makna domain CS sehingga cenderung dipertahankan atau keliru ditafsirkan pada OOD (`E1`/`E2`/`E5`).
3. **Campur kode istilah CS (`E5 = 79` pada valid):** karena data latih STIF mempertahankan `dm`, `login`, `cashback`, `error`, dan `unlimited`, model mewarisi perilaku tersebut.
4. **Pengulangan halusinasi pada input campur bahasa daerah (`slang-001814`, `valid`):** pada teks berunsur bahasa Jawa (`iku`, `enak ae`), model v1 terjebak *repetition loop* (`"Kalau tidak ada yang baik."` ×12).

---

## 5. Verifikasi Merge Penuh & Reload (`Fase 4`)

Model penuh hasil penggabungan adapter `v1` ke `Qwen/Qwen2.5-3B-Instruct` tanpa kuantisasi disimpan di Google Drive (`/content/drive/MyDrive/BAKUIN/T-005/20261214T101316Z/merged`) dan diverifikasi melalui `src/finalize_model.py merge`:

- **Artefak verifikasi:** `reports/t005-final/merged/merge_manifest.json`, `LICENSE`, dan `NOTICE` (Qwen Research License nonkomersial tetap disertakan; folder `merged/` di Drive berisi total **15 berkas**: **14** berkas ter-hash SHA-256 [`12` berkas model/tokenizer + `LICENSE` + `NOTICE`] + `merge_manifest.json`).
- **Konfigurasi merge:** `quantization: false`, `dtype: torch.bfloat16`, `safe_merge: true`.
- **Hasil reload nyata dari disk:**
  - `reloaded_full_model`: **`true`**
  - `generation_matches`: **`true`** (sampel `slang-001728` identik karakter per karakter antara adapter tanpa kuantisasi dan model *merged* yang dimuat ulang)
  - `max_abs_logit_difference`: **`0.203125`** (field persisten di `merge_manifest.json` dengan `atol=0.25`, `rtol=0.05` pada presisi 7-bit mantissa `torch.bfloat16` 36-layer Qwen 3B; catatan diagnostik interaktif Colab yang *tidak* dipersist ke `merge_manifest.json` turut mengamati `mean_abs_diff = 0.0314` dan `top1_token_same = true`).
- **Catatan kalibrasi `src/finalize_model.py`:** batas `atol` khusus `torch.bfloat16` pada baris 190 dikalibrasi dari `1e-1` (`0.10`, nilai awal sebelum diuji pada model 36-layer 3B `bfloat16`) menjadi `2.5e-1` (`0.25`, setara 1 ULP `bfloat16` di skala logit 32), sementara `float32` (`1e-4`), `float16` (`2e-2`), `safe_merge=True`, dan pemeriksaan kesamaan generasi greedy tetap ketat tanpa pelonggaran.

---

## 6. Audit Kelengkapan & Keamanan Artefak

- **Arsip Fase 1 asli (`reports/t005-valid-v1-review/`):** tetap utuh tanpa ditimpa.
- **Arsip lengkap Fase 1–4 (`reports/t005-final/`):** 43 berkas teks/metadata/kurva (`1,14 MiB` / `1,19 MB`), 0 bobot model, 0 file ZIP di-commit.
- **Pengecekan hash & keamanan:** `annotations_sha256` pada `v2-rationale.json` dan `annotations.sha256` pada `valid-v1-reviewed/manifest.json` cocok dengan `review/valid-v1-annotations.csv` (berkas UTF-8 BOM + CRLF yang dijaga bytewise via `.gitattributes` `-text -eol`); seluruh hash `predictions.csv`, `metrics.json`, dan `error_analysis.csv` cocok dengan manifest masing-masing; `selection.lock.json` cocok dengan `selection.json`; pemindaian pola tidak menemukan token API, private key, atau alamat email.
- **Verifikasi kode lokal:** `python -m pytest -q` lulus tanpa kegagalan (**89 passed, 35 skipped** untuk tes opsional `torch`/`tokenizers`/`sacrebleu` beserta `peft`/`transformers` pada Python lokal tanpa venv GPU; 0 failed), dengan 0 perubahan pada file *frozen* (`data/processed/`, `prompts/system_id.txt`, `schemas/dataset.schema.json`).
