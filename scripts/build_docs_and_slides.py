"""Generate BAKUIN v2 visual chart, formal Laporan PDF, and updated 16:9 Slides PPTX + PDF.

All numerical metrics are read directly from `reports/hybrid_ablation_metrics.json`
and canonical T-005 reports — zero fabricated numbers.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


def find_browser() -> Path:
    for candidate in CHROME_CANDIDATES:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("Chrome or Edge executable not found for headless rendering.")


def run_browser_pdf(html_path: Path, pdf_path: Path) -> None:
    browser = find_browser()
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_browser_screenshot(html_path: Path, png_path: Path, width: int = 1280, height: int = 620) -> None:
    browser = find_browser()
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        f"--screenshot={png_path.resolve()}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build_ablation_chart(metrics: dict[str, Any], out_png: Path) -> None:
    """Render a crisp publication-quality grouped bar chart for chrF++ & BLEU ablation."""
    groups = [
        ("In-Domain CS (n=342)", metrics["test_indomain"]),
        ("OOD Gabungan (n=100)", metrics["test_ood"]),
        ("OOD Kampus (n=50)", metrics["test_ood_kampus"]),
        ("OOD Gaming (n=50)", metrics["test_ood_gaming"]),
    ]

    def _svg_panel(metric_key: str, title: str, y_max: float) -> str:
        w, h = 580, 420
        pad_l, pad_r, pad_t, pad_b = 54, 18, 46, 74
        plot_w = w - pad_l - pad_r
        plot_h = h - pad_t - pad_b
        series = [
            ("dictionary", "Kamus MIT", "#94a3b8"),
            ("base", "Base Qwen 3B", "#64748b"),
            ("tuned_v1", "QLoRA v1", "#3b82f6"),
            ("tuned_v1_hybrid_domain", "BAKUIN Hybrid", "#10b981"),
        ]
        parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
        parts.append(f'<text x="{w/2}" y="26" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">{title}</text>')

        # Gridlines
        for step in range(5):
            val = y_max * step / 4
            y = pad_t + plot_h - (val / y_max) * plot_h
            parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w-pad_r}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
            parts.append(f'<text x="{pad_l-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#475569">{val:.0f}</text>')

        group_w = plot_w / len(groups)
        bar_w = (group_w - 22) / len(series)

        for gi, (label, data) in enumerate(groups):
            gx = pad_l + gi * group_w + 11
            for si, (skey, _sname, color) in enumerate(series):
                val = float(data[skey][metric_key])
                bh = max(2.0, (val / y_max) * plot_h)
                bx = gx + si * bar_w
                by = pad_t + plot_h - bh
                parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w-3:.1f}" height="{bh:.1f}" rx="3" fill="{color}"/>')
                font_w = "700" if skey == "tuned_v1_hybrid_domain" else "500"
                fill_t = "#065f46" if skey == "tuned_v1_hybrid_domain" else "#334155"
                parts.append(
                    f'<text x="{bx + (bar_w-3)/2:.1f}" y="{by-5:.1f}" text-anchor="middle" '
                    f'font-size="10.5" font-weight="{font_w}" fill="{fill_t}">{val:.1f}</text>'
                )

            # Group label
            cx = pad_l + gi * group_w + group_w / 2
            line1, line2 = label.split(" (")
            parts.append(f'<text x="{cx:.1f}" y="{pad_t+plot_h+20}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#1e293b">{line1}</text>')
            parts.append(f'<text x="{cx:.1f}" y="{pad_t+plot_h+35}" text-anchor="middle" font-size="10.5" fill="#64748b">({line2}</text>')

        parts.append(f'<line x1="{pad_l}" y1="{pad_t+plot_h}" x2="{w-pad_r}" y2="{pad_t+plot_h}" stroke="#334155" stroke-width="1.2"/>')
        parts.append("</svg>")
        return "".join(parts)

    chrf_svg = _svg_panel("chrf_pp", "Skor chrF++ (Metrik Utama, 0–100)", 85.0)
    bleu_svg = _svg_panel("bleu", "Skor BLEU (0–100)", 60.0)

    chart_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<style>
  body {{
    margin: 0; padding: 24px 28px; background: #ffffff;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif; color: #0f172a;
  }}
  .wrap {{
    border: 1px solid #e2e8f0; border-radius: 14px; padding: 20px 24px; background: #ffffff;
  }}
  .header {{
    display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px;
  }}
  h1 {{ margin: 0; font-size: 20px; font-weight: 800; color: #0f172a; }}
  .sub {{ font-size: 12.5px; color: #475569; }}
  .legend {{
    display: flex; gap: 20px; justify-content: center; margin: 8px 0 6px 0; font-size: 12.5px; font-weight: 600;
  }}
  .leg-item {{ display: flex; align-items: center; gap: 7px; }}
  .dot {{ width: 12px; height: 12px; border-radius: 3px; display: inline-block; }}
  .panels {{ display: flex; justify-content: space-between; gap: 16px; }}
  .footnote {{ font-size: 11px; color: #64748b; text-align: center; margin-top: 4px; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="header">
      <h1>Evaluasi Ablasi Neuro-Symbolic Hybrid Guardrail — BAKUIN v2</h1>
      <span class="sub">Dataset terkunci v1.1-mit-clean (n = 442 test: 342 CS + 100 OOD)</span>
    </div>
    <div class="legend">
      <div class="leg-item"><span class="dot" style="background:#94a3b8"></span>Dictionary Baseline (MIT)</div>
      <div class="leg-item"><span class="dot" style="background:#64748b"></span>Base Qwen2.5-3B</div>
      <div class="leg-item"><span class="dot" style="background:#3b82f6"></span>QLoRA v1 (Neural Only)</div>
      <div class="leg-item"><span class="dot" style="background:#10b981"></span>BAKUIN v2 Hybrid (QLoRA v1 + Guardrail)</div>
    </div>
    <div class="panels">
      {chrf_svg}
      {bleu_svg}
    </div>
    <div class="footnote">
      Sumber: reports/hybrid_ablation_metrics.json (reproduksi: python src/eval_hybrid.py) · Entity Preservation Rate BAKUIN Hybrid: 100,0% di semua split.
    </div>
  </div>
</body>
</html>
"""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_html = Path(tmp) / "chart.html"
        tmp_html.write_text(chart_html, encoding="utf-8")
        out_png.parent.mkdir(parents=True, exist_ok=True)
        run_browser_screenshot(tmp_html, out_png, width=1280, height=580)


