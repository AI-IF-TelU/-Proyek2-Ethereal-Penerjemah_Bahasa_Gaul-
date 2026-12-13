# Dataset Card — BAKUIN

## Ringkasan

Dataset paralel kalimat bahasa Indonesia informal/slang → bahasa Indonesia baku untuk fine-tuning QLoRA `Qwen2.5-3B-Instruct` pada proyek **BAKUIN (Kelompok Ethereal)**. Versi dataset final yang disetujui untuk training adalah **`v1.1-mit-clean`** (13 Desember 2026) dengan total **2.359 pasangan kalimat bersih** lintas 4 split dan lisensi **100% `MIT`**.

## Sumber & Lisensi

| Sumber | Split Tujuan | Jumlah Final | Lisensi | Catatan |
|---|---|---:|---|---|
| [STIF-Indonesia](https://github.com/haryoa/stif-indonesia) | `train`, `valid`, `test_indomain` | 2.259 | MIT | Domain `customer-service` (Wibowo et al., IALP 2020) |
| Kurasi Manual Tim Ethereal (`A1` + `A2`) | `test_ood` | 100 | MIT | Domain OOD murni: `gaming` (50) & `kampus` (50) |
| [Parallel corpus for lexical normalization](https://github.com/ir-nlp-csui/parallel-corpus-for-lexical-normalization) | — *(dikecualikan)* | 0 | `research-only` (tanpa file `LICENSE` eksplisit) | Dikecualikan dari `data/processed/` mulai `v1.1-mit-clean` karena lisensi belum eksplisit serta temuan spam/iklan dan normalisasi rusak |

> Lihat detail audit mentah dan commit hash tiap sumber pada [`SOURCES.md`](SOURCES.md) serta laporan statistik di [`../reports/data_stats.md`](../reports/data_stats.md).

## Skema

Format JSONL (UTF-8, satu objek per baris) sesuai `schemas/dataset.schema.json` dan `docs/DATA_CONTRACT.md`:

| Field | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `id` | string | ya | Unik (`slang-000001`–`slang-002259` atau `ood-0001`–`ood-0100`) |
| `input` | string | ya | Kalimat informal |
| `output` | string | ya | Kalimat baku |
| `domain` | enum | ya | `customer-service` (`train`/`valid`/`test_indomain`), `gaming` & `kampus` (`test_ood`) |
| `source` | string | ya | `stif`, `manual-ood-a1`, `manual-ood-a2` |
| `license` | string | ya | `MIT` (100% pada `v1.1-mit-clean`) |
| `split` | enum | ya | `train`, `valid`, `test_indomain`, `test_ood` |
| `slang_terms` | array[string] | tidak | Opsional di `train`/`valid`; terisi lengkap pada `test_ood` |
| `formal_terms` | array[string] | tidak | Opsional; berpasangan 1-ke-1 dengan `slang_terms` |
| `notes` | string | tidak | Catatan ambiguitas/entitas/asal pasangan |

## Statistik Final (`v1.1-mit-clean`)

| Split | Jumlah | Domain Dominan | Sumber & Lisensi | Rata-rata Token (`input` / `output`) |
|---|---:|---|---|---:|
| `train` | 1.727 | `customer-service` (1.727) | `stif` (`MIT`) | 12,7 / 12,5 |
| `valid` | 190 | `customer-service` (190) | `stif` (`MIT`) | 12,3 / 12,2 |
| `test_indomain` | 342 | `customer-service` (342) | `stif` (`MIT`) | 13,0 / 12,9 |
| `test_ood` | 100 | `gaming` (50), `kampus` (50) | `manual-ood-a1` (50), `manual-ood-a2` (50) (`MIT`) | 10,8 / 12,4 |
| **Total** | **2.359** | **3 domain aktif** | **100% `MIT`** | **12,6 / 12,5** |

## Proses Cleaning, Audit A2 & Anti-Leakage (`v1.1-mit-clean`)

1. **Pengecualian sumber non-MIT (`parallel-corpus`):** seluruh 410 pasangan `parallel-corpus` yang sempat masuk pada draf awal G0 dikeluarkan dari `train.jsonl` dan `valid.jsonl` karena ketiadaan file `LICENSE` eksplisit serta ditemukannya iklan/promosi dan normalisasi keliru (mis. `u,u` → `untuk,untuk`, `ngapain` → `mengapai`). Seluruh split final kini **100% `MIT`**.
2. **Sanitasi PII, kode resi & placeholder STIF:** membuang 45 baris placeholder kontak (`xxxemailxxx`/`xxxphonexxx`), 2 baris PII alamat hunian lengkap (`RT/RW`/`Kp.`), dan 31 baris yang memuat kode resi/invoice/tiket alfanumerik mentah (mis. `eg713315489kr`, `bl1913selqlqinv`, `id191432841909e`), fragmen ID pesanan (`>= 6` token `xxxnumberxxx` beruntun), ID bertanda `-`, path invoice `inv/`/`ivr/`, struk pulsa `sn/ref`, atau nomor termasking `+ ... xx`. Token `xxxnumberxxx` beruntun (2–5 token) diringkas menjadi satu placeholder sebelum substitusi deterministik (`xxxnumberxxx` → `3`, `xxxdatexxx` → `12 Mei`, dll.) sehingga **0 artefak `3 3`**, sekaligus membersihkan tanda baca sisa penghapusan mention (`,.`/`,` sebelum `?`/`!`, titik di awal kalimat) dan karakter kontrol Unicode tak kasatmata.
3. **Konsistensi angka & kualitas normalisasi:** membuang 46 baris STIF dengan inkonsistensi angka input vs output (dengan tetap mempertahankan reduplikasi angka `2` khas bahasa Indonesia seperti `bisa2` → `bisa-bisa`), 4 baris berbahasa Inggris penuh, 2 baris rasio panjang ekstrem, dan 109 baris identik setelah normalisasi kapitalisasi & tanda baca.
4. **Deduplikasi & anti-leakage lintas split:** exact + near-duplicate Jaccard 3-gram (`>= 0,90`) dengan prioritas preservasi `test` > `dev` > `train` memastikan **0 kebocoran** lintas seluruh 4 split (`train`, `valid`, `test_indomain`, `test_ood`), serta domain `gaming` & `kampus` terisolasi penuh di `test_ood`.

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
- Revisi `v1.1-mit-clean` (2026-12-13) menindaklanjuti 3 temuan audit kualitas & lisensi dari `A2` (Marthin) sebelum training final `T-004`/`T-005`.

## Bias dan Keterbatasan

- Data training (`train`/`valid`) bersumber murni dari domain `customer-service` (STIF, MIT) agar legalitas dan kualitas target terjaga; generalisasi lintas domain ke `gaming` & `kampus` diuji ketat melalui `test_ood`.
- Slang berkembang cepat dan variasi dialek daerah penuh tidak tercakup.

## Intended Use & Out-of-Scope

- **Intended use:** fine-tuning QLoRA model penerjemah informal → baku bahasa Indonesia, evaluasi *before/after*, dan demo lokal Ollama.
- **Out-of-scope:** dokumen hukum/medis resmi, ujaran kebencian, atau teks dengan data pribadi asli.
