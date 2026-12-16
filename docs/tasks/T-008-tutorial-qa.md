# T-008 — Human evaluation, QA, dan tutorial final

- Gate: G4
- Owner: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- Status: SEDANG
- Dependency: T-007

## Tujuan

Melaksanakan *human evaluation* (30–50 sampel MVP), pengujian QA fungsional UI/model, serta menyusun tutorial *step-by-step* yang komprehensif dan mudah diikuti di `docs/tutorial.md` (termasuk ekspor PDF).

## File yang boleh diubah

- `docs/tutorial.md`
- `docs/evaluation.md`
- `docs/images/`
- `reports/human_eval.csv`
- `README.md`
- `docs/tasks/T-008-tutorial-qa.md`

## File read-only

- `data/processed/`
- `prompts/system_id.txt`
- `src/train_qlora.py`

## Input

- `reports/eval_predictions.csv`
- Aplikasi demo `src/app.py` dan model Ollama `bakuin-base` & `bakuin-tuned`
- Screenshot & latency dari `T-007`

## Output

- `reports/human_eval.csv`
- `docs/tutorial.md` lengkap (bergaya santai-ringkas, dilengkapi diagram, screenshot, dan troubleshooting)
- Dokumen PDF tutorial (untuk pengumpulan)

## Acceptance criteria

- [ ] Human evaluation minimal 30–50 sampel oleh 2 penilai selesai dan ter-rekap di `reports/human_eval.csv`. *(Template 40 sampel stratified siap; menunggu pengisian skor oleh 2 penilai manusia).*
- [x] Tutorial di `docs/tutorial.md` dapat diikuti dari *fresh clone* dengan perintah & *expected output* nyata (termasuk ekspor `docs/tutorial.pdf`).
- [ ] Seluruh screenshot wajib (dataset, kurva loss, Ollama CLI, UI side-by-side) terpasang di `docs/images/`. *(`dataset_stats.png`, `loss_v1.png`, `loss_v2.png`, dan `ui_demo_side_by_side.png` sudah terpasang; tinggal screenshot Ollama CLI pada mesin dengan Ollama + `.gguf`).*
- [x] `make check` lulus (`.venv/bin/python -m pytest -q`: `97 passed, 35 skipped`).

## Perintah

```bash
make check
```

## Known issues

- Pastikan seluruh 4 anggota menguji ulang panduan instalasi dan demo sebelum 24 Desember.

## Handoff

- Apa yang berubah:
  - Menandatangani Gate G3 (`PASS`) di `docs/handoffs/G3-deploy-to-qa.md` dan membuka Gate G4 pada branch `feat/T-008-tutorial-qa` (`PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `docs/handoffs/G4-final-signoff.md`, `CHANGELOG.md`).
  - Menyiapkan `.venv` lokal (`pytest`, `PyYAML==6.0.3`, `jsonschema`, `requests`, `streamlit`, `pandas`) dan lembar *human evaluation* 40 sampel *stratified* (`reports/human_eval.csv`, whitelist di `.gitignore`, protokol 2 penilai skala 1–5 di `docs/evaluation.md`).
  - Menyusun tutorial lengkap di `docs/tutorial.md` (berdasarkan verifikasi output CLI nyata, diagram arsitektur, tabel *before/after*, troubleshooting, dan keterbatasan), mengekspor `docs/tutorial.pdf`, memperbarui status & tautan di `README.md`, serta menambahkan aset visual ke `docs/images/` (`dataset_stats.png`, `loss_v1.png`, `loss_v2.png`).
  - Menambahkan log sesi 1 & 2 di `docs/prompt_logs/A4-rafiq-prompts.md`.
- Yang belum selesai:
  - Pengisian & rekap skor 2 penilai manusia pada `reports/human_eval.csv` (rata-rata + *inter-annotator agreement*).
  - Screenshot Ollama CLI (`ollama create` / `ollama run bakuin-tuned`) di `docs/images/` pada mesin yang memiliki Ollama dan artefak `.gguf`.
  - Uji coba panduan instalasi & demo oleh seluruh 4 anggota sebelum 24 Desember.
- Perintah yang sudah dijalankan:
  - `.venv/bin/python src/prepare_data.py --dry-run`
  - `.venv/bin/python src/baseline_dictionary.py --lexicon data/lexicon/combined_slang.json --text "gw gak ngerti maksud lo"`
  - `.venv/bin/python src/train_qlora.py --config configs/qlora_qwen3b.yaml --dry-run`
  - `.venv/bin/python src/export_gguf.py --help`
  - Chrome headless `--screenshot` (`docs/images/dataset_stats.png`) & `--print-to-pdf` (`docs/tutorial.pdf`)
  - `.venv/bin/python -m pytest -q` (`97 passed, 35 skipped`)
- Blocker:
  - Mesin lokal ini belum terpasang `ollama` dan belum memiliki berkas `.gguf` di `models/gguf/`, sehingga screenshot Ollama CLI belum diambil dari mesin ini.
  - Penilaian `reports/human_eval.csv` menunggu input nyata dari 2 penilai manusia (tidak boleh dikarang).
