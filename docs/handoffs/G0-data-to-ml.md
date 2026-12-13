# Handoff G0 — Data ke ML

- Tanggal awal: 2026-12-10
- Tanggal revisi final (`v1.1-mit-clean`): 2026-12-13
- Versi dataset disetujui: `v1.1-mit-clean`
- Owner: A1 — Samuel Aaron (`103012580024`)
- Reviewer: A2 — Marthin M. Tambunan (`103012580055`)
- Status: PASS
- Gate: G0

## Artefak (`v1.1-mit-clean`)

- `data/processed/train.jsonl` — **1.727** pasangan (`1.727 stif`, `MIT`)
- `data/processed/valid.jsonl` — **190** pasangan (`190 stif`, `MIT`)
- `data/processed/test_indomain.jsonl` — **342** pasangan (`342 stif`, `MIT`)
- `data/processed/test_ood.jsonl` — **100** pasangan (`50 gaming` + `50 kampus`: `50 A1` + `50 A2`, `MIT`)
- Total final: **2.359** pasangan (**100% `MIT`**, `0` baris `parallel-corpus`)
- `data/lexicon/combined_slang.json` — **3.506** entri kamus MIT (untuk baseline kamus di `T-004`)
- `data/DATASET_CARD.md`
- `data/SOURCES.md`
- `reports/data_stats.md`

## Tindak Lanjut Audit A2 (`v1.0` → `v1.1-mit-clean`, 2026-12-13)

1. **Penanganan kode resi & konsistensi entitas angka:**
   - Membuang **31** baris STIF berisi kode resi/invoice/tiket alfanumerik mentah (`eg713315489kr`, `bl1913selqlqinv`, `id191432841909e`, dll.), fragmen ID pesanan (`>= 6` token `xxxnumberxxx` beruntun), ID bertanda `-`, path invoice `inv/`/`ivr/`, struk pulsa `sn/ref`, serta nomor termasking `+ ... xx`, plus **2** baris PII alamat hunian `RT/RW`/`Kp.`.
   - Meringkas `xxxnumberxxx` beruntun (2–5 token) sebelum substitusi placeholder sehingga **0 artefak `3 3`** tersisa, serta membersihkan tanda baca sisa penghapusan mention (`,.`/`,?`/`,!`, titik di awal kalimat) dan karakter kontrol Unicode (`Cf`/`U+FE0F` yatim).
   - Membuang **46** baris STIF dengan inkonsistensi angka input vs output (reduplikasi angka `2` seperti `bisa2` → `bisa-bisa` tetap dipertahankan) dan **4** baris berbahasa Inggris penuh.
2. **Dasar izin pemakaian sumber:**
   - Seluruh **410** baris `parallel-corpus` (`research-only`, tanpa file `LICENSE` eksplisit) dikeluarkan dari `train.jsonl` dan `valid.jsonl`. Seluruh 4 split final kini **100% `MIT`**.
3. **Review sampel target baku & penetapan versi disetujui:**
   - Penghapusan `parallel-corpus` dan filter non-Indonesia otomatis menghilangkan seluruh baris promosi/iklan sensitif, iklan rekrutmen berbahasa Inggris, dan normalisasi rusak (`u,u` → `untuk,untuk`, `ngapain` → `mengapai`). Versi resmi yang dikunci untuk training final A2 adalah **`v1.1-mit-clean`**.

## Acceptance criteria

- [x] Skrip `src/prepare_data.py` berjalan deterministik hanya dari sumber `MIT` (`stif` + `lexicon`) tanpa ketergantungan wajib pada `parallel-corpus`.
- [x] **100% `MIT`** di seluruh 4 split (`0` baris `parallel-corpus`).
- [x] **0** kode resi/invoice alfanumerik, **0** artefak `3 3`, **0** mismatch angka input vs output, **0** PII alamat/kontak, dan **0** artefak tanda baca/Unicode tak kasatmata pada `train`/`valid`/`test_indomain`.
- [x] Tidak ada leakage exact maupun near-duplicate (`Jaccard 3-gram >= 0.90`) lintas seluruh 4 split (`0` kebocoran).
- [x] Domain `gaming` dan `kampus` terisolasi penuh hanya di `test_ood.jsonl` (`100` pasangan kurasi).
- [x] Statistik, `DATASET_CARD.md`, `CHANGELOG.md`, dan suite uji otomatis (`pytest -q` **45 passed**) lulus penuh.

## Known issues

- Data training (`train`/`valid`) bersumber tunggal dari domain `customer-service` (STIF `MIT`) demi kebersihan lisensi dan konsistensi target baku; generalisasi ke domain `gaming` & `kampus` diukur ketat pada `test_ood.jsonl`.

## Keputusan

**PASS (`v1.1-mit-clean`)** — Seluruh 3 temuan audit A2 telah diselesaikan dan diverifikasi secara otomatis. `data/processed/*.jsonl` kembali dikunci berstatus **frozen (`v1.1-mit-clean`)** dan siap langsung ditarik (`git pull`) oleh **A2 (Marthin)** untuk memulai training final (`T-004` & `T-005`).

## Next owner

A2 — Marthin M. Tambunan (`103012580055`)
