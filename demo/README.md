# Demo

`Modelfile.base` dan `Modelfile.tuned` harus memakai:

- system prompt yang sama,
- parameter yang sama,
- model GGUF yang berbeda.

Siapkan model:

```bash
ollama create bakuin-base -f demo/Modelfile.base
ollama create bakuin-tuned -f demo/Modelfile.tuned
```

Uji:

```bash
ollama run bakuin-base "gw gak ngerti maksud lo"
ollama run bakuin-tuned "gw gak ngerti maksud lo"
```

Jangan mengubah temperature antara base dan tuned saat perbandingan.