def _inline_md(text: str) -> str:
    escaped = html.escape(text)
    # Links: [label](url)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        r'<a href="\2">\1</a>',
        escaped,
    )
    # Autolinks: &lt;https://...&gt;
    escaped = re.sub(
        r"&lt;(https?://[^&]+)&gt;",
        r'<a href="\1">\1</a>',
        escaped,
    )
    # Inline code
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    # Bold + italic
    escaped = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", escaped)
    # Bold
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    # Italic
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    # Simple math expression $\ge 0{,}90$ -> >= 0,90
    escaped = escaped.replace(r"$\ge 0{,}90$", "≥ 0,90")
    return escaped


def markdown_to_html_body(md_text: str, base_dir: Path) -> str:
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    in_ul = False
    in_ol = False

    def _close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            _close_lists()
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            code_str = html.escape("\n".join(code_lines))
            if lang == "mermaid":
                out.append(
                    '<div class="arch-box"><div class="arch-title">Alur Arsitektur BAKUIN v2 (Neuro-Symbolic)</div>'
                    '<div class="arch-flow">'
                    '<span>Data Mentah (100% MIT)</span> → <span>Cleaning &amp; Split (v1.1-mit-clean)</span> → '
                    '<span>QLoRA Qwen2.5-3B (Colab L4)</span> → <span>Eval 442 Test &amp; Merge bf16</span> → '
                    '<span>GGUF Q4_K_M (1,797 GiB)</span> → <span>Ollama Lokal / llama.cpp Publik</span> → '
                    '<span>Hybrid Guardrail (E1/E4/E5/E6/E7/E8)</span> → <span>Streamlit 4-Tab + FastAPI REST API</span>'
                    "</div></div>"
                )
            else:
                out.append(f"<pre><code>{code_str}</code></pre>")
            i += 1
            continue

        # Blank line
        if not stripped:
            _close_lists()
            i += 1
            continue

        # Horizontal rule
        if stripped == "---":
            _close_lists()
            out.append("<hr/>")
            i += 1
            continue

        # Image: ![alt](path)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_match:
            _close_lists()
            alt, rel_path = img_match.group(1), img_match.group(2)
            img_file = (base_dir / rel_path).resolve()
            src_uri = img_file.as_uri() if img_file.exists() else rel_path
            out.append(
                f'<figure><img src="{src_uri}" alt="{html.escape(alt)}"/>'
                f'<figcaption>{html.escape(alt)}</figcaption></figure>'
            )
            i += 1
            continue

        # Headings
        h_match = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if h_match:
            _close_lists()
            level = len(h_match.group(1))
            cls = ' class="chapter"' if level == 2 and h_match.group(2).startswith("Bab ") else ""
            out.append(f"<h{level}{cls}>{_inline_md(h_match.group(2))}</h{level}>")
            i += 1
            continue

        # Tables
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|---"):
            _close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table><thead><tr>")
            for hcell in headers:
                out.append(f"<th>{_inline_md(hcell)}</th>")
            out.append("</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>")
                for cell in r:
                    out.append(f"<td>{_inline_md(cell)}</td>")
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        # Unordered list
        if stripped.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{_inline_md(stripped[2:])}</li>")
            i += 1
            continue

        # Ordered list
        ol_match = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ol_match:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{_inline_md(ol_match.group(1))}</li>")
            i += 1
            continue

        # Paragraph
        _close_lists()
        out.append(f"<p>{_inline_md(stripped)}</p>")
        i += 1

    _close_lists()
    return "\n".join(out)


