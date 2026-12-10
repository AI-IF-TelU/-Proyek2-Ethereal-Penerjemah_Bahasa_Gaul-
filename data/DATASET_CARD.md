# Dataset Card — BAKUIN

## Ringkasan

Dataset paralel kalimat bahasa Indonesia informal/slang → bahasa Indonesia baku untuk fine-tuning QLoRA `Qwen2.5-3B-Instruct` pada proyek **BAKUIN (Kelompok Ethereal)**. Total data final berjumlah **2.849 pasangan kalimat bersih** lintas 4 split.

## Sumber & Lisensi

| Sumber | Split Tujuan | Jumlah Final | Lisensi | Catatan |
|---|---|---:|---|---|
| [STIF-Indonesia](https://github.com/haryoa/stif-indonesia) | `train`, `valid`, `test_indomain` | 2.339 | MIT | Domain `customer-service` (Wibowo et al., IALP 2020) |
| [Parallel corpus for lexical normalization](https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization) | `train`, `valid` | 410 | `research-only` (tanpa file `LICENSE` eksplisit; sitasi paper UI) | Subset kualitas tinggi domain `media-sosial` |
| Kurasi Manual Tim Ethereal (`A1` + `A2`) | `test_ood` | 100 | MIT | Domain OOD murni: `gaming` (50) & `kampus` (50) |

> Lihat detail audit mentah dan commit hash tiap sumber pada [`SOURCES.md`](SOURCES.md) serta laporan statistik di [`../reports/data_stats.md`](../reports/data_stats.md).

## Skema

Format JSONL (UTF-8, satu objek per baris) sesuai `schemas/dataset.schema.json` dan `docs/DATA_CONTRACT.md`:

| Field | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `id` | string | ya | Unik (`slang-000001` dst. atau `ood-0001`–`ood-0100`) |
| `input` | string | ya | Kalimat informal |
| `output` | string | ya | Kalimat baku |
| `domain` | enum | ya | `media-sosial`, `customer-service`, `kampus`, `gaming`, `ecommerce`, `umum` |
| `source` | string | ya | `stif`, `parallel-corpus`, `manual-ood-a1`, `manual-ood-a2` |
| `license` | string | ya | `MIT`, `research-only` |
| `split` | enum | ya | `train`, `valid`, `test_indomain`, `test_ood` |
| `slang_terms` | array[string] | tidak | Opsional di `train`/`valid`; terisi lengkap pada `test_ood` |
| `formal_terms` | array[string] | tidak | Opsional; berpasangan 1-ke-1 dengan `slang_terms` |
| `notes` | string | tidak | Catatan ambiguitas/entitas/asal pasangan |

## Statistik Final (`T-003`)

| Split | Jumlah | Domain Dominan | Rata-rata Token (`input` / `output`) |
|---|---:|---|---:|
| `train` | 2.132 | `customer-service` (1.796), `media-sosial` (336) | 12,8 / 12,5 |
| `valid` | 270 | `customer-service` (196), `media-sosial` (74) | 12,0 / 11,9 |
| `test_indomain` | 347 | `customer-service` (347) | 13,0 / 12,9 |
| `test_ood` | 100 | `gaming` (50), `kampus` (50) | 10,8 / 12,4 |
| **Total** | **2.849** | **4 domain** | **12,6 / 12,5** |

## Proses Cleaning & Anti-Leakage

1. **Sanitasi PII & placeholder:** membuang 171 baris PII mentah (email/HP/angka panjang), 45 baris placeholder kontak (`xxxemailxxx`/`xxxphonexxx`), serta mengganti placeholder netral STIF (`xxxnumberxxx` → `3`, `xxxdatexxx` → `12 Mei`, dll.) secara deterministik.
2. **Normalisasi & filter kualitas:** detokenisasi spasi tanda baca STIF, kapitalisasi awal kalimat, membuang spam promosi (53), baris <3 atau >100 kata (718), rasio panjang ekstrem (3), pasangan identik setelah normalisasi (115), dan baris dominan Inggris (5).
3. **Penyaringan ketat `parallel-corpus`:** dari 3.943 baris interim, dipilih **410** pasangan beroutput baku bersih (bebas tawa `wkwk`/`haha`, partikel informal, huruf berulang 3x+, dan memiliki perubahan leksikal nyata) untuk masuk `train`/`valid`.
4. **Deduplikasi & anti-leakage lintas split:** exact + near-duplicate Jaccard 3-gram (≥ 0,90) memastikan **0 kebocoran** antara `train`/`valid` dengan `test_indomain`/`test_ood`, serta domain `gaming` & `kampus` terisolasi khusus di `test_ood`.

## Contoh Data

- **`train` (`stif`):**  
  Input: `malam min situs kalian error ya. mau order dari siang tadi ga bisa2.`  
  Output: `Malam admin, apakah situs kalian error? Mau order dari siang tadi tidak bisa-bisa.`
- **`test_ood` (`gaming`):**  
  Input: `sini ngendok dulu di rumput, ntar kita hbd musuhnya pas mereka lewat`  
  Output: `Mari bersembunyi dulu di semak-semak, nanti kita sergap lawan secara tiba-tiba saat mereka melintas.`
- **`test_ood` (`kampus`):**  
  Input: `padimna kalian semua? kerja kelompok di perpus lantai 2 udah mau dimulai`  
  Output: `Kalian semua sedang berada di mana? Kerja kelompok di perpustakaan lantai 2 sudah akan dimulai.`

## Anotasi & Review

- Panduan lengkap: [`../docs/DATA_CONTRACT.md`](../docs/DATA_CONTRACT.md).
- 100 pasangan `test_ood` disusun dari 50 kurasi gaya chat `A1` (`ood-0001`–`ood-0050`) dan 50 kurasi `A2` (`ood-0051`–`ood-0100`, direview & dikonfirmasi `A1` termasuk kasus `M35` & `M40`).

## Bias dan Keterbatasan

- Data training didominasi domain `customer-service` (STIF) dan sebagian `media-sosial`; generalisasi ke domain `gaming` & `kampus` diuji ketat melalui `test_ood`.
- Slang berkembang cepat dan variasi dialek daerah penuh tidak tercakup.

## Intended Use & Out-of-Scope

- **Intended use:** fine-tuning QLoRA model penerjemah informal → baku bahasa Indonesia, evaluasi *before/after*, dan demo lokal Ollama.
- **Out-of-scope:** dokumen hukum/medis resmi, ujaran kebencian, atau teks dengan data pribadi asli.
