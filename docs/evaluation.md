# Evaluasi T-005

## Data dan pemisahan keputusan

Dataset tetap frozen `v1.1-mit-clean`:

| Split | Jumlah | Pemakaian |
|---|---:|---|
| valid | 190 | Review kesalahan, rationale kandidat v2, dan pemilihan v1/v2 |
| test_indomain | 342 | Evaluasi customer-service setelah pilihan dikunci |
| test_ood | 100 | Evaluasi 50 gaming + 50 kampus setelah pilihan dikunci |

Jangan memilih hyperparameter, checkpoint, atau model berdasarkan hasil test. Test v1 dan model final dapat dilaporkan, tetapi pilihan v1/v2 sudah ditetapkan dari valid sebelumnya. Train/prompt/schema tidak diubah pada tahap ini.

## Tiga metode

1. Kamus: normalizer existing dan `combined_slang.json`.
2. Base: Qwen 3B sebelum adapter, revisi yang sama dengan training.
3. Tuned: base yang sama dengan adapter v1 atau v2.

Base dan tuned memakai `prompts/system_id.txt`, pesan system+user zero-shot, dan greedy (`do_sample=False`, `use_model_defaults=False`, ekuivalen temperature nol). `few_shot.json` tidak digunakan karena berisi contoh OOD. Batas generasi, prompt, revisi model, dan kuantisasi dicatat dalam manifest.

## Metrik

- chrF++: metrik utama pemilihan pada valid, skala 0-100.
- BLEU: pembanding dan tie-break kedua, skala 0-100.
- BERTScore precision/recall/F1: encoder multilingual aktual, tanpa rescaling baseline atau IDF. Nilai cosine dapat negatif; bukan persentase akurasi. Model encoder, layer, signature, revisi, dan versi paket dicatat.
- Exact match: persamaan string literal case-sensitive, skala 0-1.

Tabel metode dilaporkan per split dan per domain. Tidak ada metrik yang otomatis menyatakan makna kalimat sudah benar.

## Menjalankan evaluator

Dari root checkout dengan dependensi `configs/requirements-training.txt` terpasang:

```bash
python src/evaluate.py --config configs/qlora_qwen3b.yaml --split valid --adapter models/t005-imported-v1 --output-dir reports/t005/valid-v1 --dry-run
python src/evaluate.py --config configs/qlora_qwen3b.yaml --split valid --adapter models/t005-imported-v1 --output-dir reports/t005/valid-v1
```

Path adapter tersebut adalah hasil impor lokal arsip pengguna; pada Colab notebook menyediakan path Drive yang nyata. Dry-run tidak menulis output atau memuat bobot base/BERT. Evaluasi penuh memerlukan CUDA untuk konfigurasi produksi 4-bit. Direktori output hasil lama tidak ditimpa.

CLI menerima `--predictions` untuk menghitung ulang skor CSV yang sudah ada, serta `--annotations` untuk menerapkan review manusia. ID, input, reference, split, dan domain harus persis cocok dengan dataset frozen; urutan CSV dapat diubah dan akan disejajarkan kembali. Re-scoring tidak mengarang hasil generasi atau label manusia.

Setiap run menghasilkan:

- `predictions.csv`: keluaran kamus/base/tuned per ID.
- `metrics.json`: skor korpus dan per domain.
- `manifest.json`: hash data/prompt/adapter/artefak dan provenance metrik.
- `evaluation_report.md`: tabel metrik dan status review.
- `error_analysis.csv`: worksheet review, tanpa label semantik otomatis.

## Format prediksi dan review

```csv
id,input,reference,base_output,tuned_output,dictionary_output,correct_base,correct_tuned,notes,split,domain
```

`correct_base`, `correct_tuned`, dan `notes` tidak diisi otomatis. Correctness opsional dari penilai hanya menerima kosong, `0`, atau `1`.

Worksheet `error_analysis.csv`:

```csv
id,input,reference,tuned_output,error_codes,notes
```

