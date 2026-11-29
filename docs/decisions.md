# Decision Log (ADR)

## ADR-001 — Model Qwen2.5-3B-Instruct

- Status: accepted
- Konteks: butuh model yang realistis untuk QLoRA di VRAM terbatas dan mendukung bahasa Indonesia.
- Keputusan: Qwen2.5-3B-Instruct sebagai model utama; 7B opsional.
- Konsekuensi: kualitas penalaran lebih rendah dari 7B, tetapi training dan demo lebih ringan.

## ADR-002 — QLoRA 4-bit

- Status: accepted
- Konteks: VRAM terbatas.
- Keputusan: QLoRA NF4 + LoRA.
- Konsekuensi: perlu tuning rank/alpha; kualitas bisa sedikit di bawah full fine-tuning.

## ADR-003 — Stage-gate dengan parallel prep

- Status: accepted
- Konteks: 4 anggota, pekerjaan saling bergantung, tetapi tidak semua harus menunggu.
- Keputusan: urutan inti A1→A2→A3→A4 dengan gate G0–G4 dan pekerjaan `PREP` paralel.
- Konsekuensi: butuh disiplin status dan handoff.

## ADR-004 — Dataset split by source/domain

- Status: accepted
- Konteks: data media sosial dan CS berbeda distribusi.
- Keputusan: split berdasarkan sumber/domain, plus test OOD manual.
- Konsekuensi: metrik in-domain bisa lebih rendah, tetapi generalisasi lebih jujur.

## ADR-005 — Google Colab sebagai Lingkungan Training Utama

- Status: accepted
- Konteks: variasi spesifikasi GPU laptop anggota dan kebutuhan kemudahan replikasi pada dokumen tutorial.
- Keputusan: proses fine-tuning QLoRA dan ekspor GGUF dijalankan utama di Google Colab (T4 gratis atau L4/A100 Colab Pro) melalui `notebooks/01_colab_finetune_and_export.ipynb` dengan Google Drive bersama sebagai tempat penyimpanan checkpoint dan `models/merged/`, sementara deployment tetap berjalan 100% lokal di Ollama + Streamlit.
- Konsekuensi: perlu disiplin melakukan mount Google Drive serta mencatat tipe GPU setiap run di `docs/experiments.md`; `src/` tetap dijaga sinkron sebagai referensi utama.
