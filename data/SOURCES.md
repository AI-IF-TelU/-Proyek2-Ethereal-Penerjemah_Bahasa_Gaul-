# Sumber Data

Catat setiap sumber sebelum data diunduh. Jangan commit data mentah yang lisensinya tidak jelas atau di folder `data/raw/`.

| Sumber | URL | Level | Ukuran | Lisensi | Tanggal Akses / Commit | Status | Catatan |
|---|---|---|---|---|---|---|---|
| STIF-Indonesia | https://github.com/haryoa/stif-indonesia | Kalimat | 1.922 train / 214 dev / 363 test pasang | MIT (`LICENSE`) | `2026-12-07` (`4bb2d90`) | Sudah diunduh (`data/raw/stif`) | Domain customer service; file `.inf`/`.for`; berisi placeholder `xxxuserxxx`/`xxxnumberxxx` |
| Parallel corpus | https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization | Kalimat | 4.909 blok pasangan | Tidak eksplisit (no `LICENSE`, sitasi paper di `README.md`) | `2026-12-07` (`9b8aacb`) | Dikecualikan dari `data/processed/` (`v1.1-mit-clean`) | **Jangan commit mentah**; Instagram; dikeluarkan dari split final mulai `2026-12-13` karena lisensi belum eksplisit dan noise/spam target |
| IndoCollex | https://github.com/haryoa/indo-collex | Kata/frasa | `full.csv` 2.126 baris + kamus TSV 2.624 baris | MIT (`LICENSE`) | `2026-12-07` (`df626e8`) | Sudah diunduh (`data/raw/lexicon/indo-collex`) | Transformasi kata & kamus evaluasi/baseline |
| Combined slang (`NLP_bahasa_resources`) | https://github.com/louisowen6/NLP_bahasa_resources | Kata | 1.018 entri JSON | MIT (`LICENSE`) | `2026-12-07` (`cdf1278`) | Sudah diunduh (`data/raw/lexicon/nlp-bahasa-resources`) | Kamus JSON `combined_slang_words.txt` untuk baseline kamus |
| Kamus Alay | https://github.com/nasalsabila/kamus-alay | Kata | 3.592 kata | Tidak jelas | — | Opsional (belum diunduh) | Jangan redistribusi mentah; belum dibutuhkan untuk MVP |
| Social Media Slang KBBI | https://data.mendeley.com/datasets/2682hdcnd9/1 | Kata + contoh | Bervariasi | CC BY 4.0 | — | Opsional (belum diunduh) | Sumber cadangan jika butuh tambahan slang |
| Indonesian Regional Slang | https://data.mendeley.com/datasets/mrfc9mb2yt/1 | Kata | Bervariasi | CC BY 4.0 | — | Opsional (belum diunduh) | Sumber cadangan untuk serapan regional |

## Hasil Audit Struktur File Mentah (2026-12-07)

1. **`data/raw/stif/data/labelled/`** (`MIT`, commit `4bb2d90`):
   - Format: pasangan file teks sejajar per baris (`.inf` = informal, `.for` = formal):
     - `train.inf` / `train.for`: **1.922** baris
     - `dev.inf` / `dev.for`: **214** baris
     - `test.inf` / `test.for`: **363** baris
   - Catatan cleaning untuk `T-002`: tanda baca dipisahkan spasi (`order , makanan .`) dan memuat token anonimisasi `xxxuserxxx`, `xxxnumberxxx`.
2. **`data/raw/parallel/parralel-corpus.txt`** (tidak ada file `LICENSE`, commit `9b8aacb`):
   - Format: **19.666** baris total, berisi **4.909** blok pasangan dengan pemisah baris `-----------------------------------------------------` (antara input dan target) serta `~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~` (antar-blok).
   - Catatan cleaning untuk `T-002`: target banyak masih *lowercase*, memakai `[mention]`, atau hanya memperbaiki spasi/tanda baca (`input == output` setelah normalisasi). Wajib disaring ketat.
3. **`data/raw/lexicon/indo-collex/`** (`MIT`, commit `df626e8`):
   - `data/full.csv`: **2.126** baris (header: `no,transformed,original-for,transformation`).
   - `data/informal_to_formal/`: `train.csv` (1.483 baris), `dev.csv` (176 baris), `test.csv` (214 baris).
   - `dict/inforformal-formal-Indonesian-dictionary.tsv`: **2.624** baris (header: `informal\tformal`).
4. **`data/raw/lexicon/nlp-bahasa-resources/`** (`MIT`, commit `cdf1278`):
   - `combined_slang_words.txt`: JSON dictionary **1.018** pasangan slang → formal dalam 1 baris.
   - Pendukung tambahan: `combined_root_words.txt` (28.010 kata dasar) dan `combined_stop_words.txt` (675 baris).

## Aturan

1. Catat tanggal akses dan versi/commit.
2. Simpan file mentah di `data/raw/` (ter-ignore Git); jangan diedit manual.
3. Data dengan lisensi tidak jelas (`Parallel corpus`, `Kamus Alay`): simpan link dan skrip unduh, bukan file mentah di repo publik.
4. Setiap dataset baru harus memperbarui file ini dan `DATASET_CARD.md`.
