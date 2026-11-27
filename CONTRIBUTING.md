# Contributing

## Branch

Gunakan format:

```text
feat/T-002-cleaning
fix/T-005-ui-timeout
docs/T-008-tutorial
```

Satu branch untuk satu task. Jangan mencampur beberapa task dalam satu PR.

## Commit

Gunakan pesan yang jelas:

```text
feat(data): add STIF pair extraction
fix(train): correct chat template masking
docs(tutorial): add Ollama troubleshooting
chore(repo): add progress template
```

## Pull Request

Setiap PR harus:

- [ ] Menyebut issue/task (`Closes #...`).
- [ ] Menjelaskan perubahan dan alasannya.
- [ ] Menyebut perintah yang sudah dijalankan.
- [ ] Melampirkan artefak/screenshot jika relevan.
- [ ] Memperbarui dokumentasi/progress.
- [ ] Lulus `make check`.

## Data dan model

- Jangan commit `data/raw/`, model weights, `.gguf`, `.safetensors`, atau secrets.
- Data `data/processed/` hanya boleh di-commit jika lisensi mengizinkan dan ukurannya wajar.
- Jangan mengubah test set setelah G0.
- Jangan menambahkan dataset baru tanpa mencatat sumber dan lisensi di `data/SOURCES.md`.

## AI-assisted coding

- Baca `AGENTS.md` sebelum meminta AI mengubah kode.
- Berikan task packet, bukan seluruh repo.
- Review output AI; jangan merge tanpa membaca diff.
- Jangan biarkan dua AI mengedit file yang sama bersamaan.
- AI tidak boleh menandai task selesai tanpa test dan handoff.
