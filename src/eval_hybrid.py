"""Evaluate BAKUIN's Neuro-Symbolic Hybrid Guardrail ablation on locked T-005 predictions.

Never modifies frozen datasets (`data/processed/`) or overwrites canonical T-005
benchmarks (`reports/evaluation_report.md`). Reports side-by-side metrics for:
  - Dictionary baseline
  - Base Qwen2.5-3B-Instruct
  - Tuned QLoRA v1 (canonical T-005 model)
  - Tuned QLoRA v1 + Hybrid Guardrail (domain=auto & domain=known, register=cs_natural)
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from sacrebleu.metrics import BLEU, CHRF

if __package__:
    from .hybrid_normalizer import apply_hybrid_guardrail, audit_entities, load_slang_lexicon
else:
    from hybrid_normalizer import apply_hybrid_guardrail, audit_entities, load_slang_lexicon

ROOT = Path(__file__).resolve().parents[1]
VALID_CSV = ROOT / "reports" / "t005-final" / "reports" / "valid-v1" / "predictions.csv"
TEST_CSV = ROOT / "reports" / "eval_predictions.csv"
OUT_JSON = ROOT / "reports" / "hybrid_ablation_metrics.json"
OUT_MD = ROOT / "reports" / "hybrid_ablation.md"


def _load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _score_subset(rows: list[dict[str, str]], lexicon: dict[str, str]) -> dict[str, Any]:
    bleu = BLEU(tokenize="13a")
    chrf = CHRF(word_order=2)

    refs = [r["reference"] for r in rows]
    base_preds = [r["base_output"] for r in rows]
    dict_preds = [r["dictionary_output"] for r in rows]
    tuned_preds = [r["tuned_output"] for r in rows]

    hybrid_auto_results = [
        apply_hybrid_guardrail(r["input"], r["tuned_output"], domain="auto", register="cs_natural", lexicon=lexicon)
        for r in rows
    ]
    hybrid_domain_results = [
        apply_hybrid_guardrail(r["input"], r["tuned_output"], domain=r["domain"], register="cs_natural", lexicon=lexicon)
        for r in rows
    ]

    hybrid_auto_preds = [res.final_text for res in hybrid_auto_results]
    hybrid_domain_preds = [res.final_text for res in hybrid_domain_results]

    def _metrics(cands: list[str]) -> dict[str, float]:
        ent_pass = sum(
            1 for r, cand in zip(rows, cands) if audit_entities(r["input"], cand).status == "PASS"
        )
        return {
            "bleu": round(float(bleu.corpus_score(cands, [refs]).score), 4),
            "chrf_pp": round(float(chrf.corpus_score(cands, [refs]).score), 4),
            "exact_match": round(sum(c == ref for c, ref in zip(cands, refs)) / len(refs), 4),
            "entity_pass_rate": round(ent_pass / len(rows) * 100.0, 2),
        }

    domain_acc = sum(
        1 for r, res in zip(rows, hybrid_auto_results) if res.domain_resolved == r["domain"]
    ) / len(rows) * 100.0

    avg_formality_before = sum(res.formality_before for res in hybrid_domain_results) / len(rows)
    avg_formality_after = sum(res.formality_after for res in hybrid_domain_results) / len(rows)

    return {
        "count": len(rows),
        "dictionary": _metrics(dict_preds),
        "base": _metrics(base_preds),
        "tuned_v1": _metrics(tuned_preds),
        "tuned_v1_hybrid_auto": _metrics(hybrid_auto_preds),
        "tuned_v1_hybrid_domain": _metrics(hybrid_domain_preds),
        "diagnostics": {
            "auto_domain_accuracy_pct": round(domain_acc, 2),
            "repetition_loops_fixed_auto": sum(1 for res in hybrid_auto_results if res.repetition_loop_fixed),
            "repetition_loops_fixed_domain": sum(1 for res in hybrid_domain_results if res.repetition_loop_fixed),
            "rows_modified_auto": sum(1 for r, res in zip(rows, hybrid_auto_results) if res.final_text != r["tuned_output"]),
            "rows_modified_domain": sum(1 for r, res in zip(rows, hybrid_domain_results) if res.final_text != r["tuned_output"]),
            "total_replacements_domain": sum(len(res.replacements) for res in hybrid_domain_results),
            "avg_formality_before": round(avg_formality_before, 2),
            "avg_formality_after": round(avg_formality_after, 2),
        },
    }


def run_ablation() -> dict[str, Any]:
    lexicon = load_slang_lexicon()
    valid_rows = _load_csv(VALID_CSV)
    test_rows = _load_csv(TEST_CSV)

    test_indomain = [r for r in test_rows if r["split"] == "test_indomain"]
    test_ood = [r for r in test_rows if r["split"] == "test_ood"]
    ood_kampus = [r for r in test_ood if r["domain"] == "kampus"]
    ood_gaming = [r for r in test_ood if r["domain"] == "gaming"]

    report: dict[str, Any] = {
        "valid_v1": _score_subset(valid_rows, lexicon),
        "test_indomain": _score_subset(test_indomain, lexicon),
        "test_ood": _score_subset(test_ood, lexicon),
        "test_ood_kampus": _score_subset(ood_kampus, lexicon),
        "test_ood_gaming": _score_subset(ood_gaming, lexicon),
    }

    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Build readable markdown report.
    lines = [
        "# Evaluasi Ablasi Neuro-Symbolic Hybrid Guardrail (Diversifikasi BAKUIN)",
        "",
        "Evaluasi ini dijalankan secara deterministik dan *reproducible* di atas prediksi terkunci **T-005** (`reports/t005-final/reports/valid-v1/predictions.csv` dan `reports/eval_predictions.csv`) tanpa mengubah dataset *frozen* `data/processed/` maupun menimpa laporan kanonik `reports/evaluation_report.md`.",
        "",
        "## 1. Perbandingan Skor chrF++ & BLEU (Base vs Tuned v1 vs Tuned v1 + Hybrid Guardrail)",
        "",
        "| Split / Domain | n | Base chrF++ | Tuned v1 chrF++ | +Hybrid (Auto) chrF++ | +Hybrid (Domain) chrF++ | Delta chrF++ (Domain vs v1) | Tuned v1 BLEU | +Hybrid (Domain) BLEU | Entity Pass (%) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    labels = [
        ("valid_v1", "`valid` (`customer-service`)"),
        ("test_indomain", "`test_indomain` (`customer-service`)"),
        ("test_ood", "`test_ood` (Gabungan OOD)"),
        ("test_ood_kampus", "`test_ood` (`kampus`)"),
        ("test_ood_gaming", "`test_ood` (`gaming`)"),
    ]
    for key, label in labels:
        s = report[key]
        delta = s["tuned_v1_hybrid_domain"]["chrf_pp"] - s["tuned_v1"]["chrf_pp"]
        lines.append(
            f"| {label} | {s['count']} | {s['base']['chrf_pp']:.2f} | {s['tuned_v1']['chrf_pp']:.2f} | "
            f"{s['tuned_v1_hybrid_auto']['chrf_pp']:.2f} | **{s['tuned_v1_hybrid_domain']['chrf_pp']:.2f}** | "
            f"{delta:+.2f} | {s['tuned_v1']['bleu']:.2f} | **{s['tuned_v1_hybrid_domain']['bleu']:.2f}** | "
            f"{s['tuned_v1_hybrid_domain']['entity_pass_rate']:.1f}% |"
        )

    lines += [
        "",
        "## 2. Diagnostik Guardrail (E1, E4, E6, E7, E8)",
        "",
        "| Split / Domain | Baris Diperbaiki (Domain) | Total Substitusi Guardrail | Repetition Loop Fixed (E8) | Skor Kebakuan Input → Output |",
        "|---|---:|---:|---:|---:|",
    ]
    for key, label in labels:
        d = report[key]["diagnostics"]
        lines.append(
            f"| {label} | {d['rows_modified_domain']} | {d['total_replacements_domain']} | "
            f"{d['repetition_loops_fixed_domain']} | {d['avg_formality_before']:.1f} → **{d['avg_formality_after']:.1f}** |"
        )

    lines += [
        "",
        "## 3. Contoh Perbaikan Nyata oleh Hybrid Guardrail",
        "",
        "| ID (Domain) | Input Informal | Output QLoRA v1 (Sebelum Guardrail) | Output BAKUIN Hybrid (Sesudah Guardrail) | Guardrail Aktif |",
        "|---|---|---|---|---|",
    ]
    showcase_ids = ["slang-001814", "ood-0001", "ood-0010", "ood-0022", "ood-0028", "ood-0040", "ood-0070", "ood-0071"]
    all_indexed = {r["id"]: r for r in valid_rows + test_rows}
    for sid in showcase_ids:
        row = all_indexed.get(sid)
        if not row:
            continue
        res = apply_hybrid_guardrail(row["input"], row["tuned_output"], domain=row["domain"], register="cs_natural", lexicon=lexicon)
        raw_short = row["tuned_output"][:110] + ("..." if len(row["tuned_output"]) > 110 else "")
        lines.append(
            f"| `{sid}` (`{row['domain']}`) | `{row['input']}` | {raw_short} | **{res.final_text}** | `{', '.join(res.guardrails_triggered)}` |"
        )

    lines += [
        "",
        "Perintah reproduksi:",
        "",
        "```bash",
        "python src/eval_hybrid.py",
        "```",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    return report


if __name__ == "__main__":
    summary = run_ablation()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
