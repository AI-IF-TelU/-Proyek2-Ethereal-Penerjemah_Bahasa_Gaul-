# T-005: status evaluasi dan merge

## Status

**Implementasi siap; T-005 SEDANG dan G2 belum PASS.** G1 telah diterima eksplisit oleh pengguna. Metadata run Qwen 3B dan verifikasi adapter checkpoint-200 tersimpan di `reports/g1-colab/`; hasil training ada di `reports/training_report.md`.

Fase 1 evaluasi valid Qwen 3B sudah tersedia dari run Colab `20261214T101316Z`. Belum ada bukti review semantik lengkap, training v2 Qwen 3B, skor test final, atau merged model final. Angka smoke tetap bukan hasil kualitas model penelitian.

## Implementasi

- `src/evaluate.py`: baseline kamus/base/tuned, BLEU, chrF++, BERTScore nyata, per-domain, CSV prediksi, worksheet E1-E8, dan manifest checksum. Default `valid`; test harus dipilih eksplisit.
- `src/finalize_model.py`: seleksi pada valid saja dengan provenance setara dan hash adapter yang cocok; merge tanpa kuantisasi, save, reload model penuh, perbandingan logit dan generasi.
- `notebooks/02_colab_evaluate_and_merge.ipynb`: fase terpisah untuk valid v1, review nyata, kandidat v2, seleksi terkunci, test, dan merge. Jangan memakai Run all.
- Kandidat v2: satu epoch dan LR `1e-4`, dimulai dari base yang sama. Perlu rationale berdasarkan review valid. Tidak wajib menang; v1 tetap dipilih jika skornya lebih baik.
- Lisensi model Qwen ikut disalin ke model merged. Lisensi dataset MIT tidak menjadikan bobot Qwen berlisensi MIT.

## Hasil valid v1 aktual

Sumber asli: `t005-valid-v1-review/reports/valid-v1/metrics.json`, 190 contoh valid domain customer-service. Ini bukan hasil test in-domain/OOD.

| Metode | BLEU | chrF++ | BERTScore F1 | Exact match |
|---|---:|---:|---:|---:|
| Kamus | 34.282946 | 65.353719 | 0.838280 | 0.000000 |
| Base | 10.780524 | 42.934285 | 0.787421 | 0.000000 |
| Tuned v1 | 53.418941 | 75.848789 | 0.919552 | 0.089474 |

Tuned v1 lebih tinggi pada metrik valid tersebut, tetapi bukan jaminan semua kalimat benar atau bukti generalisasi OOD. BERTScore F1 bukan persentase akurasi. Skor base di sini berasal dari run evaluasi T-005; jangan menggantinya dengan baseline T-004 dari run berbeda.

## Audit kelengkapan sebelum push

| Artefak | Temuan |
|---|---|
| Prediksi dan metrik valid v1 | Tersedia; 190 ID unik cocok dengan input/reference/domain/split frozen |
| Manifest dan environment | Tersedia; hash prediksi/metrik/worksheet cocok, data/prompt/lexicon sesuai repo, hash adapter sama dengan bukti G1 |
| Arsip Fase 1 | Keenam berkas ekstraksi identik bytewise dengan ZIP asal; ZIP tidak di-commit |
| Review manusia | Worksheet yang tersedia masih 0/190 berlabel; belum ada reviewer/rationale |
| Training v2 dan valid-v2 | Belum ada artefak lokal yang membuktikan pelaksanaan |
| Selection dan lock | Belum tersedia |
| Kedua test final dan CSV gabungan | Belum tersedia; jangan memakai valid sebagai pengganti |
| Merged model dan bukti reload Qwen 3B | Belum tersedia; bobot memang tidak boleh masuk Git |

Enam berkas bukti Fase 1 di-commit pada `reports/t005-valid-v1-review/` agar rekan tim dapat mengaudit tanpa ZIP. Tautan artefak final Drive/Hugging Face dan bukti tahap lanjutan masih diperlukan untuk G2; kekurangan ini bukan alasan mengarang hasil atau menandai task selesai.

