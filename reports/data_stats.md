# Statistik Cleaning, Deduplikasi & Split Dataset (`v1.1-mit-clean`)

Dihasilkan otomatis oleh `src/prepare_data.py`.

## 1. Ringkasan Sumber

| Sumber | Lisensi | Mentah | Lolos Bersih (Interim) | Dibuang | Retensi | Status Split Final |
|---|---|---:|---:|---:|---:|---|
| `stif` | MIT | 2,499 | 2,259 | 240 | 90.4% | Masuk `train`/`valid`/`test_indomain` |
| `parallel-corpus` | research-only (no `LICENSE`) | 4,909 | 3,805 | 1,104 | 77.5% | Dikecualikan (`0` baris di `data/processed/`) |
| **Total Interim** | — | **7,408** | **6,064** | **1,344** | **81.9%** | **Hanya MIT masuk final** |

- Breakdown STIF MIT bersih per split asli: `train=1727`, `dev=190`, `test=342`.

## 2. Rincian Alasan Pembuangan

| Alasan | `stif` | `parallel-corpus` (interim) |
|---|---:|---:|
| PII mentah (email/HP/angka panjang >= 12 digit/alamat RT-RW) | 2 | 171 |
| Placeholder kontak (`xxxemailxxx`/`xxxphonexxx`) | 45 | 0 |
| Kode resi/invoice alfanumerik, fragmen ID pesanan (>= 6 `xxxnumberxxx`), ID bertanda `-`/`inv/`, struk `sn/ref`, atau nomor termasking `+ ... xx` | 31 | 126 |
| Inkonsistensi angka input vs output atau artefak pengulangan `3 3` | 46 | 36 |
| Spam/promosi olshop | 0 | 41 |
| Kosong atau < 3 kata | 0 | 689 |
| > 100 kata | 0 | 23 |
| Rasio panjang output/input ekstrem (<0.4 atau >2.5) | 2 | 0 |
| Identik setelah normalisasi kapitalisasi & tanda baca | 109 | 4 |
| Dominan bahasa Inggris | 4 | 3 |
| Duplikat exact | 1 | 10 |
| Near-duplicate (Jaccard 3-gram >= 0.90) | 0 | 1 |

## 3. Distribusi Panjang Kalimat STIF MIT Bersih (Jumlah Kata)

| Sisi | Min | Median | Rata-rata | Maks |
|---|---:|---:|---:|---:|
| `input` (informal) | 3 | 12.0 | 12.7 | 26 |
| `output` (baku) | 3 | 12.0 | 12.5 | 28 |

## 4. Kamus Gabungan MIT (`data/lexicon/combined_slang.json`)

- Entri valid `combined_slang_words.txt`: **1,016**
- Entri valid `indo-collex` TSV: **2,622**
- Entri valid `indo-collex` `full.csv`: **2,124**
- Total entri unik kamus gabungan: **3,506**

## 5. Sampel Cleaning STIF MIT (Before -> After)

1. Raw in: `alhamdulillah stlh libur xxxnumberxxx hari onbid lgsg dikasih orderan , food lg . thanks xxxuserxxx cc`  
   Clean in: `alhamdulillah stlh libur 3 hari onbid lgsg dikasih orderan, food lg. thanks`  
   Clean out: `Alhamdulillah setelah libur 3 hari onbid langsung diberi order, makanan lagi. Terima kasih.`
2. Raw in: `selamat sore min . saya mau pesan tiket ka via web , tetapi selalu tertulis " terjadi kesalahan pada sistem " mohon solusinya . terima kasih`  
   Clean in: `selamat sore min. saya mau pesan tiket ka via web, tetapi selalu tertulis "terjadi kesalahan pada sistem" mohon solusinya. terima kasih`  
   Clean out: `Selamat sore admin. Saya mau pesan tiket ka via web tetapi selalu tertulis, "terjadi kesalahan pada sistem" mohon solusinya. Terima kasih.`
3. Raw in: `iya kak terimakasih . tapi tadi sudah datang ke galeri indosatnya langsung . sudah normal lagi`  
   Clean in: `iya kak terimakasih. tapi tadi sudah datang ke galeri indosatnya langsung. sudah normal lagi`  
   Clean out: `Iya kak terima kasih. Tetapi tadi sudah datang ke galeri indosatnya langsung. Sudah normal kembali.`
4. Raw in: `malam min xxxuserxxx xxxuserxxx situs kalian error ya . mau order dari siang tadi ga bisa2 .`  
   Clean in: `malam min situs kalian error ya. mau order dari siang tadi ga bisa2.`  
   Clean out: `Malam admin, apakah situs kalian error? Mau order dari siang tadi tidak bisa-bisa.`
5. Raw in: `min pembelian token pln apa ada kendala , ini blm masuk udah xxxnumberxxx jam lebih ?`  
   Clean in: `min pembelian token pln apa ada kendala, ini blm masuk udah 3 jam lebih?`  
   Clean out: `Admin, pembelian token pln apa ada kendala? Ini belum masuk sudah 3 jam lebih.`

## 6. Ringkasan Split Final (`v1.1-mit-clean`) & Audit Kualitas

| Split | Jumlah | Domain | Sumber | Lisensi | Rata-rata Token (`in`/`out`) |
|---|---:|---|---|---|---:|
| `train` | 1,727 | customer-service (1727) | stif (1727) | MIT (1727) | 12.7 / 12.5 |
| `valid` | 190 | customer-service (190) | stif (190) | MIT (190) | 12.3 / 12.2 |
| `test_indomain` | 342 | customer-service (342) | stif (342) | MIT (342) | 13.0 / 12.9 |
| `test_ood` | 100 | gaming (50), kampus (50) | manual-ood-a1 (50), manual-ood-a2 (50) | MIT (100) | 10.8 / 12.4 |
| **Total Final** | **2,359** | — | — | **100% MIT** | **12.6 / 12.5** |

- Versi dataset disetujui: **`v1.1-mit-clean`** (100% berlisensi `MIT`).
- `parallel-corpus` dikecualikan penuh dari split final: **0 baris masuk** (3,805 baris interim berstatus `research-only` tanpa `LICENSE` eksplisit tidak digunakan).
- Baris `train`/`valid`/`test_indomain` yang dibuang oleh audit anti-leakage lintas split: **0**.
- Audit kode resi/invoice alfanumerik & fragmen ID pesanan pada `train`/`valid`/`test_indomain`: **0 (PASS)**.
- Audit artefak pengulangan `3 3` & inkonsistensi angka input vs output pada `train`/`valid`/`test_indomain`: **0 (PASS)**.
- Audit duplikat exact & near-duplicate (`Jaccard 3-gram >= 0.90`) lintas 4 split: **0 kebocoran (PASS)**.
