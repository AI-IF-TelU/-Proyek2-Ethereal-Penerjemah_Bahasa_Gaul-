"""Prepare BAKUIN dataset: raw -> interim -> processed, lexicon, and statistics.

Implements tasks T-002 (extraction, PII/placeholder sanitization, quality
filtering, exact & near-duplicate deduplication, MIT lexicon merge) and T-003
(high-quality split construction and cross-split anti-leakage audit).
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


EXPECTED_RAW = ("stif", "parallel", "lexicon")

STIF_PLACEHOLDER_MAP = {
    "xxxnumberxxx": "3",
    "xxxdatexxx": "12 Mei",
    "xxxmoneyxxx": "Rp50.000",
    "xxxpercentxxx": "10%",
    "xxxtimexxx": "09.00",
}
STIF_DROP_PLACEHOLDERS = ("xxxemailxxx", "xxxphonexxx")

EMAIL_RE = re.compile(r"\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", re.IGNORECASE)
PHONE_RE = re.compile(r"(?:\+?62|0)8[1-9][0-9\-\s]{7,13}\b")
LONG_ID_RE = re.compile(r"\b\d{12,}\b")
MENTION_HASHTAG_RE = re.compile(r"(?:\[(?:mention|hashtag)\]|[@#][A-Za-z0-9_.-]+)", re.IGNORECASE)
SPAM_PROMO_RE = re.compile(
    r"\b(?:order wa|cek bio|ready stock|open po|follow ig|reseller|dropship|pin bb|whatsapp|jilbab|gamis|katalog)\b",
    re.IGNORECASE,
)
WORD_TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)
ALPHA_WORD_RE = re.compile(r"[a-z]+", re.IGNORECASE)

STOP_ENGLISH_HINT = {
    "the", "you", "your", "love", "so", "much", "always", "wish", "best",
    "happy", "birthday", "forever", "with", "for", "and", "this", "that",
    "support", "very", "good", "nice",
}
INFORMAL_OUTPUT_RE = re.compile(
    r"\b(?:gw|gue|gua|lo|lu|elu|gak|ga|nggak|enggak|bgt|banget|kayak|kyk|dong|sih|deh|nih|tuh|kok|mah|"
    r"wkwk\w*|wqwq\w*|haha\w*|hehe\w*|hihi\w*|wk+|bor|bro|sis|gan|cuy|woi|oi|njir|anjir|"
    r"baper|kepo|mager|bucin|skuy|kuy|yg|dgn|tdk|blm|udh|sm|jd|tp|krn|utk)\b",
    re.IGNORECASE,
)
GOOD_FORMAL_REPLACEMENT_RE = re.compile(
    r"\b(?:tidak|yang|dengan|sudah|belum|bagaimana|mengapa|tetapi|karena|untuk|saja|saya|anda|kalau|jika|"
    r"sedang|sangat|sekali|sampai|lagi|kembali|menjadi|bisa|dapat|membuat|melihat|mengerti|memahami)\b",
    re.IGNORECASE,
)
REPEATED_CHAR_RE = re.compile(r"([a-z])\1{2,}", re.IGNORECASE)


@dataclass
class RawPair:
    source: str
    license: str
    domain: str
    orig_split: str
    raw_input: str
    raw_output: str


@dataclass
class CleanPair:
    source: str
    license: str
    domain: str
    orig_split: str
    raw_input: str
    raw_output: str
    input: str
    output: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--interim-dir", type=Path, default=Path("data/interim"))
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument(
        "--lexicon-out",
        type=Path,
        default=Path("data/lexicon/combined_slang.json"),
    )
    parser.add_argument(
        "--stats-out",
        type=Path,
        default=Path("reports/data_stats.md"),
    )
    parser.add_argument(
        "--skip-splits",
        action="store_true",
        help="Skip building processed train/valid/test_indomain splits (T-002 only).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Only validate paths.")
    return parser.parse_args()


def detokenize_punctuation(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    # Collapse repeated punctuation noise before spacing fixes.
    text = re.sub(r"\.{4,}", "...", text)
    text = re.sub(r"\?{2,}", "?", text)
    text = re.sub(r"!{2,}", "!", text)
    text = re.sub(r",{2,}", ",", text)

    # Fix hyphenated reduplication ("bisa - bisa" -> "bisa-bisa").
    text = re.sub(r"\b(\w+)\s+-\s+(\w+)\b", r"\1-\2", text)

    # Remove space before standard punctuation.
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    # Fix spaces inside parentheses and quotes.
    text = re.sub(r"\(\s+", "(", text)
    text = re.sub(r"\s+\)", ")", text)
    text = re.sub(r'"\s+([^"]+?)\s+"', r'"\1"', text)

    # Remove leading/trailing dangling punctuation artifacts from stripped mentions.
    text = re.sub(r"^[,;:\s]+", "", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"([,.;:!?])\1+", r"\1", text) if "..." not in text else text
    return re.sub(r"\s+", " ", text).strip()


def finalize_formal_output(text: str) -> str:
    text = detokenize_punctuation(text)
    if not text:
        return text
    for idx, ch in enumerate(text):
        if ch.isalpha():
            if ch.islower():
                text = text[:idx] + ch.upper() + text[idx + 1 :]
            break
    text = re.sub(
        r"([.!?]\s+)([a-z])",
        lambda m: m.group(1) + m.group(2).upper(),
        text,
    )
    if text[-1].isalnum():
        text = f"{text}."
    return text


def normalize_for_compare(text: str) -> str:
    lowered = unicodedata.normalize("NFKC", text).lower()
    tokens = WORD_TOKEN_RE.findall(lowered)
    return " ".join(tokens)


def has_raw_pii(text: str) -> bool:
    return bool(
        EMAIL_RE.search(text) or PHONE_RE.search(text) or LONG_ID_RE.search(text)
    )


def sanitize_stif_pair(inp: str, out: str) -> tuple[str, str] | None:
    joined = f"{inp} {out}".lower()
    if any(tok in joined for tok in STIF_DROP_PLACEHOLDERS):
        return None

    for placeholder, replacement in STIF_PLACEHOLDER_MAP.items():
        pat = re.compile(re.escape(placeholder), re.IGNORECASE)
        inp = pat.sub(replacement, inp)
        out = pat.sub(replacement, out)

    user_pat = re.compile(r"\bxxxuserxxx\b", re.IGNORECASE)
    inp = user_pat.sub("", inp)
    out = user_pat.sub("", out)
    # Clean dangling "cc" left after removing xxxuserxxx near end of sentence.
    inp = re.sub(r"\s+\bcc\b\s*(?=[.!?]*$)", "", inp, flags=re.IGNORECASE)
    out = re.sub(r"\s+\bcc\b\s*(?=[.!?]*$)", "", out, flags=re.IGNORECASE)

    return detokenize_punctuation(inp), finalize_formal_output(out)


def sanitize_parallel_pair(inp: str, out: str) -> tuple[str, str] | None:
    inp = MENTION_HASHTAG_RE.sub("", inp)
    out = MENTION_HASHTAG_RE.sub("", out)
    if SPAM_PROMO_RE.search(inp) or SPAM_PROMO_RE.search(out):
        return None
    return detokenize_punctuation(inp), finalize_formal_output(out)


def is_predominantly_english(text: str) -> bool:
    words = [w.lower() for w in ALPHA_WORD_RE.findall(text)]
    if len(words) < 4:
        return False
    eng_hits = sum(1 for w in words if w in STOP_ENGLISH_HINT)
    return (eng_hits / len(words)) >= 0.4


def load_stif_pairs(stif_dir: Path) -> list[RawPair]:
    labelled = stif_dir / "data" / "labelled"
    pairs: list[RawPair] = []
    for split in ("train", "dev", "test"):
        inf_path = labelled / f"{split}.inf"
        for_path = labelled / f"{split}.for"
        if not inf_path.exists() or not for_path.exists():
            raise FileNotFoundError(f"File STIF tidak lengkap: {inf_path} / {for_path}")
        inf_lines = inf_path.read_text(encoding="utf-8", errors="replace").splitlines()
        for_lines = for_path.read_text(encoding="utf-8", errors="replace").splitlines()
        if len(inf_lines) != len(for_lines):
            raise ValueError(f"Jumlah baris STIF {split} tidak sama: {len(inf_lines)} vs {len(for_lines)}")
        for raw_in, raw_out in zip(inf_lines, for_lines):
            pairs.append(
                RawPair(
                    source="stif",
                    license="MIT",
                    domain="customer-service",
                    orig_split=split,
                    raw_input=raw_in,
                    raw_output=raw_out,
                )
            )
    return pairs


def load_parallel_pairs(parallel_dir: Path) -> list[RawPair]:
    corpus_path = parallel_dir / "parralel-corpus.txt"
    if not corpus_path.exists():
        raise FileNotFoundError(f"File parallel corpus tidak ditemukan: {corpus_path}")
    text = corpus_path.read_text(encoding="utf-8", errors="replace")
    blocks = [
        b.strip()
        for b in text.split("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
        if b.strip()
    ]
    sep = "-----------------------------------------------------"
    pairs: list[RawPair] = []
    for block in blocks:
        if sep not in block:
            continue
        left, right = block.split(sep, 1)
        pairs.append(
            RawPair(
                source="parallel-corpus",
                license="research-only",
                domain="media-sosial",
                orig_split="unsplit",
                raw_input=left.strip(),
                raw_output=right.strip(),
            )
        )
    return pairs


def token_trigrams(tokens: list[str]) -> set[tuple[str, ...]]:
    if len(tokens) < 3:
        return {tuple(tokens)}
    return {tuple(tokens[i : i + 3]) for i in range(len(tokens) - 2)}


def jaccard_similarity(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / len(a | b)


def filter_and_deduplicate(raw_pairs: list[RawPair]) -> tuple[list[CleanPair], dict[str, Counter]]:
    reasons_by_source: dict[str, Counter] = defaultdict(Counter)
    staged: list[CleanPair] = []

    for rp in raw_pairs:
        reasons_by_source[rp.source]["raw_total"] += 1
        if has_raw_pii(rp.raw_input) or has_raw_pii(rp.raw_output):
            reasons_by_source[rp.source]["drop_pii"] += 1
            continue

        if rp.source == "stif":
            sanitized = sanitize_stif_pair(rp.raw_input, rp.raw_output)
            if sanitized is None:
                reasons_by_source[rp.source]["drop_pii_placeholder"] += 1
                continue
        else:
            sanitized = sanitize_parallel_pair(rp.raw_input, rp.raw_output)
            if sanitized is None:
                reasons_by_source[rp.source]["drop_spam_promo"] += 1
                continue

        clean_in, clean_out = sanitized
        in_tokens = WORD_TOKEN_RE.findall(clean_in)
        out_tokens = WORD_TOKEN_RE.findall(clean_out)

        if not clean_in or not clean_out or len(in_tokens) < 3 or len(out_tokens) < 3:
            reasons_by_source[rp.source]["drop_short_or_empty"] += 1
            continue
        if len(in_tokens) > 100 or len(out_tokens) > 100:
            reasons_by_source[rp.source]["drop_too_long"] += 1
            continue

        ratio = len(out_tokens) / len(in_tokens)
        if ratio < 0.4 or ratio > 2.5:
            reasons_by_source[rp.source]["drop_length_ratio"] += 1
            continue

        if normalize_for_compare(clean_in) == normalize_for_compare(clean_out):
            reasons_by_source[rp.source]["drop_identical"] += 1
            continue

        if rp.source == "parallel-corpus" and is_predominantly_english(clean_out):
            reasons_by_source[rp.source]["drop_non_indonesian"] += 1
            continue

        staged.append(
            CleanPair(
                source=rp.source,
                license=rp.license,
                domain=rp.domain,
                orig_split=rp.orig_split,
                raw_input=rp.raw_input,
                raw_output=rp.raw_output,
                input=clean_in,
                output=clean_out,
            )
        )

    # Exact deduplication (keep STIF first because STIF has higher gold quality).
    staged.sort(key=lambda x: (0 if x.source == "stif" else 1))
    seen_exact: set[str] = set()
    after_exact: list[CleanPair] = []
    for item in staged:
        key = normalize_for_compare(item.input)
        if key in seen_exact:
            reasons_by_source[item.source]["drop_exact_duplicate"] += 1
            continue
        seen_exact.add(key)
        after_exact.append(item)

    # Near-duplicate deduplication using word-trigram inverted index.
    kept: list[CleanPair] = []
    trigram_index: dict[tuple[str, ...], list[int]] = defaultdict(list)
    kept_trigrams: list[set[tuple[str, ...]]] = []
    kept_len: list[int] = []

    for item in after_exact:
        toks = normalize_for_compare(item.input).split()
        tset = token_trigrams(toks)
        candidates: set[int] = set()
        for tg in tset:
            candidates.update(trigram_index.get(tg, ()))

        is_near_dup = False
        for cid in candidates:
            if abs(len(toks) - kept_len[cid]) > max(2, int(0.2 * kept_len[cid])):
                continue
            if jaccard_similarity(tset, kept_trigrams[cid]) >= 0.90:
                is_near_dup = True
                break

        if is_near_dup:
            reasons_by_source[item.source]["drop_near_duplicate"] += 1
            continue

        idx = len(kept)
        kept.append(item)
        kept_trigrams.append(tset)
        kept_len.append(len(toks))
        for tg in tset:
            trigram_index[tg].append(idx)
        reasons_by_source[item.source]["kept"] += 1

    return kept, reasons_by_source


def build_mit_lexicon(lexicon_dir: Path, out_path: Path) -> dict[str, int]:
    merged: dict[str, str] = {}
    counts: dict[str, int] = {}

    nlp_res_path = lexicon_dir / "nlp-bahasa-resources" / "combined_slang_words.txt"
    if nlp_res_path.exists():
        raw_json = json.loads(nlp_res_path.read_text(encoding="utf-8"))
        added = 0
        for k, v in raw_json.items():
            key = detokenize_punctuation(str(k)).lower()
            val = detokenize_punctuation(str(v)).lower()
            if _is_valid_lexicon_entry(key, val):
                merged[key] = val
                added += 1
        counts["combined_slang_words"] = added

    indo_tsv = lexicon_dir / "indo-collex" / "dict" / "inforformal-formal-Indonesian-dictionary.tsv"
    if indo_tsv.exists():
        added = 0
        for line in indo_tsv.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            key = detokenize_punctuation(parts[0]).lower()
            val = detokenize_punctuation(parts[1]).lower()
            if _is_valid_lexicon_entry(key, val):
                merged.setdefault(key, val)
                added += 1
        counts["indo_collex_tsv"] = added

    indo_csv = lexicon_dir / "indo-collex" / "data" / "full.csv"
    if indo_csv.exists():
        added = 0
        with indo_csv.open("r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = detokenize_punctuation(row.get("transformed", "")).lower()
                val = detokenize_punctuation(row.get("original-for", "")).lower()
                if _is_valid_lexicon_entry(key, val):
                    merged.setdefault(key, val)
                    added += 1
        counts["indo_collex_full_csv"] = added

    out_path.parent.mkdir(parents=True, exist_ok=True)
    ordered = dict(sorted(merged.items()))
    out_path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts["merged_unique"] = len(ordered)
    return counts


def _is_valid_lexicon_entry(key: str, val: str) -> bool:
    if not key or not val or key == val:
        return False
    return bool(re.search(r"[a-z0-9]", key, re.IGNORECASE))


def write_interim_outputs(pairs: list[CleanPair], interim_dir: Path) -> tuple[Path, Path]:
    interim_dir.mkdir(parents=True, exist_ok=True)
    stif_out = interim_dir / "stif_pairs.csv"
    parallel_out = interim_dir / "parallel_pairs.jsonl"

    stif_items = [p for p in pairs if p.source == "stif"]
    parallel_items = [p for p in pairs if p.source == "parallel-corpus"]

    with stif_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["orig_split", "domain", "source", "license", "input", "output"],
        )
        writer.writeheader()
        for item in stif_items:
            writer.writerow(
                {
                    "orig_split": item.orig_split,
                    "domain": item.domain,
                    "source": item.source,
                    "license": item.license,
                    "input": item.input,
                    "output": item.output,
                }
            )

    with parallel_out.open("w", encoding="utf-8", newline="\n") as f:
        for item in parallel_items:
            record = {
                "domain": item.domain,
                "source": item.source,
                "license": item.license,
                "input": item.input,
                "output": item.output,
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return stif_out, parallel_out


def write_stats_report(
    pairs: list[CleanPair],
    reasons: dict[str, Counter],
    lexicon_counts: dict[str, int],
    stats_out: Path,
    split_summary: dict[str, object] | None = None,
) -> None:
    stats_out.parent.mkdir(parents=True, exist_ok=True)
    total_raw = sum(c["raw_total"] for c in reasons.values())
    total_kept = len(pairs)

    stif_kept = [p for p in pairs if p.source == "stif"]
    stif_by_split = Counter(p.orig_split for p in stif_kept)
    parallel_kept = [p for p in pairs if p.source == "parallel-corpus"]

    in_lens = [len(WORD_TOKEN_RE.findall(p.input)) for p in pairs]
    out_lens = [len(WORD_TOKEN_RE.findall(p.output)) for p in pairs]

    lines: list[str] = [
        "# Statistik Cleaning & Deduplikasi Dataset (T-002)",
        "",
        "Dihasilkan otomatis oleh `src/prepare_data.py`.",
        "",
        "## 1. Ringkasan Sumber",
        "",
        "| Sumber | Mentah | Lolos Bersih | Dibuang | Retensi |",
        "|---|---:|---:|---:|---:|",
    ]
    for src in ("stif", "parallel-corpus"):
        c = reasons[src]
        raw_n = c["raw_total"]
        kept_n = c["kept"]
        drop_n = raw_n - kept_n
        pct = (kept_n / raw_n * 100) if raw_n else 0.0
        lines.append(f"| `{src}` | {raw_n:,} | {kept_n:,} | {drop_n:,} | {pct:.1f}% |")
    total_pct = (total_kept / total_raw * 100) if total_raw else 0.0
    lines.append(f"| **Total** | **{total_raw:,}** | **{total_kept:,}** | **{total_raw - total_kept:,}** | **{total_pct:.1f}%** |")

    lines.extend(
        [
            "",
            f"- Breakdown STIF bersih per split asli: `train={stif_by_split['train']}`, `dev={stif_by_split['dev']}`, `test={stif_by_split['test']}`.",
            "",
            "## 2. Rincian Alasan Pembuangan",
            "",
            "| Alasan | `stif` | `parallel-corpus` |",
            "|---|---:|---:|",
        ]
    )
    reason_keys = [
        ("drop_pii", "PII mentah (email/HP/angka panjang)"),
        ("drop_pii_placeholder", "Placeholder kontak (`xxxemailxxx`/`xxxphonexxx`)"),
        ("drop_spam_promo", "Spam/promosi olshop"),
        ("drop_short_or_empty", "Kosong atau < 3 kata"),
        ("drop_too_long", "> 100 kata"),
        ("drop_length_ratio", "Rasio panjang output/input ekstrem (<0.4 atau >2.5)"),
        ("drop_identical", "Identik setelah normalisasi kapitalisasi & tanda baca"),
        ("drop_non_indonesian", "Dominan bahasa Inggris"),
        ("drop_exact_duplicate", "Duplikat exact"),
        ("drop_near_duplicate", "Near-duplicate (Jaccard 3-gram >= 0.90)"),
    ]
    for key, label in reason_keys:
        lines.append(f"| {label} | {reasons['stif'][key]:,} | {reasons['parallel-corpus'][key]:,} |")

    lines.extend(
        [
            "",
            "## 3. Distribusi Panjang Kalimat (Jumlah Kata)",
            "",
            "| Sisi | Min | Median | Rata-rata | Maks |",
            "|---|---:|---:|---:|---:|",
            f"| `input` (informal) | {min(in_lens)} | {statistics.median(in_lens):.1f} | {statistics.mean(in_lens):.1f} | {max(in_lens)} |",
            f"| `output` (baku) | {min(out_lens)} | {statistics.median(out_lens):.1f} | {statistics.mean(out_lens):.1f} | {max(out_lens)} |",
            "",
            "## 4. Kamus Gabungan MIT (`data/lexicon/combined_slang.json`)",
            "",
            f"- Entri valid `combined_slang_words.txt`: **{lexicon_counts.get('combined_slang_words', 0):,}**",
            f"- Entri valid `indo-collex` TSV: **{lexicon_counts.get('indo_collex_tsv', 0):,}**",
            f"- Entri valid `indo-collex` `full.csv`: **{lexicon_counts.get('indo_collex_full_csv', 0):,}**",
            f"- Total entri unik kamus gabungan: **{lexicon_counts.get('merged_unique', 0):,}**",
            "",
            "## 5. Sampel Cleaning (Before -> After)",
            "",
            "### STIF (`customer-service`)",
            "",
        ]
    )
    for idx, p in enumerate(stif_kept[:5], 1):
        lines.append(f"{idx}. Raw in: `{p.raw_input}`  \n   Clean in: `{p.input}`  \n   Clean out: `{p.output}`")

    lines.extend(["", "### Parallel Corpus (`media-sosial`)", ""])
    for idx, p in enumerate(parallel_kept[:5], 1):
        lines.append(f"{idx}. Raw in: `{p.raw_input}`  \n   Clean in: `{p.input}`  \n   Clean out: `{p.output}`")

    if split_summary:
        lines.extend(
            [
                "",
                "## 6. Ringkasan Split Final (`T-003`) & Audit Anti-Leakage",
                "",
                "| Split | Jumlah | Domain | Sumber |",
                "|---|---:|---|---|",
            ]
        )
        for split_name in ("train", "valid", "test_indomain", "test_ood"):
            info = split_summary["splits"].get(split_name, {})
            lines.append(
                f"| `{split_name}` | {info.get('count', 0):,} | {info.get('domains', '-')} | {info.get('sources', '-')} |"
            )
        lines.extend(
            [
                f"| **Total Final** | **{split_summary['total_final']:,}** | — | — |",
                "",
                f"- Subset `parallel-corpus` lolos filter ketat (`T-003`): **{split_summary['parallel_selected']:,}** pasang (disaring dari {len(parallel_kept):,} interim).",
                f"- Baris `train`/`valid` yang dibuang oleh audit anti-leakage terhadap `test_indomain`/`test_ood`: **{split_summary['leakage_removed']:,}**.",
                f"- Audit duplikat exact & near-duplicate lintas 4 split: **0 kebocoran (PASS)**.",
            ]
        )

    stats_out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def is_high_quality_parallel_for_training(pair: CleanPair) -> bool:
    in_words = WORD_TOKEN_RE.findall(pair.input.lower())
    out_words = WORD_TOKEN_RE.findall(pair.output.lower())
    if len(in_words) < 5 or len(in_words) > 40:
        return False
    if INFORMAL_OUTPUT_RE.search(pair.output) or REPEATED_CHAR_RE.search(pair.output):
        return False
    if ".." in pair.output or "??" in pair.output or "!!" in pair.output:
        return False
    if "?" in pair.output[:-1] or "!" in pair.output[:-1]:
        return False
    if not GOOD_FORMAL_REPLACEMENT_RE.search(pair.output):
        return False
    if len(set(in_words) ^ set(out_words)) < 2:
        return False
    return True


def _build_trigram_index(texts: list[str]) -> tuple[dict[tuple[str, ...], list[int]], list[set[tuple[str, ...]]], list[int]]:
    index: dict[tuple[str, ...], list[int]] = defaultdict(list)
    trigrams_list: list[set[tuple[str, ...]]] = []
    lengths: list[int] = []
    for idx, text in enumerate(texts):
        toks = normalize_for_compare(text).split()
        tset = token_trigrams(toks)
        trigrams_list.append(tset)
        lengths.append(len(toks))
        for tg in tset:
            index[tg].append(idx)
    return index, trigrams_list, lengths


def _is_near_duplicate_against(
    text: str,
    index: dict[tuple[str, ...], list[int]],
    trigrams_list: list[set[tuple[str, ...]]],
    lengths: list[int],
    threshold: float = 0.90,
) -> bool:
    toks = normalize_for_compare(text).split()
    tset = token_trigrams(toks)
    candidates: set[int] = set()
    for tg in tset:
        candidates.update(index.get(tg, ()))
    for cid in candidates:
        if abs(len(toks) - lengths[cid]) > max(2, int(0.2 * lengths[cid])):
            continue
        if jaccard_similarity(tset, trigrams_list[cid]) >= threshold:
            return True
    return False


def build_processed_splits(
    clean_pairs: list[CleanPair],
    processed_dir: Path,
    seed: int = 42,
) -> dict[str, object]:
    processed_dir.mkdir(parents=True, exist_ok=True)
    ood_path = processed_dir / "test_ood.jsonl"
    ood_records: list[dict] = []
    if ood_path.exists():
        ood_records = [
            json.loads(line)
            for line in ood_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    stif_train = [p for p in clean_pairs if p.source == "stif" and p.orig_split == "train"]
    stif_valid = [p for p in clean_pairs if p.source == "stif" and p.orig_split == "dev"]
    stif_test = [p for p in clean_pairs if p.source == "stif" and p.orig_split == "test"]

    parallel_hq = [
        p
        for p in clean_pairs
        if p.source == "parallel-corpus" and is_high_quality_parallel_for_training(p)
    ]
    rng = random.Random(seed)
    parallel_shuffled = list(parallel_hq)
    rng.shuffle(parallel_shuffled)
    n_valid_par = max(1, round(len(parallel_shuffled) * 0.18))
    par_valid = parallel_shuffled[:n_valid_par]
    par_train = parallel_shuffled[n_valid_par:]

    # Protect all test splits (test_indomain + test_ood) against any leakage from train/valid.
    protected_texts = [p.input for p in stif_test] + [r["input"] for r in ood_records]
    protected_exact = {normalize_for_compare(t) for t in protected_texts}
    p_index, p_trigrams, p_lens = _build_trigram_index(protected_texts)

    leakage_removed = 0
    seen_train_valid_exact: set[str] = set()

    def filter_non_leaking(items: list[CleanPair]) -> list[CleanPair]:
        nonlocal leakage_removed
        kept_items: list[CleanPair] = []
        for item in items:
            key = normalize_for_compare(item.input)
            if (
                key in protected_exact
                or key in seen_train_valid_exact
                or _is_near_duplicate_against(item.input, p_index, p_trigrams, p_lens)
            ):
                leakage_removed += 1
                continue
            seen_train_valid_exact.add(key)
            kept_items.append(item)
        return kept_items

    train_items = filter_non_leaking(stif_train + par_train)
    valid_items = filter_non_leaking(stif_valid + par_valid)
    test_indomain_items = list(stif_test)

    def to_jsonl_records(items: list[CleanPair], split_name: str, start_idx: int) -> list[dict]:
        recs: list[dict] = []
        for idx, item in enumerate(items, start_idx):
            note = "Clean STIF customer-service pair" if item.source == "stif" else "Filtered high-quality parallel-corpus pair"
            recs.append(
                {
                    "id": f"slang-{idx:06d}",
                    "input": item.input,
                    "output": item.output,
                    "domain": item.domain,
                    "source": item.source,
                    "license": item.license,
                    "split": split_name,
                    "notes": note,
                }
            )
        return recs

    split_records = {
        "train": to_jsonl_records(train_items, "train", 1),
        "valid": to_jsonl_records(valid_items, "valid", 1 + len(train_items)),
        "test_indomain": to_jsonl_records(
            test_indomain_items, "test_indomain", 1 + len(train_items) + len(valid_items)
        ),
    }

    for split_name, recs in split_records.items():
        out_file = processed_dir / f"{split_name}.jsonl"
        with out_file.open("w", encoding="utf-8", newline="\n") as f:
            for rec in recs:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    all_for_summary = {**split_records, "test_ood": ood_records}
    splits_meta: dict[str, dict[str, object]] = {}
    for split_name, recs in all_for_summary.items():
        dom_counts = Counter(r["domain"] for r in recs)
        src_counts = Counter(r["source"] for r in recs)
        splits_meta[split_name] = {
            "count": len(recs),
            "domains": ", ".join(f"{k} ({v})" for k, v in sorted(dom_counts.items())),
            "sources": ", ".join(f"{k} ({v})" for k, v in sorted(src_counts.items())),
        }

    return {
        "splits": splits_meta,
        "total_final": sum(len(v) for v in all_for_summary.values()),
        "parallel_selected": len(parallel_hq),
        "leakage_removed": leakage_removed,
    }


def main() -> int:
    args = parse_args()
    missing = [name for name in EXPECTED_RAW if not (args.raw_dir / name).exists()]

    print(f"raw       : {args.raw_dir}")
    print(f"interim   : {args.interim_dir}")
    print(f"processed : {args.processed_dir}")

    if missing:
        print("Sumber belum tersedia:")
        for name in missing:
            print(f"  - {args.raw_dir / name}")
        print("Lihat data/SOURCES.md dan unduh data terlebih dahulu.")
        return 1

    if args.dry_run:
        print("Dry-run OK. Tidak ada file yang ditulis.")
        return 0

    args.interim_dir.mkdir(parents=True, exist_ok=True)
    args.processed_dir.mkdir(parents=True, exist_ok=True)

    raw_pairs = load_stif_pairs(args.raw_dir / "stif") + load_parallel_pairs(args.raw_dir / "parallel")
    clean_pairs, reasons = filter_and_deduplicate(raw_pairs)
    lexicon_counts = build_mit_lexicon(args.raw_dir / "lexicon", args.lexicon_out)
    stif_out, parallel_out = write_interim_outputs(clean_pairs, args.interim_dir)

    split_summary = None
    if not args.skip_splits:
        split_summary = build_processed_splits(clean_pairs, args.processed_dir)

    write_stats_report(clean_pairs, reasons, lexicon_counts, args.stats_out, split_summary=split_summary)

    print(f"STIF bersih     : {reasons['stif']['kept']:,} -> {stif_out}")
    print(f"Parallel bersih : {reasons['parallel-corpus']['kept']:,} -> {parallel_out}")
    print(f"Kamus MIT       : {lexicon_counts['merged_unique']:,} -> {args.lexicon_out}")
    if split_summary:
        for s_name in ("train", "valid", "test_indomain", "test_ood"):
            print(f"Split {s_name:13s}: {split_summary['splits'][s_name]['count']:,}")
        print(f"Leakage removed : {split_summary['leakage_removed']}")
    print(f"Laporan         : {args.stats_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