Verifikasi publikasi: suite `pytest -q` dijalankan ulang dan **124 passed**. BLEU dan chrF++ ketiga metode dihitung ulang dari CSV asli dan cocok dengan `metrics.json`; BERTScore dipertahankan dari hasil Colab, tidak dihitung ulang lokal. Pemeriksaan pola pada keenam berkas tidak menemukan token GitHub, private key, atau alamat email; ini bukan jaminan keamanan menyeluruh.

## Verifikasi yang benar-benar dijalankan

1. Preflight memakai adapter Qwen 3B asli yang diimpor dari arsip pengguna: valid 190, test in-domain 342, OOD 100. Ini pemeriksaan input dan adapter, bukan inferensi Qwen 3B.
2. Suite regresi: **124 passed** melalui `.venv/Scripts/python.exe -m pytest -q`, dengan batas thread BLAS/OpenMP. Ini perintah yang dijalankan target `make check`.
3. Smoke end-to-end memakai `trl-internal-testing/tiny-Qwen2ForCausalLM` revisi `dd5ab240989845a18dc176c6116b02bd74c19a5a`: evaluasi v1, training v2 tiga langkah, evaluasi v2, seleksi valid, kedua test split, merge, dan reload model tersimpan. V1 terpilih. Selisih logit maksimum setelah merge/reload `2.7939677238464355e-08`; generasi cocok.
4. BLEU/chrF++ dihitung oleh SacreBLEU dan BERTScore oleh encoder BERT kecil lokal sungguhan untuk smoke, bukan nilai buatan. Encoder smoke acak; skornya bukan bukti kemiripan semantik atau kualitas Qwen 3B. Konfigurasi produksi memakai `bert-base-multilingual-cased`.
5. Collector notebook dijalankan pada empat prediksi test smoke nyata: CSV gabungan dan laporan berhasil dibuat, ID unik, kedua split terwakili.
6. Ketujuh sel kode notebook lolos parsing; output notebook tidak disimpan. Eksekusi GPU Colab lengkap belum dilakukan melalui sesi ini.

Percobaan verifikasi paralel sempat kehabisan memori CPU; training smoke yang gagal dijalankan ulang secara serial dan berhasil. Satu kegagalan fixture merge diperbaiki dengan save/reload base sebelum membuat adapter; suite lengkap sesudah perbaikan lulus. Tidak ada pelonggaran validasi identitas adapter produksi.

## Langkah berikutnya

1. A1 mengambil branch `feat/T-005-evaluation` dan membaca [handoff G2](../docs/handoffs/G2-model-to-deploy.md). Publikasi progres ini tidak otomatis masuk main atau memindahkan owner T-005 dari A2.
2. Buat salinan worksheet `t005-valid-v1-review/reports/valid-v1/error_analysis.csv`, tinjau 190 baris, lalu isi hanya `error_codes` dan `notes`. Jangan menimpa artefak asli. Label tidak diisi otomatis.
3. Setelah review lengkap, lanjutkan Fase 2A dengan nama reviewer/rationale pada RUN Drive `/content/drive/MyDrive/BAKUIN/T-005/20261214T101316Z`. Jangan mengulang Fase 1 jika runtime/konteks yang sama masih tersedia. Runtime baru harus memulihkan konteks sebelum melanjutkan.
4. Setelah seleksi valid dikunci, Fase 3 menghasilkan skor test final, `reports/eval_predictions.csv` gabungan 442 baris, dan `reports/evaluation_report.md` pada folder RUN Drive. Ini artefak runtime yang berbeda dari laporan status repositori ini.
5. Fase 4 menghasilkan model penuh dan bukti reload. Model/bobot tetap di Drive; ZIP review hanya metadata, prediksi, review, serta log/kurva training v2.
6. Tautkan run final dan model pada handoff G2 sebelum A3/T-006. G2 tidak dinyatakan PASS otomatis.

Arsip yang diserahkan pengguna membuktikan Fase 1 dijalankan di Colab. Sesi ini mengaudit artefak unduhan, bukan menjalankan ulang inferensi GPU atau mengakses keadaan Drive saat ini. Jika review/v2/tahap lanjutan sudah dikerjakan di Drive, unduh bukti terbaru sebelum memperbarui status.
