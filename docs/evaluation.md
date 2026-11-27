# Evaluasi

## Test set

| Test | Jumlah | Sumber |
|---|---:|---|
| In-domain | 300–363 | STIF test |
| OOD | 200–300 | Manual, domain berbeda |
| Word-level | 500 | Lexicon |
| Human eval | 100 | Stratified sample |

## Baseline

1. Dictionary replacement.
2. Base Qwen2.5-3B dengan prompt yang sama.
3. Fine-tuned Qwen2.5-3B.

## Metrik

- chrF++ (utama).
- BLEU (pembanding).
- BERTScore.
- Akurasi istilah.
- Human adequacy/fluency/formality 1–5.
- OOD accuracy.

## Protokol human evaluation

- Dua penilai per sampel.
- Sampel stratified per kategori.
- Simpan di `reports/human_eval.csv`.
- Laporkan agreement.

## Format prediksi

```csv
id,input,reference,base_output,tuned_output,dictionary_output,correct_base,correct_tuned,notes
```

## Error taxonomy

| Kode | Error |
|---|---|
| E1 | Slang tidak diterjemahkan |
| E2 | Makna bergeser |
| E3 | Over-formalization |
| E4 | Entitas berubah |
| E5 | Code-switching gagal |
| E6 | Ambiguitas salah |
| E7 | Grammar |
| E8 | Halusinasi |

## Aturan perbandingan

- Prompt, temperature, dan seed sama.
- Base output diambil sebelum training.
- Jangan mengubah test set setelah evaluasi dimulai.
