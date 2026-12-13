# T-005: status evaluasi dan merge

## Status

**Implementasi siap; T-005 SEDANG dan G2 belum PASS.** G1 telah diterima eksplisit oleh pengguna. Metadata run Qwen 3B dan verifikasi adapter checkpoint-200 tersimpan di `reports/g1-colab/`; hasil training ada di `reports/training_report.md`.

Belum ada skor final T-005 Qwen 3B, review semantik manusia, training v2 Qwen 3B, atau merged model final. Angka smoke tidak boleh dipakai sebagai hasil kualitas model dalam laporan penelitian.

## Implementasi

- `src/evaluate.py`: baseline kamus/base/tuned, BLEU, chrF++, BERTScore nyata, per-domain, CSV prediksi, worksheet E1-E8, dan manifest checksum. Default `valid`; test harus dipilih eksplisit.
- `src/finalize_model.py`: seleksi pada valid saja dengan provenance setara dan hash adapter yang cocok; merge tanpa kuantisasi, save, reload model penuh, perbandingan logit dan generasi.
- `notebooks/02_colab_evaluate_and_merge.ipynb`: fase terpisah untuk valid v1, review nyata, kandidat v2, seleksi terkunci, test, dan merge. Jangan memakai Run all.
- Kandidat v2: satu epoch dan LR `1e-4`, dimulai dari base yang sama. Perlu rationale berdasarkan review valid. Tidak wajib menang; v1 tetap dipilih jika skornya lebih baik.
- Lisensi model Qwen ikut disalin ke model merged. Lisensi dataset MIT tidak menjadikan bobot Qwen berlisensi MIT.

## Verifikasi yang benar-benar dijalankan

1. Preflight memakai adapter Qwen 3B asli yang diimpor dari arsip pengguna: valid 190, test in-domain 342, OOD 100. Ini pemeriksaan input dan adapter, bukan inferensi Qwen 3B.
2. Suite regresi: **124 passed** melalui `.venv/Scripts/python.exe -m pytest -q`, dengan batas thread BLAS/OpenMP. Ini perintah yang dijalankan target `make check`.
3. Smoke end-to-end memakai `trl-internal-testing/tiny-Qwen2ForCausalLM` revisi `dd5ab240989845a18dc176c6116b02bd74c19a5a`: evaluasi v1, training v2 tiga langkah, evaluasi v2, seleksi valid, kedua test split, merge, dan reload model tersimpan. V1 terpilih. Selisih logit maksimum setelah merge/reload `2.7939677238464355e-08`; generasi cocok.
4. BLEU/chrF++ dihitung oleh SacreBLEU dan BERTScore oleh encoder BERT kecil lokal sungguhan untuk smoke, bukan nilai buatan. Encoder smoke acak; skornya bukan bukti kemiripan semantik atau kualitas Qwen 3B. Konfigurasi produksi memakai `bert-base-multilingual-cased`.
5. Collector notebook dijalankan pada empat prediksi test smoke nyata: CSV gabungan dan laporan berhasil dibuat, ID unik, kedua split terwakili.
6. Ketujuh sel kode notebook lolos parsing; output notebook tidak disimpan. Eksekusi GPU Colab lengkap belum dilakukan melalui sesi ini.

Percobaan verifikasi paralel sempat kehabisan memori CPU; training smoke yang gagal dijalankan ulang secara serial dan berhasil. Satu kegagalan fixture merge diperbaiki dengan save/reload base sebelum membuat adapter; suite lengkap sesudah perbaikan lulus. Tidak ada pelonggaran validasi identitas adapter produksi.

## Langkah berikutnya

1. Buka notebook T-005 di Colab, aktifkan GPU, unggah ZIP sumber sesuai `notebooks/README.md`, jalankan setup dan **Fase 1 saja**.
2. Kirim `t005-valid-v1-review.zip`. Worksheet berisi 190 prediksi valid yang perlu ditinjau nyata; belum ada label semantik yang diisi otomatis.
3. Selesaikan review E1-E8/OK, reviewer dan rationale sebelum Fase 2. Jangan mengubah data/prompt frozen.
4. Setelah seleksi valid dikunci, Fase 3 menghasilkan skor test final, `reports/eval_predictions.csv` gabungan 442 baris, dan `reports/evaluation_report.md` pada folder RUN Drive. Ini artefak runtime yang berbeda dari laporan status repositori ini.
5. Fase 4 menghasilkan model penuh dan bukti reload. Model/bobot tetap di Drive; ZIP review hanya metadata, prediksi, review, serta log/kurva training v2.
6. Tautkan run final dan model pada handoff G2 sebelum A3/T-006. G2 tidak dinyatakan PASS otomatis.

Runtime Colab pengguna belum dapat dikendalikan dari sesi ini: browser relay tersedia tetapi ekstensi belum terhubung. Folder Drive pengguna juga bukan filesystem lokal. Tidak ada training GPU, review manusia, atau hasil final yang dipalsukan untuk melewati prasyarat tersebut.
