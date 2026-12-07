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

- Status: superseded by ADR-006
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

## ADR-006 — Waterfall 4 Tahap Berurutan dengan Hard Cutoff (7–24 Des 2026)

- Status: accepted
- Konteks: memulai eksekusi intensif pada 7 Desember menuju Presentasi 17 Desember dan Commit Final 24 Desember; tim ingin menghindari *merge conflict* dan kerumitan sinkronisasi antar-AI saat *vibe coding*.
- Keputusan: mengubah alur kerja menjadi Waterfall berurutan (`A1 → A2 → A3 → A4`) tanpa fase `PREP` paralel di kode/repo, dengan *hard cutoff* ketat per tahap (9 Des A1, 12 Des A2, 14 Des A3, freeze demo 16 Des).
- Konsekuensi: 0 konflik Git dan tiap anggota bekerja di atas artefak nyata; keterlambatan harus dicegah dengan *timebox* ketat pada cakupan MVP Wajib.

## ADR-007 — Pemisahan Log Prompting untuk Dosen (docs/prompt_logs/) dari Konteks Komunikasi AI

- Status: accepted
- Konteks: dosen memerlukan log riwayat prompting per anggota, namun menempatkan histori chat mentah di dokumen teknis atau komunikasi antar-AI akan mengotori konteks dan memboroskan token.
- Keputusan: komunikasi teknis antar-AI tetap lewat `AGENTS.md`, `PROJECT_STATE.yaml`, `docs/tasks/`, dan `docs/handoffs/`, sedangkan log prompting untuk dosen disimpan di `docs/prompt_logs/Ax-*.md` dengan aturan *ignore on read* di `AGENTS.md`.
- Konsekuensi: AI rekan kerja tetap membaca konteks yang bersih, sementara bukti prompting untuk dosen tetap terdokumentasi rapi per anggota.
