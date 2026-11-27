# Dataset Card — BAKUIN

> Template. Isi setelah data final tersedia.

## Ringkasan

Dataset paralel kalimat bahasa Indonesia informal/slang → bahasa Indonesia baku.

## Sumber

Lihat `SOURCES.md`.

## Skema

File JSONL dengan field:

| Field | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `id` | string | ya | Unik |
| `input` | string | ya | Kalimat informal |
| `output` | string | ya | Kalimat baku |
| `slang_terms` | array[string] | ya | Istilah yang dinormalisasi |
| `formal_terms` | array[string] | ya | Padanan baku |
| `domain` | string | ya | media-sosial, customer-service, kampus, gaming, ecommerce, umum |
| `source` | string | ya | Nama sumber |
| `license` | string | ya | MIT, CC BY 4.0, research-only, unknown |
| `split` | string | ya | train, valid, test_indomain, test_ood |
| `notes` | string | tidak | Ambiguitas/entitas |

## Statistik

| Split | Jumlah | Domain dominan | Rata-rata token |
|---|---:|---|---:|
| Train | TBD | TBD | TBD |
| Valid | TBD | TBD | TBD |
| Test in-domain | TBD | TBD | TBD |
| Test OOD | TBD | TBD | TBD |

## Proses cleaning

- Hapus duplikat exact/near-duplicate.
- Hapus PII dan placeholder.
- Buang pasangan yang hanya berbeda kapitalisasi/tanda baca.
- Validasi alignment makna.
- Split berdasarkan sumber/domain.

## Anotasi

- Panduan lengkap: `docs/DATA_CONTRACT.md`.
- 10% sampel direview silang.
- Konflik diputuskan oleh Data Engineer + QA.

## Bias dan keterbatasan

- Slang berubah cepat.
- Distribusi domain tidak seimbang.
- Sebagian data berasal dari media sosial.
- Tidak mencakup semua dialek regional.

## Intended use

- Fine-tuning penerjemah informal → baku.
- Evaluasi model bahasa Indonesia.
- Demo lokal.

## Out-of-scope

- Dokumen hukum/medis resmi.
- Konten dewasa/ujaran kebencian.
- Data pribadi.
