# T-004: pelaksanaan dan hasil yang teramati

## Status

**BLOCKED untuk baseline Qwen 3B dan training final di Google Colab; G1 belum PASS.** Implementasi CLI, notebook, baseline kamus, dan verifikasi model kecil telah dijalankan. Belum ada adapter final Qwen 3B, kurva loss final, atau perbandingan kualitas base vs tuned yang dapat dilaporkan.

Prasyarat yang belum tersedia adalah sesi Google Colab terautentikasi dengan runtime GPU. Browser Colab yang dapat diakses masih menampilkan **Sign in**; relay browser pengguna tidak terhubung. GPU lokal terdeteksi RTX 3050 dengan VRAM 4 GB, tetapi lingkungan verifikasi Python sengaja memakai CPU torch. Tidak ada perubahan platform training final dari Colab ke laptop.

## Input dan protokol

- Dataset frozen: `v1.1-mit-clean`, dari commit A1 `28ab42a`.
- Model final: `Qwen/Qwen2.5-3B-Instruct`, revisi `aa8e72537993ba99e69dfaafa59ed015b17504d1`.
- Train: 1.727 pasangan; valid: 190 pasangan. T-004 tidak membaca test in-domain/OOD untuk training, baseline, atau pemilihan checkpoint.
- Prompt: `prompts/system_id.txt`, zero-shot system+user. `few_shot.json` tidak dipakai karena memuat contoh domain OOD.
- Loss hanya pada target asisten dan EOS; prompt/padding diberi label `-100`. Target tidak dipotong diam-diam ketika melampaui batas token.
- Generasi baseline bersifat greedy (`do_sample=False`, `use_model_defaults=False`), tanpa mewarisi sampling bawaan checkpoint.

| Input | SHA-256 |
|---|---|
| Train | `262d4d5758682d6fc2ee2756449d5222be7211fe83a0419eefcf0bbccc5386ec` |
| Valid | `222c5052ab68910c06b4ba754908a3a98d784d724d86eee8b51ad06a09f3faca` |
| System prompt | `9f69045755a98f0c3e51bafef858bcaf705a3a521e182ac5cec59c7136c447c2` |

## Baseline kamus: seluruh valid, benar-benar dijalankan

```powershell
.venv\Scripts\python.exe src/run_baselines.py --config configs/qlora_qwen3b.yaml --method dictionary
```

Baseline memakai `data/lexicon/combined_slang.json` melalui normalizer existing, tanpa model neural.

| Metode | Contoh valid | BLEU (0-100) | chrF++ (0-100) | Exact match (0-1) |
|---|---:|---:|---:|---:|
| Kamus | 190 | 34.282946 | 65.353719 | 0.000000 |

Exact match membandingkan string literal secara case-sensitive, tanpa normalisasi kapitalisasi/tanda baca. Nilai nol tidak berarti seluruh prediksi salah secara makna. Hasil ini belum dapat dibandingkan dengan Qwen 3B atau model tuned yang belum dijalankan.

Artefak: `reports/baselines/t004/dictionary/predictions.jsonl`, `metrics.json`, dan `manifest.json`. Manifest mencatat hash data/prompt/kamus/kode, konfigurasi, versi paket, definisi metrik, dan waktu aktual.

## Preflight tokenizer produksi

Tokenizer asli dari revisi Qwen 3B di atas digunakan pada seluruh train/valid tanpa memuat bobot model. Seluruh contoh berhasil dirender dan memiliki target asisten serta EOS yang disupervisi.

| Split | Contoh | Min token urutan | Max token urutan | Min token disupervisi | Max token disupervisi |
|---|---:|---:|---:|---:|---:|
| Train | 1.727 | 167 | 267 | 7 | 60 |
| Valid | 190 | 168 | 256 | 7 | 53 |

Batas konfigurasi: 512 token. Ini membuktikan kesiapan format/tokenisasi dataset untuk jalur SFT, bukan keberhasilan training 3B.

## Smoke end-to-end model kecil: bukan hasil final

Model nyata: `trl-internal-testing/tiny-Qwen2ForCausalLM`, revisi `dd5ab240989845a18dc176c6116b02bd74c19a5a` (2.436.264 parameter). Smoke memakai CPU float32, LoRA tanpa kuantisasi, salinan 4 train + 2 valid, seed 42, r=2, alpha=4, learning rate 0,005, enam langkah optimasi. Bukan NF4/CUDA dan bukan model penerjemah yang layak digunakan.