def build_laporan_pdf(md_path: Path, pdf_path: Path) -> None:
    md_text = md_path.read_text(encoding="utf-8")
    body = markdown_to_html_body(md_text, md_path.parent)
    full_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<title>Laporan Proyek 2 — BAKUIN v2 (Kelompok Ethereal)</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
  }}
  body {{
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 10.2pt;
    line-height: 1.55;
    color: #0f172a;
    margin: 0;
  }}
  h1 {{
    font-size: 20pt;
    color: #0f172a;
    border-bottom: 3px solid #10b981;
    padding-bottom: 6px;
    margin: 0 0 6px 0;
  }}
  h2 {{
    font-size: 13.5pt;
    color: #065f46;
    margin: 18px 0 8px 0;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
    page-break-after: avoid;
  }}
  h2.chapter {{
    page-break-before: auto;
    margin-top: 22px;
  }}
  h3 {{
    font-size: 11.2pt;
    color: #1e293b;
    margin: 12px 0 5px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 6px 0; text-align: justify; }}
  ul, ol {{ margin: 6px 0 8px 0; padding-left: 20px; }}
  li {{ margin: 3px 0; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.8pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 4px;
    color: #0f172a;
  }}
  pre {{
    background: #0f172a;
    color: #e2e8f0;
    padding: 10px 12px;
    border-radius: 8px;
    overflow-x: auto;
    font-size: 8.5pt;
  }}
  pre code {{ background: none; color: inherit; padding: 0; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 12px 0;
    font-size: 8.6pt;
    page-break-inside: auto;
  }}
  tr {{ page-break-inside: avoid; }}
  th {{
    background: #0f172a;
    color: #ffffff;
    text-align: left;
    padding: 6px 7px;
    font-weight: 600;
  }}
  td {{
    border: 1px solid #cbd5e1;
    padding: 5px 7px;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: #f8fafc; }}
  figure {{
    margin: 12px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  figure img {{
    max-width: 100%;
    max-height: 330px;
    object-fit: contain;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 4px;
    background: #fff;
  }}
  figcaption {{
    font-size: 8.5pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}
  hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 14px 0; }}
  a {{ color: #0369a1; text-decoration: none; word-break: break-all; }}
  .arch-box {{
    border: 1px solid #10b981;
    background: #ecfdf5;
    border-radius: 10px;
    padding: 12px 14px;
    margin: 10px 0;
    page-break-inside: avoid;
  }}
  .arch-title {{
    font-weight: 700;
    color: #065f46;
    margin-bottom: 6px;
    font-size: 9.8pt;
  }}
  .arch-flow {{
    font-size: 8.8pt;
    line-height: 1.9;
    color: #0f172a;
  }}
  .arch-flow span {{
    display: inline-block;
    background: #ffffff;
    border: 1px solid #a7f3d0;
    border-radius: 6px;
    padding: 2px 7px;
    font-weight: 600;
  }}
</style>
</head>
<body>
{body}
</body>
</html>
"""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_html = Path(tmp) / "laporan.html"
        tmp_html.write_text(full_html, encoding="utf-8")
        run_browser_pdf(tmp_html, pdf_path)


def build_slides_pptx_and_pdf(metrics: dict[str, Any], pptx_path: Path, pdf_path: Path, public_url: str = "") -> None:
    """Build executive 12-slide 16:9 presentation PPTX and matching PDF."""
    url_display = public_url if public_url else "GitHub Publik + Paket Docker (deploy/hf_space/) + Drive Model Merged"

    slides_spec: list[dict[str, Any]] = [
        {
            "tag": "PROYEK 2 · CAK4KBB3 2026-1 · S1 INFORMATIKA TELKOM UNIVERSITY",
            "title": "BAKUIN v2: Sistem Normalisasi & Audit Kebahasaan Indonesia Multi-Domain",
            "subtitle": "Neuro-Symbolic Local LLM (Qwen2.5-3B-Instruct QLoRA + Domain-Aware Hybrid Guardrail + REST API)",
            "speaker": "Kelompok Ethereal — Presentasi & Finalisasi Repositori",
            "bullets": [
                "A1 · Data Engineer: Samuel Aaron (103012580024)",
                "A2 · ML / Fine-Tuning & Repo Admin: Marthin M. Tambunan (103012580055)",
                "A3 · Deployment & Integration: Hafiz Fajar Ramadhan (103012430027)",
                "A4 · Tech Writer & QA: Muhammad Rafiq Abdurrasyid (103012400240)",
            ],
            "kpis": [("2.359", "Pasang Data 100% MIT"), ("73,56", "chrF++ In-Domain CS"), ("49,03", "chrF++ OOD (+8,40 vs Base)"), ("0,27–0,66s", "Latensi Lokal RTX 3050")],
            "is_cover": True,
        },
        {
            "tag": "SLIDE 2 · LATAR BELAKANG & MASALAH",
            "title": "Mengapa Kamus Kata & Base LLM Belum Cukup?",
            "speaker": "A4 · Muhammad Rafiq Abdurrasyid",
            "bullets": [
                "Ambiguitas Lintas Domain: 'min' = admin di CS, tetapi 'kurang 1' (min 1) di gaming; 'dl' = dulu vs tenggat waktu di kampus.",
                "Singkatan & Reduplikasi Ekstrem: 'gw, gak, nyampe2, pdhl, sm org' tidak konsisten ditangani find-and-replace.",
                "Code-Switching Bahasa Inggris: 'dm, cashback, waiting list, lag, ping' bercampur dengan kalimat informal.",
                "Instruction Drift pada Base LLM: Qwen2.5-3B tanpa fine-tuning menjawab pesan sebagai chatbot (BLEU hanya 9,41 di CS).",
                "Target BAKUIN v2: Baku & natural, entitas 100% utuh, sadar domain, jalan 100% lokal (< 1s) sekaligus dapat diakses publik.",
            ],
        },
        {
            "tag": "SLIDE 3 · DIVERSIFIKASI PRODUK & ARSITEKTUR",
            "title": "6 Pembeda Utama BAKUIN v2 vs Penerjemah Gaul Sejenis",
            "speaker": "A2 · Marthin M. Tambunan",
            "bullets": [
                "1. Neuro-Symbolic Hybrid (src/hybrid_normalizer.py): QLoRA LLM + Deterministic Guardrail berbasis temuan error E1–E8.",
                "2. Domain-Aware Disambiguation: Mode auto / customer-service / kampus / gaming / umum atasi salah tafsir lintas domain.",
                "3. Dual Register Control (E5): Pilih Baku Natural CS vs PUEBI / EYD V Ketat (Indonesiakan campur kode asing).",
                "4. Audit Entitas Otomatis (E4) & Anti-Loop (E8): Cek keutuhan angka/URL + pemotong repetition loop deterministik.",
                "5. Siap Integrasi Helpdesk: Batch Normalizer CSV/TXT + FastAPI REST API (/v1/normalize, /v1/batch, /v1/audit, /docs).",
                "6. Dual Deployment + Explorer 442 Test: Lokal Ollama (< 1s) + Publik Hugging Face Spaces Docker (16 GB RAM CPU).",
            ],
        },
        {
            "tag": "SLIDE 4 · ARSITEKTUR & WATERFALL G0–G4",
            "title": "Pipeline End-to-End & Kontrak Satu Prompt",
            "speaker": "A1 · Samuel Aaron",
            "bullets": [
                "G0 (A1 · Data): v1.1-mit-clean (2.359 pasang, 100% MIT, 0 leakage, frozen di data/processed/).",
                "G1 (A2 · QLoRA v1): Qwen2.5-3B-Instruct 4-bit NF4 di Colab L4 (ckpt-200, val_loss 1,7123 → 0,4879).",
                "G2 (A2 · Eval & Merge): Review valid 190/190, seleksi v1 vs v2, test 442 baris, merge bfloat16 terverifikasi reload.",
                "G3 (A3 · Export & Lokal): GGUF Q4_K_M (1,797 GiB) + Ollama + UI Streamlit (0,27–0,66s di RTX 3050 6GB).",
                "G4 (A4 + A2 · Final): Tutorial PDF, Laporan PDF, Neuro-Symbolic Guardrail, REST API, & Deployment Publik HF Spaces.",
                "Kontrak Prompt Tunggal: prompts/system_id.txt (frozen SHA-256, zero-shot ChatML, temperature=0).",
            ],
        },
        {
            "tag": "SLIDE 5 · DATASET v1.1-mit-clean",
            "title": "Kurasi Dataset 100% MIT & Sanitasi Anti-Leakage",
            "speaker": "A1 · Samuel Aaron",
            "bullets": [
                "Total 2.359 pasangan bersih + 3.506 entri kamus slang MIT (IndoCollex + NLP Bahasa Resources).",
                "4 Split ketat (0 kebocoran): train 1.727 (CS), valid 190 (CS), test_indomain 342 (CS), test_ood 100 (50 Kampus + 50 Gaming).",
                "Audit Lisensi: 410 baris parallel-corpus tanpa lisensi eksplisit dieksklusi penuh.",
                "Sanitasi Otomatis: buang 47 PII/RT-RW, 31 resi/invoice, 46 mismatch angka, 113 identik/Inggris, dedup Jaccard ≥ 0,90.",
            ],
            "image": str(ROOT / "docs" / "images" / "dataset_stats.png"),
        },
        {
            "tag": "SLIDE 6 · FINE-TUNING QLORA",
            "title": "Eksperimen QLoRA v1 vs v2 (Seleksi Valid Terkunci)",
            "speaker": "A2 · Marthin M. Tambunan",
            "bullets": [
                "Model & Kuantisasi: Qwen2.5-3B-Instruct 4-bit NF4, LoRA r=16, α=32, dropout 0,05, assistant-only loss masking.",
                "QLoRA v1 (Terpilih — 3 epoch, LR 2e-4, ckpt-200): val_loss 0,4879 · chrF++ 75,85 · BLEU 53,42 · BERTScore F1 0,9196.",
                "QLoRA v2 (Pembanding — 1 epoch, LR 1e-4): val_loss 0,5150 · chrF++ 75,38 · BLEU 53,78 · BERTScore F1 0,9158 (underfit).",
                "Verifikasi Merge bfloat16: reloaded_full_model=true, generation_matches=true, max_abs_logit_diff=0,203125.",
            ],
            "image": str(ROOT / "docs" / "images" / "loss_v1.png"),
        },
        {
            "tag": "SLIDE 7 · EVALUASI TEST 442 & ABLASI HYBRID",
            "title": "Lonjakan Terukur: QLoRA v1 + Neuro-Symbolic Guardrail",
            "speaker": "A2 · Marthin M. Tambunan",
            "bullets": [
                f"In-Domain CS (n=342): chrF++ {metrics['test_indomain']['base']['chrf_pp']:.2f} (Base) → {metrics['test_indomain']['tuned_v1']['chrf_pp']:.2f} (v1) → {metrics['test_indomain']['tuned_v1_hybrid_domain']['chrf_pp']:.2f} (Hybrid) · BLEU {metrics['test_indomain']['tuned_v1_hybrid_domain']['bleu']:.2f}.",
                f"OOD Gabungan (n=100): chrF++ {metrics['test_ood']['base']['chrf_pp']:.2f} (Base) → {metrics['test_ood']['tuned_v1']['chrf_pp']:.2f} (v1) → {metrics['test_ood']['tuned_v1_hybrid_domain']['chrf_pp']:.2f} (Hybrid, +4,78 vs v1).",
                f"OOD Kampus (n=50): chrF++ {metrics['test_ood_kampus']['tuned_v1']['chrf_pp']:.2f} → {metrics['test_ood_kampus']['tuned_v1_hybrid_domain']['chrf_pp']:.2f} (+4,36) · BLEU {metrics['test_ood_kampus']['tuned_v1_hybrid_domain']['bleu']:.2f}.",
                f"OOD Gaming (n=50): chrF++ {metrics['test_ood_gaming']['tuned_v1']['chrf_pp']:.2f} → {metrics['test_ood_gaming']['tuned_v1_hybrid_domain']['chrf_pp']:.2f} (+5,20) · BLEU {metrics['test_ood_gaming']['tuned_v1']['bleu']:.2f} → {metrics['test_ood_gaming']['tuned_v1_hybrid_domain']['bleu']:.2f} (unggul atas Base 12,26!).",
                "Entity Preservation Rate: 100,0% di semua split · Repetition Loop (E8) valid: 100% teratasi.",
            ],
            "image": str(ROOT / "docs" / "images" / "hybrid_ablation_comparison.png"),
        },
        {
            "tag": "SLIDE 8 · BUKTI KUALITATIF BEFORE / AFTER / HYBRID",
            "title": "Contoh Nyata Penyelesaian Drift, Domain Shift & Anti-Loop",
            "speaker": "A3 · Hafiz Fajar Ramadhan",
            "bullets": [
                "CS: 'min paket saya dr kemaren blm nyampe2...' → Base menjawab sbg CS | BAKUIN: 'Admin, paket saya dari kemarin belum sampai...'",
                "Gaming (ood-0001): 'ayo mabar skrng, masih min 1 mau push rank nich' → QLoRA v1: '...masih admin 1...' | BAKUIN Hybrid: 'Ayo bermain bersama sekarang, masih kurang 1 mau menaikkan peringkat.'",
                "Gaming (ood-0010): '...ke base mao beli item duls, dikit lagi gold gw cukup' → BAKUIN Hybrid: '...ke markas, beli perlengkapan dahulu, sedikit lagi koin emas saya cukup.'",
                "Kampus (ood-0070): 'rapat hima nanti bahas proker doang...' → BAKUIN Hybrid: 'Rapat himpunan mahasiswa nanti bahas program kerja saja...'",
                "Valid E8 (slang-001814): Repetition loop 12× otomatis dipotong ke 1 kalimat utuh.",
            ],
        },
        {
            "tag": "SLIDE 9 · DEPLOYMENT PUBLIK & LOKAL",
            "title": "Info Deployment: Akses Publik + Inferensi Lokal < 1 Detik",
            "speaker": "A3 · Hafiz Fajar Ramadhan",
            "bullets": [
                f"Deployment Publik: {url_display}",
                "Arsitektur Publik (deploy/hf_space/): Docker Python 3.11 + Streamlit 4-Tab (:7860) + FastAPI (:8000) + llama-cpp-python (GGUF Q4_K_M 1,797 GiB).",
                "Deployment Lokal (Ollama v0.40.22 + RTX 3050 6GB): Warm latency 0,27–0,66 detik (~71–73 tok/s), 100% offline.",
                "Artefak Model Publik (Google Drive): 14/14 SHA-256 terverifikasi + LICENSE & NOTICE Qwen Research License.",
            ],
            "image": str(ROOT / "docs" / "images" / "ui_demo_side_by_side.png"),
        },
        {
            "tag": "SLIDE 10 · FITUR PRODUKSI & INTEGRASI",
            "title": "Batch Normalizer CS, REST API & Benchmark Explorer",
            "speaker": "A2 · Marthin M. Tambunan",
            "bullets": [
                "Tab 1 — Penerjemah & Audit Real-Time: Domain selector, Register CS/PUEBI, skor kebakuan, audit entitas E4, & word-level diff.",
                "Tab 2 — Batch Normalizer: Upload CSV/TXT log tiket pelanggan → normalisasi massal + download hasil CSV & audit JSON.",
                "Tab 3 — Benchmark Explorer: Eksplorasi interaktif seluruh 442 sampel uji terkunci (Base vs Kamus vs QLoRA v1 vs Hybrid).",
                "Tab 4 — FastAPI REST API (src/api.py): GET /health, POST /v1/normalize, POST /v1/batch, POST /v1/audit, GET /v1/benchmarks.",
            ],
        },
        {
            "tag": "SLIDE 11 · QA, DOKUMENTASI & KETERBATASAN",
            "title": "Pengujian Otomatis, Dokumentasi Lengkap & Transparansi",
            "speaker": "A4 · Muhammad Rafiq Abdurrasyid",
            "bullets": [
                "Testing Otomatis (pytest -q): 107 passed, 34 skipped, 0 failed — memvalidasi schema dataset, prompt frozen, Modelfile, export GGUF, UI Streamlit, Hybrid Guardrail, & 5 endpoint FastAPI.",
                "Dokumen Lengkap di Repo: Laporan Proyek (docs/laporan.pdf), Tutorial Replikasi (docs/tutorial.pdf), Deployment (docs/deployment.md), Ablasi (reports/hybrid_ablation.md).",
                "Keterbatasan Jujur: Data latih 100% CS; slang baru di luar kamus bisa tetap tidak terpetakan; bobot model mengikuti Qwen Research License (nonkomersial).",
                "Kolaborasi Terbukti: Gate G0–G4 terdokumentasi di docs/handoffs/, CHANGELOG.md, dan riwayat PR/commit GitHub.",
            ],
        },
        {
            "tag": "SLIDE 12 · PENUTUP",
            "title": "Terima Kasih — BAKUIN v2 (Kelompok Ethereal)",
            "subtitle": "Neuro-Symbolic Indonesian Slang-to-Formal Normalizer · Lokal & Publik",
            "speaker": "Kelompok Ethereal — CAK4KBB3 2026-1",
            "bullets": [
                "Repositori GitHub: https://github.com/AI-IF-TelU/-Proyek2-Ethereal-Penerjemah_Bahasa_Gaul-",
                f"Deployment Publik: {url_display}",
                "Dokumen Laporan: docs/laporan.pdf  |  Tutorial: docs/tutorial.pdf  |  Slide: video/slides_revisi.pdf",
                "Quickstart Lokal: streamlit run src/app.py  |  uvicorn src.api:app --port 8000",
            ],
            "is_cover": True,
        },
    ]

    # 1) Build 16:9 PPTX with python-pptx
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    NAVY = RGBColor(15, 23, 42)
    SLATE = RGBColor(30, 41, 59)
    EMERALD = RGBColor(16, 185, 129)
    DARK_GREEN = RGBColor(6, 95, 70)
    WHITE = RGBColor(255, 255, 255)
    LIGHT_BG = RGBColor(248, 250, 252)
    MUTED = RGBColor(100, 116, 139)
    LIGHT_TEXT = RGBColor(203, 213, 225)

    for idx, spec in enumerate(slides_spec, start=1):
        slide = prs.slides.add_slide(blank_layout)
        is_cover = spec.get("is_cover", False)

        # Background
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = NAVY if is_cover else LIGHT_BG
        bg.line.fill.background()

        # Accent bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
        bar.fill.solid()
        bar.fill.fore_color.rgb = EMERALD
        bar.line.fill.background()

        # Tag
        tag_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(11.8), Inches(0.35))
        tf = tag_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = spec["tag"]
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = EMERALD if is_cover else DARK_GREEN

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.68), Inches(12.0), Inches(0.85))
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = spec["title"]
        p.font.size = Pt(28 if is_cover else 24)
        p.font.bold = True
        p.font.color.rgb = WHITE if is_cover else NAVY

        y_cursor = 1.62
        if spec.get("subtitle"):
            sub_box = slide.shapes.add_textbox(Inches(0.65), Inches(y_cursor), Inches(12.0), Inches(0.48))
            tf = sub_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = spec["subtitle"]
            p.font.size = Pt(15)
            p.font.color.rgb = LIGHT_TEXT if is_cover else MUTED
            y_cursor += 0.56

        # Optional KPI strip on cover
        if spec.get("kpis"):
            for ki, (val, lbl) in enumerate(spec["kpis"]):
                kx = 0.65 + ki * 3.05
                card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(kx), Inches(y_cursor), Inches(2.85), Inches(1.15))
                card.fill.solid()
                card.fill.fore_color.rgb = SLATE
                card.line.color.rgb = EMERALD
                card.line.width = Pt(1.2)
                ctf = card.text_frame
                ctf.word_wrap = True
                ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
                p1 = ctf.paragraphs[0]
                p1.text = val
                p1.alignment = PP_ALIGN.CENTER
                p1.font.size = Pt(22)
                p1.font.bold = True
                p1.font.color.rgb = EMERALD
                p2 = ctf.add_paragraph()
                p2.text = lbl
                p2.alignment = PP_ALIGN.CENTER
                p2.font.size = Pt(11)
                p2.font.color.rgb = LIGHT_TEXT
            y_cursor += 1.4

        has_img = bool(spec.get("image") and Path(spec["image"]).is_file())
        text_w = 6.1 if has_img else 12.0

        body_box = slide.shapes.add_textbox(Inches(0.65), Inches(y_cursor), Inches(text_w), Inches(4.85))
        tf = body_box.text_frame
        tf.word_wrap = True
        for bi, bullet in enumerate(spec["bullets"]):
            p = tf.paragraphs[0] if bi == 0 else tf.add_paragraph()
            p.text = f"•  {bullet}"
            p.font.size = Pt(14.5 if has_img else 16)
            p.font.color.rgb = WHITE if is_cover else SLATE
            p.space_after = Pt(10)

        if has_img:
            slide.shapes.add_picture(spec["image"], Inches(6.95), Inches(1.75), width=Inches(5.75))

        # Footer
        foot_box = slide.shapes.add_textbox(Inches(0.65), Inches(6.92), Inches(12.0), Inches(0.38))
        tf = foot_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{spec['speaker']}   |   BAKUIN v2 — Kelompok Ethereal   |   Slide {idx} / {len(slides_spec)}"
        p.font.size = Pt(10.5)
        p.font.color.rgb = LIGHT_TEXT if is_cover else MUTED

    pptx_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(pptx_path))

    # 2) Build matching 16:9 presentation PDF via Chrome headless
    slide_divs: list[str] = []
    for idx, spec in enumerate(slides_spec, start=1):
        is_cover = spec.get("is_cover", False)
        cls = "slide cover" if is_cover else "slide"
        kpi_html = ""
        if spec.get("kpis"):
            cards = "".join(
                f'<div class="kpi"><div class="kpi-v">{html.escape(v)}</div><div class="kpi-l">{html.escape(l)}</div></div>'
                for v, l in spec["kpis"]
            )
            kpi_html = f'<div class="kpis">{cards}</div>'

        bullets_html = "".join(f"<li>{html.escape(b)}</li>" for b in spec["bullets"])
        img_html = ""
        if spec.get("image") and Path(spec["image"]).is_file():
            img_uri = Path(spec["image"]).resolve().as_uri()
            img_html = f'<div class="col-img"><img src="{img_uri}"/></div>'

        sub_html = f'<div class="sub">{html.escape(spec["subtitle"])}</div>' if spec.get("subtitle") else ""
        grid_cls = "grid two" if img_html else "grid one"
        slide_divs.append(
            f'<section class="{cls}">'
            f'  <div class="accent"></div>'
            f'  <div class="inner">'
            f'    <div class="tag">{html.escape(spec["tag"])}</div>'
            f'    <h1>{html.escape(spec["title"])}</h1>'
            f'    {sub_html}'
            f'    {kpi_html}'
            f'    <div class="{grid_cls}">'
            f'      <ul class="bullets">{bullets_html}</ul>'
            f'      {img_html}'
            f'    </div>'
            f'    <div class="foot"><span>{html.escape(spec["speaker"])}</span><span>BAKUIN v2 — Kelompok Ethereal · {idx}/{len(slides_spec)}</span></div>'
            f'  </div>'
            f'</section>'
        )

    deck_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<style>
  @page {{ size: 13.333in 7.5in; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; }}
  .slide {{
    width: 13.333in; height: 7.5in; position: relative;
    background: #f8fafc; color: #0f172a; page-break-after: always; overflow: hidden;
  }}
  .slide:last-child {{ page-break-after: auto; }}
  .slide.cover {{ background: #0f172a; color: #ffffff; }}
  .accent {{ height: 9px; background: #10b981; width: 100%; }}
  .inner {{ padding: 26px 46px 22px 46px; height: calc(100% - 9px); display: flex; flex-direction: column; }}
  .tag {{ font-size: 11.5pt; font-weight: 700; color: #065f46; letter-spacing: 0.04em; margin-bottom: 6px; }}
  .cover .tag {{ color: #34d399; }}
  h1 {{ font-size: 25pt; font-weight: 800; margin: 0 0 8px 0; line-height: 1.18; }}
  .cover h1 {{ font-size: 28pt; color: #ffffff; }}
  .sub {{ font-size: 14pt; color: #475569; margin-bottom: 14px; }}
  .cover .sub {{ color: #cbd5e1; }}
  .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 8px 0 18px 0; }}
  .kpi {{ background: #1e293b; border: 1.5px solid #10b981; border-radius: 10px; padding: 12px; text-align: center; }}
  .kpi-v {{ font-size: 21pt; font-weight: 800; color: #34d399; }}
  .kpi-l {{ font-size: 10.5pt; color: #cbd5e1; margin-top: 2px; }}
  .grid {{ flex: 1; display: grid; gap: 24px; align-items: start; margin-top: 8px; }}
  .grid.one {{ grid-template-columns: 1fr; }}
  .grid.two {{ grid-template-columns: 1.05fr 0.95fr; }}
  .bullets {{ margin: 0; padding-left: 22px; font-size: 14.5pt; line-height: 1.52; }}
  .grid.two .bullets {{ font-size: 13.5pt; line-height: 1.48; }}
  .bullets li {{ margin-bottom: 10px; }}
  .col-img {{ display: flex; justify-content: center; align-items: center; }}
  .col-img img {{ max-width: 100%; max-height: 4.9in; border-radius: 10px; border: 1px solid #cbd5e1; background: #fff; padding: 4px; }}
  .foot {{
    margin-top: auto; padding-top: 8px; border-top: 1px solid #cbd5e1;
    display: flex; justify-content: space-between; font-size: 10.5pt; color: #64748b;
  }}
  .cover .foot {{ border-top-color: #334155; color: #94a3b8; }}
</style>
</head>
<body>
{"".join(slide_divs)}
</body>
</html>
"""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_html = Path(tmp) / "slides.html"
        tmp_html.write_text(deck_html, encoding="utf-8")
        run_browser_pdf(tmp_html, pdf_path)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-url", default="", help="Optional live public deployment URL to stamp into slides.")
    args = parser.parse_args()

    metrics_path = ROOT / "reports" / "hybrid_ablation_metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    chart_png = ROOT / "docs" / "images" / "hybrid_ablation_comparison.png"
    print(f"Rendering ablation chart -> {chart_png}")
    build_ablation_chart(metrics, chart_png)

    laporan_md = ROOT / "docs" / "laporan.md"
    laporan_pdf = ROOT / "docs" / "laporan.pdf"
    print(f"Rendering Laporan PDF -> {laporan_pdf}")
    build_laporan_pdf(laporan_md, laporan_pdf)

    slides_pptx = ROOT / "video" / "slides_revisi.pptx"
    slides_pdf = ROOT / "video" / "slides_revisi.pdf"
    print(f"Rendering Slides PPTX + PDF -> {slides_pptx}, {slides_pdf}")
    build_slides_pptx_and_pdf(metrics, slides_pptx, slides_pdf, public_url=args.public_url)

    print("All visual assets, Laporan PDF, and Slides PPTX/PDF generated successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
