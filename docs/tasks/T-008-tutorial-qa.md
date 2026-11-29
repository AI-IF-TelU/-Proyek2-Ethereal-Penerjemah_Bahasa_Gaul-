# T-008 — Human evaluation, QA, dan tutorial final

- Gate: G4
- Owner: A4 — Muhammad Rafiq Abdurrasyid (`103012400240`)
- Status: BELUM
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
- [ ] `make check` lulus.

## Perintah

```bash
make check
```

## Known issues

- Pastikan seluruh 4 anggota menguji ulang panduan instalasi dan demo sebelum 24 Desember.

## Handoff

- Apa yang berubah:
- Yang belum selesai:
- Perintah yang sudah dijalankan:
- Blocker:
