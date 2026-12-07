# Prompt Log — A1 Samuel Aaron (`103012580024`)

- **Peran:** Data Engineer & Prep Specialist (Tahap 1 — Gate G0)
- **Task utama:** `T-001`, `T-002`, `T-003`

> Tambahkan log setiap sesi *vibe coding* di bawah garis ini mengikuti format [`TEMPLATE.md`](TEMPLATE.md). Jangan sertakan API key, token, atau data pribadi.

---

## Sesi 1 — 2026-12-07

- **Tanggal sesi:** 2026-12-07
- **Nama anggota:** A1 — Samuel Aaron (`103012580024`)
- **Target modul:** `data/SOURCES.md`, `docs/tasks/T-001-dataset-audit.md`, `docs/PROGRESS.md`, `PROJECT_STATE.yaml`
- **Alasan prompt:** melanjutkan proyek — eksekusi `T-001` audit sumber, lisensi, dan pengunduhan 4 repositori dataset utama ke `data/raw/`
- **Task / Gate:** `T-001` (Gate `G0`)
- **Tool & Model AI:** Antigravity — Gemini 4 Neon (High)

### Prompt Inti yang Digunakan
1. `ok lakukan push, kemudian saya ingin menyelesaikan task saya sebagai A1 kita mulai dari mana?`
2. `ya kita kerjakan T-001`

### Ringkasan Hasil & File Berubah
- Mengunduh 4 repositori sumber ke `data/raw/` (`stif`, `parallel`, `lexicon/indo-collex`, `lexicon/nlp-bahasa-resources`; seluruhnya ter-ignore `.gitignore`).
- Mengaudit struktur file aktual: `stif` (1.922 train / 214 dev / 363 test pasangan `.inf`/`.for`), `parallel` (4.909 blok pasangan, tanpa `LICENSE`), `indo-collex` (`full.csv` 2.126 baris + kamus TSV 2.624 baris), dan `nlp-bahasa-resources` (`combined_slang_words.txt` 1.018 entri JSON).
- Memperbarui `data/SOURCES.md`, `docs/tasks/T-001-dataset-audit.md`, `docs/PROGRESS.md`, dan `PROJECT_STATE.yaml` ke status `T-001` selesai (`next_task: T-002`).
- Verifikasi: `python src/prepare_data.py --dry-run` → `Dry-run OK`; `pytest -q` → `10 passed, 1 skipped`.

## Sesi 2 — 2026-12-07

- **Tanggal sesi:** 2026-12-07
- **Nama anggota:** A1 — Samuel Aaron (`103012580024`)
- **Target modul:** `src/prepare_data.py`, `reports/data_stats.md`, `data/lexicon/combined_slang.json`, `docs/tasks/T-002-cleaning.md`
- **Alasan prompt:** melanjutkan proyek — eksekusi `T-002` cleaning, sanitasi PII/placeholder, deduplikasi, dan pembuatan kamus gabungan MIT
- **Task / Gate:** `T-002` (Gate `G0`)
- **Tool & Model AI:** Antigravity — Gemini 4 Neon (High)

### Prompt Inti yang Digunakan
1. `ok apakah ini perlu di push? kemudian untuk melanjutkan ke tahap T-002 apakah perlu untuk marthin, hafiz dan rafiq untuk menyetor 25 kalimat ood dulu? jika tidak maka kita langsung kerjakan T-002`

### Ringkasan Hasil & File Berubah
- Mengimplementasikan pipeline cleaning & deduplikasi lengkap di `src/prepare_data.py` (detokenisasi tanda baca, sanitasi PII & placeholder STIF, filter spam/identik/rasio panjang, exact + near-duplicate Jaccard 3-gram, serta merge kamus MIT).
- Menghasilkan `data/interim/stif_pairs.csv` (`2,339` pasang), `data/interim/parallel_pairs.jsonl` (`3,943` pasang), `data/lexicon/combined_slang.json` (`3,506` entri MIT), dan `reports/data_stats.md`.
- Memperbarui `docs/tasks/T-002-cleaning.md`, `docs/PROGRESS.md`, dan `PROJECT_STATE.yaml` (`next_task: T-003`).
- Verifikasi: `pytest -q` lulus dan `src/baseline_dictionary.py` berjalan normal dengan `combined_slang.json`.

## Sesi 3 — 2026-12-07

- **Tanggal sesi:** 2026-12-07
- **Nama anggota:** A1 — Samuel Aaron (`103012580024`)
- **Target modul:** `data/interim/ood_draft.jsonl`, `data/processed/test_ood.jsonl`
- **Alasan prompt:** melanjutkan proyek — menyusun, merevisi, dan mem-push 50 draf awal kalimat uji OOD (`25 gaming` + `25 kampus`) dari gaya chat A1 agar anggota lain dapat menambahkan sisanya
- **Task / Gate:** `T-003` (Gate `G0`)
- **Tool & Model AI:** Antigravity — Gemini 4 Neon (High)

### Prompt Inti yang Digunakan
1. `Tema gaming (...) tema kampus (...) coba liat dengan data ini sebenernya masi ada yang harus saya tambahkan tapi cek dulu seperti ini kah data yang harus saya list?`
2. `apakah hanya cukup scope gaming dan kampus saja? bagaimana dengan yang lain seperti percakapan keseharian apakah tidak perlu?`
3. `ya rankaikan`
4. *(Revisi input gaming `ood-0001` s.d. `ood-0021` dan 9 entri kampus `ood-0026`..`ood-0050`)* `ada perubahan untuk gaming cocokan dengan outputnya skrng saya mau review untuk kampus` & `ok sudah saya rubah sedikit`
5. `apakah bisa di push dulu supaya nanti teman sya tinggal tambahin dan push sehingga saya tinggal pull aja?` & `ok lakukan push`

### Ringkasan Hasil & File Berubah
- Merangkai dan merevisi 50 pasangan kalimat chat informal → baku (`25 gaming` dan `25 kampus`) sesuai gaya chat pengguna dengan `slang_terms`, `formal_terms`, dan `notes` ambiguitas.
- Menyimpan hasil awal ke `data/processed/test_ood.jsonl` (menunggu tambahan ~50 kalimat dari Marthin, Hafiz, dan Rafiq hingga total 100+ kalimat).
- Verifikasi: `pytest -q` lulus seluruhnya (`11 passed, 0 skipped`, termasuk `test_processed_jsonl`) dan `0` overlap terhadap STIF serta Parallel Corpus.
