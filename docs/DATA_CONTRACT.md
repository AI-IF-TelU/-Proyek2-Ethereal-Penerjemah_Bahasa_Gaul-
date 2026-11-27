# Data Contract

Kontrak ini mengikat dataset, script, dan model. Perubahan schema harus memperbarui file ini dan `schemas/`.

## Format

JSONL, satu objek per baris. Encoding UTF-8. Tidak ada baris kosong di file final.

## Field

| Field | Tipe | Wajib | Aturan |
|---|---|---|---|
| `id` | string | ya | Unik, pola `slang-000001` |
| `input` | string | ya | Kalimat informal, minimal 1 karakter |
| `output` | string | ya | Kalimat baku, minimal 1 karakter |
| `slang_terms` | array[string] | ya | Unik; boleh kosong jika tidak ada slang |
| `formal_terms` | array[string] | ya | Panjang sama dengan `slang_terms` |
| `domain` | enum | ya | media-sosial, customer-service, kampus, gaming, ecommerce, umum |
| `source` | string | ya | Nama sumber, mis. `stif`, `parallel-corpus` |
| `license` | string | ya | MIT, CC BY 4.0, research-only, unknown |
| `split` | enum | ya | train, valid, test_indomain, test_ood |
| `notes` | string | tidak | Catatan ambiguitas/entitas |

## Invariant

1. `input != output` setelah normalisasi kapitalisasi dan tanda baca.
2. `output` tidak menambah informasi yang tidak ada di `input`.
3. Nama entitas, angka, dan tautan dipertahankan.
4. Tidak ada PII: email, nomor telepon, alamat, username asli.
5. Tidak ada duplikat exact atau near-duplicate lintas split.
6. `test_indomain` dan `test_ood` tidak boleh muncul di train/valid.
7. `slang_terms` dan `formal_terms` harus align secara indeks.

## Split

| Split | Aturan |
|---|---|
| train | 70–80% data bersih |
| valid | 10–15%, untuk hyperparameter |
| test_indomain | Test resmi STIF atau split sumber |
| test_ood | 200–300 kalimat manual dari domain berbeda |

Split berdasarkan sumber/domain, bukan random baris.

## Contoh valid

```json
{"id":"slang-000001","input":"gw gak ngerti maksud lo","output":"Saya tidak memahami maksud Anda.","slang_terms":["gw","gak","lo"],"formal_terms":["saya","tidak","anda"],"domain":"media-sosial","source":"parallel-corpus","license":"research-only","split":"train","notes":""}
```

## Validasi

```bash
pytest -q tests/test_data_schema.py
```

Schema: `schemas/dataset.schema.json`.