Buka CSV UTF-8 di Excel atau editor. Jangan mengubah ID, input, reference, atau tuned_output. Isi `error_codes` dengan kode di bawah berdasarkan pembacaan nyata, dan tulis alasan pada `notes`. Beberapa kode dipisahkan titik koma; `OK` tidak boleh digabung dengan kode lain.

| Kode | Arti |
|---|---|
| E1 | Slang tidak diterjemahkan |
| E2 | Makna bergeser |
| E3 | Terlalu formal seperti surat resmi |
| E4 | Entitas berubah atau hilang |
| E5 | Campur kode gagal dipadankan |
| E6 | Ambiguitas ditafsirkan salah |
| E7 | Tata bahasa tidak baku/tidak gramatikal |
| E8 | Halusinasi atau informasi ditambahkan |
| OK | Penilai tidak menemukan kesalahan pada contoh ini |

Jumlah nol pada tabel error sebelum review berarti belum ada label yang diisi, bukan bukti model bebas kesalahan. Notebook meminta review seluruh valid beserta reviewer/rationale sebelum training kandidat v2; tidak membuat label berdasarkan skor otomatis.

## Seleksi dan merge

`src/finalize_model.py select` hanya menerima laporan valid dengan provenance yang sama dan hash adapter yang sesuai. Kriteria: chrF++ tuned tertinggi, lalu BLEU, lalu v1 jika seri persis. Pilihan disimpan dan dikunci sebelum test. V2 tidak otomatis menang hanya karena dilatih lebih baru.

`src/finalize_model.py merge` memuat base tanpa kuantisasi, menggabungkan adapter, menyimpan model lengkap/tokenizer, memuat ulang, lalu memeriksa logit serta generasi terhadap adapter tanpa kuantisasi. LICENSE dan NOTICE disertakan sesuai lisensi model. Ini belum konversi GGUF; A3 menangani T-006 setelah G2 PASS.

## Notebook dan hasil final

Gunakan `notebooks/02_colab_evaluate_and_merge.ipynb` per fase, bukan Run all. Repo private memakai upload ZIP source. Evaluasi valid-v1 menghasilkan worksheet terlebih dahulu; review/rationale manusia mendahului v2. Setelah seleksi, test dan merge dijalankan tanpa mengganti pilihan berdasarkan test. Bobot tetap di Drive; ZIP review tidak berisi bobot/checkpoint.

Human evaluation formal dua penilai dan adequacy/fluency/formality 1-5 tetap mengikuti tahap QA A4. Review E1-E8 pada T-005 tidak boleh diklaim sebagai penilaian dua orang jika baru dikerjakan satu penilai.

## Protokol Human Evaluation (T-008 — A4)

Lembar penilaian tersedia di `reports/human_eval.csv` dengan **40 sampel stratified** (seed `42`) dari `reports/eval_predictions.csv`:
- `20` sampel `test_indomain` (`customer-service`)
- `10` sampel `test_ood` (`kampus`)
- `10` sampel `test_ood` (`gaming`)

Setiap baris dinilai independen oleh **2 penilai manusia** (`r1_*` dan `r2_*`) pada skala **1–5** untuk `base_output` dan `tuned_output`:

| Dimensi | Skor 1 | Skor 3 | Skor 5 |
|---|---|---|---|
| **Adequacy** (kesesuaian makna) | Makna hilang / berubah total / halusinasi | Sebagian makna tersampaikan, ada detail hilang/bergeser | Makna asli & entitas/angka tersampaikan utuh |
| **Fluency** (kelancaran & tata bahasa) | Tidak gramatikal / berulang / sulit dipahami | Cukup jelas, masih ada frasa canggung | Kalimat lancar, natural, dan gramatikal |
| **Formality** (kebakuan) | Masih dominan slang/singkatan | Campuran baku dan kata cakapan | Bahasa Indonesia baku yang natural (tidak kaku) |

Kolom `r1_winner` / `r2_winner` diisi `tuned`, `base`, atau `tie`. Jangan mengubah kolom `id` hingga `tuned_output`. Setelah kedua penilai selesai, rekap nilai rata-rata per model/split serta *inter-annotator agreement* (persentase kesepakatan dan Cohen's kappa pada `winner`).
