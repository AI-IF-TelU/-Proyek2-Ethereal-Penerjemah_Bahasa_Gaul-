# T-005: hasil test setelah seleksi valid dikunci

Model terpilih: v1

| Split | Metode | BLEU | chrF++ | BERTScore F1 | Exact match |
|---|---|---:|---:|---:|---:|
| test_indomain | dictionary (v1) | 34.940426 | 64.462057 | 0.835367 | 0.000000 |
| test_indomain | base (v1) | 9.407321 | 40.863653 | 0.778757 | 0.000000 |
| test_indomain | tuned (v1) | 51.290893 | 73.386686 | 0.904108 | 0.055556 |
| test_ood | dictionary (v1) | 14.683044 | 39.453180 | 0.757789 | 0.000000 |
| test_ood | base (v1) | 15.998889 | 40.626704 | 0.799556 | 0.000000 |
| test_ood | tuned (v1) | 19.892117 | 44.254527 | 0.822472 | 0.000000 |

Jumlah prediksi test gabungan: 442

Review E1-E8 valid dan rationale: reports/valid-v1-reviewed serta review/v2-rationale.json.
Hasil test tidak mengubah seleksi. G2 tetap memerlukan review hasil dan merge/reload terverifikasi.
