# data/processed

Dataset final untuk training dan evaluasi.

File yang diharapkan:

```text
train.jsonl
valid.jsonl
test_indomain.jsonl
test_ood.jsonl
```

Aturan:

- Frozen setelah gate G0.
- Jangan mengubah test set setelah training dimulai.
- Commit hanya jika lisensi mengizinkan dan ukuran wajar.
- Sertakan checksum/manifest saat dataset dibekukan.
