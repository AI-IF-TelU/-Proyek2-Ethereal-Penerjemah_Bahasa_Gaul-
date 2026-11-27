# Sumber Data

Catat setiap sumber sebelum data diunduh. Jangan commit data mentah yang lisensinya tidak jelas.

| Sumber | URL | Level | Ukuran | Lisensi | Status | Catatan |
|---|---|---|---|---:|---|---|---|
| STIF-Indonesia | https://github.com/haryoa/stif-indonesia | Kalimat | 1.922 train / 214 dev / 363 test | MIT | Belum diunduh | Domain customer service |
| Parallel corpus | https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization | Kalimat | 4.910 pasang | Tidak eksplisit | Belum diunduh | Instagram; banyak noise |
| IndoCollex | https://github.com/haryoa/indo-collex | Kata/frasa | ~2.100 pasangan + 2.600+ kamus | MIT | Belum diunduh | Transformasi kata |
| Kamus Alay | https://github.com/nasalsabila/kamus-alay | Kata | 3.592 kata | Tidak jelas | Belum diunduh | Jangan redistribusi mentah |
| Combined slang | https://github.com/louisowen6/NLP_bahasa_resources | Kata | 1.018 entri | MIT | Belum diunduh | Kamus gabungan |
| Social Media Slang KBBI | https://data.mendeley.com/datasets/2682hdcnd9/1 | Kata + contoh | Bervariasi | CC BY 4.0 | Belum diunduh | Cek file aktual |
| Indonesian Regional Slang | https://data.mendeley.com/datasets/mrfc9mb2yt/1 | Kata | Bervariasi | CC BY 4.0 | Belum diunduh | Slang regional |

## Aturan

1. Catat tanggal akses dan versi/commit.
2. Simpan file mentah di `data/raw/`; jangan diedit manual.
3. Data dengan lisensi tidak jelas: simpan link dan skrip unduh, bukan file mentah di repo publik.
4. Setiap dataset baru harus memperbarui file ini dan `DATASET_CARD.md`.
