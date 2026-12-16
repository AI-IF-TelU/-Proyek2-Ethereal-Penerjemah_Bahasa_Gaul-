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

- [ ] Human evaluation minimal 30–50 sampel oleh 2 penilai selesai dan ter-rekap di `reports/human_eval.csv`.
- [ ] Tutorial di `docs/tutorial.md` dapat diikuti dari *fresh clone* dengan perintah & *expected output* nyata.
- [ ] Seluruh screenshot wajib (dataset, kurva loss, Ollama CLI, UI side-by-side) terpasang di `docs/images/`.
- [x] `make check` lulus (`.venv/bin/python -m pytest -q`: `97 passed, 35 skipped`).

## Perintah

```bash
make check
```

## Known issues

- Pastikan seluruh 4 anggota menguji ulang panduan instalasi dan demo sebelum 24 Desember.

## Handoff

- Apa yang berubah: Sign-off Gate G3 (`PASS`) di `docs/handoffs/G3-deploy-to-qa.md` dan pembukaan Gate G4 pada branch `feat/T-008-tutorial-qa`; pembaruan `PROJECT_STATE.yaml`, `docs/PROGRESS.md`, `docs/handoffs/G4-final-signoff.md`, dan `CHANGELOG.md`; penyiapan `.venv` lokal (`pytest`, `PyYAML`, `jsonschema`, `requests`, `streamlit`, `pandas`); pembuatan lembar *human evaluation* 40 sampel *stratified* (seed `42`: 20 `test_indomain`, 10 `test_ood/kampus`, 10 `test_ood/gaming`) di `reports/human_eval.csv` (di-whitelist pada `.gitignore`); penambahan protokol human evaluation 2 penilai skala 1–5 di `docs/evaluation.md`; serta pencatatan log sesi di `docs/prompt_logs/A4-rafiq-prompts.md`.
- Yang belum selesai: Pengisian dan rekap skor 2 penilai pada `reports/human_eval.csv` (rata-rata & *inter-annotator agreement*), penulisan lengkap `docs/tutorial.md` + ekspor PDF, kelengkapan screenshot wajib di `docs/images/` (dataset, kurva loss, Ollama CLI), pembaruan `README.md`, serta uji fungsional Ollama + Streamlit lokal dengan artefak `.gguf`.
- Perintah yang sudah dijalankan: `git checkout -b feat/T-008-tutorial-qa`, `python3 -m venv .venv`, `.venv/bin/pip install pytest PyYAML==6.0.3 jsonschema requests streamlit pandas`, sampling *stratified* `reports/human_eval.csv` dari `reports/eval_predictions.csv`, `.venv/bin/python -m pytest -q` (`97 passed, 35 skipped in 4.62s`).
- Blocker: Mesin lokal ini belum memiliki `ollama` maupun berkas `.gguf` di `models/gguf/`; pengisian `reports/human_eval.csv` menunggu penilaian 2 orang penilai.