| Pengukuran smoke | Nilai |
|---|---:|
| Valid loss sebelum training | 11.9317045211792 |
| Train loss rata-rata dari Trainer | 11.931177616119385 |
| Valid loss pada checkpoint terpilih | 11.931340217590332 |
| Optimizer steps | 6 |

Teramati: checkpoint dipilih berdasarkan valid loss, adapter/tokenizer disimpan, bobot LoRA B berubah dari inisialisasi nol, adapter dimuat kembali, dan inferensi berhasil. CLI juga menghasilkan manifest, log, metrics, PNG loss, dan laporan Markdown aktual. Prediksi model kecil masih tidak bermakna; penurunan loss yang sangat kecil tidak menjadi bukti kualitas atau kelulusan G1.

Artefak lokal smoke berada di `.venv/t004-smoke/` (ignored, tidak dipublikasikan sebagai model final).

## Pemeriksaan yang dijalankan

- `.venv\Scripts\python.exe -m pytest -q`: **61 passed**. Regresi meliputi masking asisten/EOS, padding saat pad=EOS, batas token, penolakan split test, greedy yang tidak mengonsumsi RNG meskipun checkpoint memiliki default sampling, dan checksum artefak yang tetap cocok setelah normalisasi LF saat publikasi Git.
- `src/train_qlora.py --config configs/qlora_qwen3b.yaml --dry-run`: 1.727 train/190 valid dan hash input/prompt sesuai; tidak memuat model atau mengklaim runtime GPU siap.
- Smoke CLI base, training, adapter save/reload/inference dengan model kecil di atas.
- Notebook: schema nbformat valid; 11 sel kode dapat diparse sebagai Python, tanpa output/hasil eksekusi tersimpan. Notebook belum dieksekusi di Colab.
- Entry point PowerShell `scripts/run.ps1 train` pada CPU torch keluar dengan kode 1 dan pesan prasyarat CUDA, bukan sukses palsu. Bobot model produksi tidak diunduh dalam pemeriksaan ini.

## Menjalankan tahap final di Colab

Unggah `notebooks/01_colab_finetune_and_export.ipynb` dari checkout `feat/T-004-training` ke Colab, aktifkan GPU, lalu jalankan sel berurutan. Repo dikonfirmasi private melalui GitHub API; notebook memakai `SOURCE_MODE = "upload"` agar tidak bergantung pada clone anonim atau token GitHub. Buat `reports/t004-colab-source.zip` menurut petunjuk `notebooks/README.md` dan unggah saat diminta. Notebook meminta persetujuan mount Drive, menginstal dependensi terkunci, membuat YAML runtime, menjalankan kedua baseline, lalu training.

Konfigurasi produksi: NF4 4-bit + double quantization; dtype bf16 jika GPU mendukung atau fp16 pada T4; LoRA r=16/alpha=32/dropout=0,05; learning rate 2e-4; 3 epoch; batch=1; gradient accumulation=8; seed=42; max sequence length=512. Checkpoint/log disimpan setiap 50 langkah dan checkpoint terbaik dipilih menurut valid loss. Resume memakai direktori `checkpoint-*`, bukan adapter final.

Notebook mengisi path runtime nyata secara otomatis; perintah tidak dijalankan sebelum runtime terhubung. Checkpoint, adapter, metrik, log, kurva, dan laporan akhir langsung disimpan di Drive. T-005 baru dimulai setelah hasil final T-004 ditinjau; notebook ini tidak menjalankan evaluasi test, merge, atau ekspor GGUF.

## Lisensi dan batas interpretasi

Dataset MIT tidak mengubah lisensi model. Qwen2.5-3B-Instruct memakai [Qwen RESEARCH LICENSE AGREEMENT](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/LICENSE), yang membatasi penggunaan ke riset/evaluasi nonkomersial. Jika bobot/adapter didistribusikan, sertakan ketentuan lisensi, notice, pemberitahuan modifikasi, dan atribusi model yang diwajibkan. Jangan mengklaim keseluruhan model berlisensi MIT.

Training hanya bersumber dari domain customer-service; generalisasi kampus/gaming masih harus dibuktikan di T-005. Dataset dan prompt tetap frozen. Tidak ada metrik Qwen 3B atau hasil Colab yang dibuat-buat.
