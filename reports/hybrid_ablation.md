# Evaluasi Ablasi Neuro-Symbolic Hybrid Guardrail (Diversifikasi BAKUIN)

Evaluasi ini dijalankan secara deterministik dan *reproducible* di atas prediksi terkunci **T-005** (`reports/t005-final/reports/valid-v1/predictions.csv` dan `reports/eval_predictions.csv`) tanpa mengubah dataset *frozen* `data/processed/` maupun menimpa laporan kanonik `reports/evaluation_report.md`.

## 1. Perbandingan Skor chrF++ & BLEU (Base vs Tuned v1 vs Tuned v1 + Hybrid Guardrail)

| Split / Domain | n | Base chrF++ | Tuned v1 chrF++ | +Hybrid (Auto) chrF++ | +Hybrid (Domain) chrF++ | Delta chrF++ (Domain vs v1) | Tuned v1 BLEU | +Hybrid (Domain) BLEU | Entity Pass (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `valid` (`customer-service`) | 190 | 42.93 | 75.85 | 76.21 | **76.21** | +0.36 | 53.42 | **54.29** | 100.0% |
| `test_indomain` (`customer-service`) | 342 | 40.86 | 73.39 | 73.53 | **73.56** | +0.17 | 51.29 | **52.11** | 100.0% |
| `test_ood` (Gabungan OOD) | 100 | 40.63 | 44.25 | 48.50 | **49.03** | +4.78 | 19.89 | **24.34** | 100.0% |
| `test_ood` (`kampus`) | 50 | 48.25 | 54.71 | 58.57 | **59.07** | +4.36 | 27.73 | **32.32** | 100.0% |
| `test_ood` (`gaming`) | 50 | 32.77 | 33.76 | 38.40 | **38.96** | +5.20 | 11.62 | **16.16** | 100.0% |

## 2. Diagnostik Guardrail (E1, E4, E6, E7, E8)

| Split / Domain | Baris Diperbaiki (Domain) | Total Substitusi Guardrail | Repetition Loop Fixed (E8) | Skor Kebakuan Input → Output |
|---|---:|---:|---:|---:|
| `valid` (`customer-service`) | 13 | 11 | 1 | 69.3 → **96.9** |
| `test_indomain` (`customer-service`) | 22 | 25 | 0 | 71.3 → **96.9** |
| `test_ood` (Gabungan OOD) | 32 | 48 | 0 | 61.4 → **96.9** |
| `test_ood` (`kampus`) | 15 | 18 | 0 | 64.9 → **97.3** |
| `test_ood` (`gaming`) | 17 | 30 | 0 | 57.9 → **96.5** |

## 3. Contoh Perbaikan Nyata oleh Hybrid Guardrail

| ID (Domain) | Input Informal | Output QLoRA v1 (Sebelum Guardrail) | Output BAKUIN Hybrid (Sesudah Guardrail) | Guardrail Aktif |
|---|---|---|---|---|
| `slang-001814` (`customer-service`) | `enak ae. iku subscription ku yo. bayar bulanan. masalahnya yg gaada nasi. gimana cara makannya we. kalo sayur asem yg ada gpp ikhlas -_-` | Enak sekali. Saya, subscription saya. Bayar bulanan. Masalahnya yang tidak ada nasi. Bagaimana cara makanannya... | **Enak sekali. Saya, subscription saya. Bayar bulanan. Masalahnya yang tidak ada nasi. Bagaimana cara makanannya? Kalau sayur asem yang ada sudah baik. Kalau tidak ada yang baik.** | `repetition_loop_guard, entity_audit_pass` |
| `ood-0001` (`gaming`) | `ayo mabar skrng, masih min 1 mau push rank nich` | Ayo mabar sekarang, masih admin 1 mau push rank. | **Ayo bermain bersama sekarang, masih kurang 1 mau menaikkan peringkat.** | `domain_disambiguation, domain_glossary_gaming, entity_audit_pass` |
| `ood-0010` (`gaming`) | `gw balik dulu ke base mao beli item duls, dikit lagi gold gw cukup` | Saya balik dulu ke base, beli item dahulu, sedikit lagi gold saya cukup. | **Saya balik dulu ke markas, beli perlengkapan dahulu, sedikit lagi koin emas saya cukup.** | `domain_glossary_gaming, entity_audit_pass` |
| `ood-0022` (`gaming`) | `gas warin aja tuh mereka, lama x nunggunya keburu musuh respawn` | Gas warisan saja mereka, lama x menunggunya keburu musuh respawn. | **Ayo ajak bertempur saja mereka, lama x menunggunya keburu musuh hidup kembali.** | `domain_disambiguation, domain_glossary_gaming, entity_audit_pass` |
| `ood-0028` (`kampus`) | `kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap` | Kata dospem harus ganti metode penelitian kalau datanya masih kurang lengkap. | **Kata dosen pembimbing harus ganti metode penelitian kalau datanya masih kurang lengkap.** | `domain_glossary_kampus, entity_audit_pass` |
| `ood-0040` (`kampus`) | `bising kelasnya woi, gw gak kedengeran suara asdosnya pas jelasin materi` | Bising kelasnya. Saya tidak mendengar suara asdosnya saat menjelaskan materi. | **Bising kelasnya. Saya tidak mendengar suara asisten dosennya saat menjelaskan materi.** | `domain_glossary_kampus, entity_audit_pass` |
| `ood-0070` (`kampus`) | `rapat hima nanti bahas proker doang atau sekalian anggarannya?` | Rapat hima nanti bahas proker saja atau sekalian anggarannya? | **Rapat himpunan mahasiswa nanti bahas program kerja saja atau sekalian anggarannya?** | `domain_glossary_kampus, entity_audit_pass` |
| `ood-0071` (`kampus`) | `jobdesc tiap divisi panitia masih ngambang, siapa yg ngurus perlengkapan?` | Deskripsi pekerjaan tiap divisi panitia masih ngambang. Siapa yang mengurus perlengkapan? | **Deskripsi pekerjaan tiap divisi panitia masih belum jelas. Siapa yang mengurus perlengkapan?** | `domain_glossary_kampus, entity_audit_pass` |

Perintah reproduksi:

```bash
python src/eval_hybrid.py
```
