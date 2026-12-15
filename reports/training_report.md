# T-004: hasil training final dan penerimaan G1

## Keputusan

**G1 PASS diterima eksplisit oleh pengguna. T-004 SELESAI; pekerjaan aktif berikutnya T-005.** Hasil berasal dari run Google Colab yang diunduh pengguna, bukan dari smoke lokal. Arsip metadata asli dipertahankan pada `reports/g1-colab/`; bobot model tidak di-commit.

## Identitas run

- Model: `Qwen/Qwen2.5-3B-Instruct`, revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`.
- Dataset frozen: `v1.1-mit-clean`, 1.727 train + 190 valid; prompt system+user zero-shot.
- Runtime dalam manifest Colab: NVIDIA L4, CUDA, `torch.bfloat16`, Python 3.13.18, torch 2.14.1+cu130, transformers 4.57.3, peft 0.18.0.
- QLoRA NF4 4-bit + double quantization; LoRA r=16/alpha=32/dropout=0,05; learning rate 2e-4; 3 epoch; batch=1; gradient accumulation=8; seed=42; max sequence length=512.
- Run: `qwen3b-v1-20261213T130628Z`, 648 optimizer steps. Checkpoint terbaik: `checkpoint-200`.
- Adapter final di Drive: `BAKUIN/T-004/qwen3b-v1-20261213T130628Z/models/adapter/`.

## Loss aktual

| Pengukuran | Loss |
|---|---:|
| Valid sebelum training | 1.7123386859893799 |
| Train rata-rata dari Trainer | 0.3810176204568074 |
| Valid checkpoint terbaik setelah dimuat kembali | 0.4878922402858734 |
| Valid langkah 648 sebelum reload checkpoint terbaik | 0.5695720314979553 |

Validation loss terendah terjadi pada langkah 200. Sesudahnya training loss terus turun tetapi validation loss cenderung naik, mengindikasikan overfitting. Penurunan vertikal pada titik akhir grafik adalah evaluasi ulang checkpoint-200 setelah reload, bukan perbaikan tiba-tiba pada bobot langkah 648. Adapter final yang dipakai pada T-005 adalah hasil reload checkpoint terbaik tersebut.

## Baseline pada valid

| Metode | Contoh | BLEU (0-100) | chrF++ (0-100) | Exact match literal (0-1) |
|---|---:|---:|---:|---:|
| Kamus | 190 | 34.282946 | 65.353719 | 0.0 |
| Qwen base | 190 | 10.068384 | 42.653255 | 0.0 |

Kedua metode memiliki 190 ID valid unik. Exact match case-sensitive tanpa normalisasi. Tabel ini tidak mencakup metrik generasi model tuned dan bukan bukti bahwa tuned telah mengungguli baseline; evaluasi tersebut dilakukan pada T-005. Test in-domain/OOD belum digunakan di T-004.

## Bukti dan verifikasi lokal arsip

- Sumber metadata: `t004-review-artifacts.zip`; sumber bobot: `qwen3b-v1-20261213T130628Z-20261213T145135Z-1-001.zip`. Arsip unduhan milik pengguna tidak diubah atau di-commit.
- Manifest train, valid, dan prompt cocok dengan SHA-256 berkas frozen checkout saat ini.
- Bobot `models/adapter/adapter_model.safetensors` identik bytewise dengan `models/t004/checkpoint-200/adapter_model.safetensors` dalam arsip Drive. SHA-256 keduanya: `86f6c744e249905b80d433fe29acee37103a55598d0a357b8a01bdb50f7be4b5`.
- Detail pemeriksaan tercatat di `reports/g1-colab/adapter_verification.json`. Adapter lokal diimpor ke `models/t005-imported-v1/` (ignored), bukan dataset atau file kode.
- Metadata original: manifest, metrics, log_history, trainer_state, loss.png, laporan Colab, konfigurasi runtime, environment, dan kedua baseline berada pada `reports/g1-colab/`.
- Verifikasi implementasi T-004 sebelum run pengguna: **61 passed**, preflight tokenizer seluruh train/valid tanpa truncation, serta smoke LoRA CPU enam langkah dengan adapter save/reload. Hasil final di atas adalah run Colab yang berbeda dan tidak disamakan dengan smoke.

## Handoff ke T-005

Evaluasi v1 pada valid untuk error analysis E1-E8; perubahan v2 dan pemilihan v1/v2 hanya menggunakan valid. Kunci pilihan sebelum evaluasi dua test split. Setelah model dipilih, merge pada base tanpa kuantisasi dan verifikasi model tersimpan dapat dimuat kembali. Hasil T-005 atau G2 PASS belum diklaim tersedia.

Dataset/prompt tetap frozen. Lisensi dataset MIT tidak mengubah [Qwen Research License model](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/LICENSE), yang membatasi penggunaan model ke riset/evaluasi nonkomersial dan menetapkan persyaratan distribusi/atribusi.
