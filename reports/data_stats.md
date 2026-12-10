# Statistik Cleaning & Deduplikasi Dataset (T-002)

Dihasilkan otomatis oleh `src/prepare_data.py`.

## 1. Ringkasan Sumber

| Sumber | Mentah | Lolos Bersih | Dibuang | Retensi |
|---|---:|---:|---:|---:|
| `stif` | 2,499 | 2,339 | 160 | 93.6% |
| `parallel-corpus` | 4,909 | 3,943 | 966 | 80.3% |
| **Total** | **7,408** | **6,282** | **1,126** | **84.8%** |

- Breakdown STIF bersih per split asli: `train=1796`, `dev=196`, `test=347`.

## 2. Rincian Alasan Pembuangan

| Alasan | `stif` | `parallel-corpus` |
|---|---:|---:|
| PII mentah (email/HP/angka panjang) | 0 | 171 |
| Placeholder kontak (`xxxemailxxx`/`xxxphonexxx`) | 45 | 0 |
| Spam/promosi olshop | 0 | 53 |
| Kosong atau < 3 kata | 0 | 694 |
| > 100 kata | 0 | 24 |
| Rasio panjang output/input ekstrem (<0.4 atau >2.5) | 3 | 0 |
| Identik setelah normalisasi kapitalisasi & tanda baca | 111 | 4 |
| Dominan bahasa Inggris | 0 | 5 |
| Duplikat exact | 1 | 13 |
| Near-duplicate (Jaccard 3-gram >= 0.90) | 0 | 2 |

## 3. Distribusi Panjang Kalimat (Jumlah Kata)

| Sisi | Min | Median | Rata-rata | Maks |
|---|---:|---:|---:|---:|
| `input` (informal) | 3 | 9.0 | 12.5 | 97 |
| `output` (baku) | 3 | 9.0 | 12.5 | 100 |

## 4. Kamus Gabungan MIT (`data/lexicon/combined_slang.json`)

- Entri valid `combined_slang_words.txt`: **1,016**
- Entri valid `indo-collex` TSV: **2,622**
- Entri valid `indo-collex` `full.csv`: **2,124**
- Total entri unik kamus gabungan: **3,506**

## 5. Sampel Cleaning (Before -> After)

### STIF (`customer-service`)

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

### Parallel Corpus (`media-sosial`)

1. Raw in: `Selamat ulang tahun kakak tulus semoga panjang umur kakak,sehat selalu juga,murah rezeki ya kakak dan jangan sombong kalo sukses di karirnya aminn @tulusm`  
   Clean in: `Selamat ulang tahun kakak tulus semoga panjang umur kakak,sehat selalu juga,murah rezeki ya kakak dan jangan sombong kalo sukses di karirnya aminn`  
   Clean out: `Selamat ulang tahun kakak tulus semoga panjang umur kakak,sehat selalu juga,murah rezeki ya kakak dan jangan sombong kalau sukses dikarirnya amin.`
2. Raw in: `Birthday yg keberpa kak?`  
   Clean in: `Birthday yg keberpa kak?`  
   Clean out: `Birthday yang keberapa kak?`
3. Raw in: `Eh ada @ghessawarsana . Eeeehhhh`  
   Clean in: `Eh ada. Eeeehhhh`  
   Clean out: `Eh ada. Eh.`
4. Raw in: `Hallo kakak tulus`  
   Clean in: `Hallo kakak tulus`  
   Clean out: `Halo kakak tulus.`
5. Raw in: `Ngefans banget sama kaka? sukses selalu ka? @tulusm`  
   Clean in: `Ngefans banget sama kaka? sukses selalu ka?`  
   Clean out: `Fan banget sama kakak? Sukses selalu kak?`

## 6. Ringkasan Split Final (`T-003`) & Audit Anti-Leakage

| Split | Jumlah | Domain | Sumber |
|---|---:|---|---|
| `train` | 2,132 | customer-service (1796), media-sosial (336) | parallel-corpus (336), stif (1796) |
| `valid` | 270 | customer-service (196), media-sosial (74) | parallel-corpus (74), stif (196) |
| `test_indomain` | 347 | customer-service (347) | stif (347) |
| `test_ood` | 100 | gaming (50), kampus (50) | manual-ood-a1 (50), manual-ood-a2 (50) |
| **Total Final** | **2,849** | — | — |

- Subset `parallel-corpus` lolos filter ketat (`T-003`): **410** pasang (disaring dari 3,943 interim).
- Baris `train`/`valid` yang dibuang oleh audit anti-leakage terhadap `test_indomain`/`test_ood`: **0**.
- Audit duplikat exact & near-duplicate lintas 4 split: **0 kebocoran (PASS)**.
