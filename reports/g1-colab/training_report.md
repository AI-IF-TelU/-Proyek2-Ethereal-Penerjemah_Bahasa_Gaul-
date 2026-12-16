# T-004: hasil training yang dijalankan

- Model: `Qwen/Qwen2.5-3B-Instruct`
- Revisi model: `aa8e72537993ba99e69dfaafa59ed015b17504d1`
- Dataset: `v1.1-mit-clean`
- Perangkat: `cuda`; dtype: `torch.bfloat16`
- Seed: `42`; optimizer steps: `648`
- Checkpoint terpilih: `/content/drive/MyDrive/BAKUIN/T-004/qwen3b-v1-20261213T130628Z/models/t004/checkpoint-200`
- Adapter: `/content/drive/MyDrive/BAKUIN/T-004/qwen3b-v1-20261213T130628Z/models/adapter`

| Pengukuran | Loss |
|---|---:|
| Valid sebelum training | 1.712339 |
| Train (rata-rata yang dilaporkan Trainer) | 0.381018 |
| Valid setelah checkpoint terbaik dimuat | 0.487892 |

## Baseline pada valid

| Metode | Contoh | BLEU | chrF++ | Exact match |
|---|---:|---:|---:|---:|
| dictionary | 190 | 34.2829 | 65.3537 | 0.0000 |
| base | 190 | 10.0684 | 42.6533 | 0.0000 |

## Konfigurasi training

```json
{
  "seed": 42,
  "learning_rate": 0.0002,
  "num_train_epochs": 3,
  "per_device_train_batch_size": 1,
  "per_device_eval_batch_size": 1,
  "gradient_accumulation_steps": 8,
  "max_seq_length": 512,
  "gradient_checkpointing": true,
  "warmup_ratio": 0.03,
  "lr_scheduler_type": "cosine",
  "logging_steps": 10,
  "eval_strategy": "steps",
  "eval_steps": 50,
  "save_strategy": "steps",
  "save_steps": 50,
  "save_total_limit": 2,
  "load_best_model_at_end": true,
  "max_steps": -1,
  "optim": "adamw_torch"
}
```

SHA-256 input/prompt, versi paket, konfigurasi lengkap, dan perangkat dicatat pada `/content/drive/MyDrive/BAKUIN/T-004/qwen3b-v1-20261213T130628Z/models/t004/manifest.json`. Kurva dan log memakai hasil aktual.

Laporan ini tidak menyatakan G1 otomatis lulus. Review trajectory loss dan kedua baseline tetap diperlukan; test in-domain/OOD tidak dievaluasi dalam T-004.
