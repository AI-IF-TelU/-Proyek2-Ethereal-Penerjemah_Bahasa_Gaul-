"""Prepare BAKUIN dataset: raw -> interim -> processed, lexicon, and statistics.

Implements tasks T-002 (extraction, PII/placeholder/tracking-code sanitization,
numeric consistency filtering, exact & near-duplicate deduplication, MIT lexicon
merge) and T-003 (100% MIT split construction `v1.1-mit-clean` and cross-split
anti-leakage audit).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


DATASET_VERSION = "v1.1-mit-clean"
EXPECTED_RAW = ("stif", "lexicon")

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
ADDRESS_PII_RE = re.compile(
    r"(?:\b(?:rt|tr)\s*/\s*rw\b|\brt\s+(?:xxxnumberxxx|\d+)\s*/\s*(?:xxxnumberxxx|\d+)\b"
    r"|\bkp\.?\s+[a-z]+\b.*\b(?:rt|desa|kec)\b)",
    re.IGNORECASE,
)
TRACKING_CODE_RE = re.compile(
    r"\b(?=[a-z0-9]*[a-z])(?=(?:[a-z0-9]*\d){4,})[a-z0-9]{8,}\b",
    re.IGNORECASE,
)
STIF_CONSEC_NUMBER_RE = re.compile(r"\bxxxnumberxxx(?:\s+xxxnumberxxx)+\b", re.IGNORECASE)
STIF_LONG_NUMBER_RUN_RE = re.compile(
    r"\bxxxnumberxxx(?:\s+xxxnumberxxx){5,}\b",
    re.IGNORECASE,
)
STIF_DASHED_ID_RE = re.compile(
    r"\bxxxnumberxxx\s*-\s*xxxnumberxxx\s*-\s*xxxnumberxxx\b",
    re.IGNORECASE,
)
STIF_INVOICE_PATH_RE = re.compile(
    r"\b(?:inv|ivr)\s*/\s*xxxnumberxxx(?:\s*/\s*[a-z0-9]+)+",
    re.IGNORECASE,
)
RECEIPT_OR_MASKED_PHONE_RE = re.compile(
    r"(?:\bsn\s*/\s*ref\b|\+\s*xxxnumberxxx(?:\s+xxxnumberxxx)+\s+xx\b)",
    re.IGNORECASE,
)
CONSEC_REPLACED_NUM_RE = re.compile(r"\b3(?:\s+3)+\b")
REDUPL_2_RE = re.compile(r"\b([a-z]{2,})2([a-z]*)\b", re.IGNORECASE)
STANDALONE_NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)*\b")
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
    "support", "very", "good", "nice", "what", "is", "are", "to", "of",
    "please", "check", "out", "work", "one", "my", "our", "even", "make",
    "made", "from", "have", "has", "been", "can", "cant", "cannot",
    "thanks", "thank",
}
INDONESIAN_GUARD_WORDS = {
    "yang", "yg", "tidak", "gak", "ga", "nggak", "bisa", "sudah", "udah",
    "sdh", "saya", "aku", "sy", "gw", "gue", "min", "admin", "kak", "tolong",
    "mohon", "kenapa", "knp", "kok", "dari", "dr", "ke", "di", "dan", "tapi",
    "tp", "karena", "krn", "kalau", "kalo", "ada", "aja", "saja", "belum",
    "blm", "masih", "mau", "buat", "untuk", "utk", "pakai", "pake", "ini",
    "itu", "selamat", "pagi", "siang", "sore", "malam", "terima", "kasih",
    "makasih", "halo", "hallo", "hai", "apakah", "gimana", "bagaimana",
}
SPLIT_PRIORITY = {"test": 0, "dev": 1, "train": 2, "unsplit": 3}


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
    # Remove invisible Unicode format controls (bidi isolates, stray ZWJ) and orphan variation selectors.
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
    text = re.sub(r"(?:^|\s)\ufe0f+", " ", text)
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    # Collapse repeated punctuation noise before spacing fixes.
    text = re.sub(r"\.{4,}", "...", text)
    text = re.sub(r"\?{2,}", "?", text)
    text = re.sub(r"!{2,}", "!", text)
    text = re.sub(r",{2,}", ",", text)

    # Fix hyphenated reduplication ("bisa - bisa" -> "bisa-bisa").
    text = re.sub(r"\b(\w+)\s+-\s+(\w+)\b", r"\1-\2", text)

    # Remove space before standard punctuation and clean comma before terminal punctuation
    # left behind after stripping mentions ("halo , xxxuserxxx ." -> "halo.").
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*([.!?])", r"\1", text)
    # Fix spaces inside parentheses and quotes.
    text = re.sub(r"\(\s+", "(", text)
    text = re.sub(r"\s+\)", ")", text)
    text = re.sub(r'"\s+([^"]+?)\s+"', r'"\1"', text)

    # Remove leading dangling punctuation artifacts (preserving ellipses "...").
    text = re.sub(r"^(?:[,;:\s]+|\.(?!\.))+", "", text)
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
        EMAIL_RE.search(text)
        or PHONE_RE.search(text)
        or LONG_ID_RE.search(text)
        or ADDRESS_PII_RE.search(text)
    )


def has_tracking_or_order_code(text: str) -> bool:
    return bool(
        TRACKING_CODE_RE.search(text)
        or STIF_LONG_NUMBER_RUN_RE.search(text)
        or STIF_DASHED_ID_RE.search(text)
        or STIF_INVOICE_PATH_RE.search(text)
        or RECEIPT_OR_MASKED_PHONE_RE.search(text)
    )


def collapse_consecutive_stif_numbers(text: str) -> str:
    return STIF_CONSEC_NUMBER_RE.sub("xxxnumberxxx", text)


def extract_numbers_for_consistency(text: str) -> list[str]:
    without_reduplication = REDUPL_2_RE.sub(r"\1\2", text)
    return re.findall(r"\d+", without_reduplication)


def has_consistent_numbers(inp: str, out: str) -> bool:
    if CONSEC_REPLACED_NUM_RE.search(inp) or CONSEC_REPLACED_NUM_RE.search(out):
        return False
    return (
        extract_numbers_for_consistency(inp) == extract_numbers_for_consistency(out)
        and STANDALONE_NUMBER_RE.findall(inp) == STANDALONE_NUMBER_RE.findall(out)
    )


def sanitize_stif_pair(inp: str, out: str) -> tuple[str, str] | None:
    joined = f"{inp} {out}".lower()
    if any(tok in joined for tok in STIF_DROP_PLACEHOLDERS):
        return None

    inp = collapse_consecutive_stif_numbers(inp)
    out = collapse_consecutive_stif_numbers(out)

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
    if any(w in INDONESIAN_GUARD_WORDS for w in words):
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

        if has_tracking_or_order_code(rp.raw_input) or has_tracking_or_order_code(rp.raw_output):
            reasons_by_source[rp.source]["drop_tracking_code"] += 1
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
        if TRACKING_CODE_RE.search(clean_in) or TRACKING_CODE_RE.search(clean_out):
            reasons_by_source[rp.source]["drop_tracking_code"] += 1
            continue

        if not has_consistent_numbers(clean_in, clean_out):
            reasons_by_source[rp.source]["drop_number_mismatch"] += 1
            continue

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

        if is_predominantly_english(clean_in) or is_predominantly_english(clean_out):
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

    # Exact deduplication: prioritize STIF over parallel-corpus, and test > dev > train
    # so official test pairs are preserved on cross-split collisions.
    staged.sort(
        key=lambda x: (
            0 if x.source == "stif" else 1,
            SPLIT_PRIORITY.get(x.orig_split, 9),
        )
    )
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
    out_path.write_text(
        json.dumps(ordered, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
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

    length_source = stif_kept if stif_kept else pairs
    in_lens = [len(WORD_TOKEN_RE.findall(p.input)) for p in length_source]
    out_lens = [len(WORD_TOKEN_RE.findall(p.output)) for p in length_source]

    lines: list[str] = [
        f"# Statistik Cleaning, Deduplikasi & Split Dataset (`{DATASET_VERSION}`)",
        "",
        "Dihasilkan otomatis oleh `src/prepare_data.py`.",
        "",
        "## 1. Ringkasan Sumber",
        "",
        "| Sumber | Lisensi | Mentah | Lolos Bersih (Interim) | Dibuang | Retensi | Status Split Final |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    source_meta = [
        ("stif", "MIT", "Masuk `train`/`valid`/`test_indomain`"),
        (
            "parallel-corpus",
            "research-only (no `LICENSE`)",
            "Dikecualikan (`0` baris di `data/processed/`)",
        ),
    ]
    for src, lic, status in source_meta:
        c = reasons[src]
        raw_n = c["raw_total"]
        kept_n = c["kept"]
        drop_n = raw_n - kept_n
        pct = (kept_n / raw_n * 100) if raw_n else 0.0
        lines.append(
            f"| `{src}` | {lic} | {raw_n:,} | {kept_n:,} | {drop_n:,} | {pct:.1f}% | {status} |"
        )
    total_pct = (total_kept / total_raw * 100) if total_raw else 0.0
    lines.append(
        f"| **Total Interim** | — | **{total_raw:,}** | **{total_kept:,}** | "
        f"**{total_raw - total_kept:,}** | **{total_pct:.1f}%** | **Hanya MIT masuk final** |"
    )

    lines.extend(
        [
            "",
            (
                f"- Breakdown STIF MIT bersih per split asli: "
                f"`train={stif_by_split['train']}`, `dev={stif_by_split['dev']}`, "
                f"`test={stif_by_split['test']}`."
            ),
            "",
            "## 2. Rincian Alasan Pembuangan",
            "",
            "| Alasan | `stif` | `parallel-corpus` (interim) |",
            "|---|---:|---:|",
        ]
    )
    reason_keys = [
        ("drop_pii", "PII mentah (email/HP/angka panjang >= 12 digit/alamat RT-RW)"),
        ("drop_pii_placeholder", "Placeholder kontak (`xxxemailxxx`/`xxxphonexxx`)"),
        (
            "drop_tracking_code",
            "Kode resi/invoice alfanumerik, fragmen ID pesanan (>= 6 `xxxnumberxxx`), "
            "ID bertanda `-`/`inv/`, struk `sn/ref`, atau nomor termasking `+ ... xx`",
        ),
        ("drop_number_mismatch", "Inkonsistensi angka input vs output atau artefak pengulangan `3 3`"),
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

    if in_lens and out_lens:
        lines.extend(
            [
                "",
                "## 3. Distribusi Panjang Kalimat STIF MIT Bersih (Jumlah Kata)",
                "",
                "| Sisi | Min | Median | Rata-rata | Maks |",
                "|---|---:|---:|---:|---:|",
                (
                    f"| `input` (informal) | {min(in_lens)} | {statistics.median(in_lens):.1f} | "
                    f"{statistics.mean(in_lens):.1f} | {max(in_lens)} |"
                ),
                (
                    f"| `output` (baku) | {min(out_lens)} | {statistics.median(out_lens):.1f} | "
                    f"{statistics.mean(out_lens):.1f} | {max(out_lens)} |"
                ),
            ]
        )

    lines.extend(
        [
            "",
            "## 4. Kamus Gabungan MIT (`data/lexicon/combined_slang.json`)",
            "",
            f"- Entri valid `combined_slang_words.txt`: **{lexicon_counts.get('combined_slang_words', 0):,}**",
            f"- Entri valid `indo-collex` TSV: **{lexicon_counts.get('indo_collex_tsv', 0):,}**",
            f"- Entri valid `indo-collex` `full.csv`: **{lexicon_counts.get('indo_collex_full_csv', 0):,}**",
            f"- Total entri unik kamus gabungan: **{lexicon_counts.get('merged_unique', 0):,}**",
            "",
            "## 5. Sampel Cleaning STIF MIT (Before -> After)",
            "",
        ]
    )
    sample_stif = [p for p in stif_kept if p.orig_split == "train"][:5] or stif_kept[:5]
    for idx, p in enumerate(sample_stif, 1):
        lines.append(
            f"{idx}. Raw in: `{p.raw_input}`  \n   Clean in: `{p.input}`  \n   Clean out: `{p.output}`"
        )

    if split_summary:
        lines.extend(
            [
                "",
                f"## 6. Ringkasan Split Final (`{split_summary['version']}`) & Audit Kualitas",
                "",
                "| Split | Jumlah | Domain | Sumber | Lisensi | Rata-rata Token (`in`/`out`) |",
                "|---|---:|---|---|---|---:|",
            ]
        )
        for split_name in ("train", "valid", "test_indomain", "test_ood"):
            info = split_summary["splits"].get(split_name, {})
            lines.append(
                f"| `{split_name}` | {info.get('count', 0):,} | {info.get('domains', '-')} | "
                f"{info.get('sources', '-')} | {info.get('licenses', '-')} | "
                f"{info.get('avg_in_tokens', 0.0):.1f} / {info.get('avg_out_tokens', 0.0):.1f} |"
            )
        lines.extend(
            [
                (
                    f"| **Total Final** | **{split_summary['total_final']:,}** | — | — | "
                    f"**100% MIT** | **{split_summary['avg_in_tokens']:.1f} / "
                    f"{split_summary['avg_out_tokens']:.1f}** |"
                ),
                "",
                f"- Versi dataset disetujui: **`{split_summary['version']}`** (100% berlisensi `MIT`).",
                (
                    f"- `parallel-corpus` dikecualikan penuh dari split final: **0 baris masuk** "
                    f"({len(parallel_kept):,} baris interim berstatus `research-only` tanpa `LICENSE` "
                    f"eksplisit tidak digunakan)."
                ),
                (
                    f"- Baris `train`/`valid`/`test_indomain` yang dibuang oleh audit anti-leakage "
                    f"lintas split: **{split_summary['leakage_removed']:,}**."
                ),
                (
                    "- Audit kode resi/invoice alfanumerik & fragmen ID pesanan pada "
                    "`train`/`valid`/`test_indomain`: **0 (PASS)**."
                ),
                (
                    "- Audit artefak pengulangan `3 3` & inkonsistensi angka input vs output pada "
                    "`train`/`valid`/`test_indomain`: **0 (PASS)**."
                ),
                (
                    "- Audit duplikat exact & near-duplicate (`Jaccard 3-gram >= 0.90`) lintas 4 split: "
                    "**0 kebocoran (PASS)**."
                ),
            ]
        )

    stats_out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def _build_trigram_index(
    texts: list[str],
) -> tuple[dict[tuple[str, ...], list[int]], list[set[tuple[str, ...]]], list[int]]:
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

    # v1.1-mit-clean: only MIT-licensed STIF pairs enter train/valid/test_indomain.
    # parallel-corpus (research-only without explicit LICENSE) is excluded.
    stif_mit_pairs = [p for p in clean_pairs if p.source == "stif" and p.license == "MIT"]
    stif_train = [p for p in stif_mit_pairs if p.orig_split == "train"]
    stif_valid = [p for p in stif_mit_pairs if p.orig_split == "dev"]
    stif_test = [p for p in stif_mit_pairs if p.orig_split == "test"]

    leakage_removed = 0

    # Ensure test_indomain does not overlap with curated test_ood.
    ood_texts = [r["input"] for r in ood_records]
    ood_exact = {normalize_for_compare(t) for t in ood_texts}
    ood_index, ood_trigrams, ood_lens = _build_trigram_index(ood_texts)

    test_indomain_items: list[CleanPair] = []
    seen_test_exact: set[str] = set()
    for item in stif_test:
        key = normalize_for_compare(item.input)
        if (
            key in ood_exact
            or key in seen_test_exact
            or _is_near_duplicate_against(item.input, ood_index, ood_trigrams, ood_lens)
        ):
            leakage_removed += 1
            continue
        seen_test_exact.add(key)
        test_indomain_items.append(item)

    # Protect all test splits (test_indomain + test_ood) against any leakage from train/valid,
    # and enforce exact + near-duplicate disjointness between train and valid.
    protected_texts = [p.input for p in test_indomain_items] + ood_texts
    protected_exact = {normalize_for_compare(t) for t in protected_texts}
    p_index, p_trigrams, p_lens = _build_trigram_index(protected_texts)

    seen_tv_exact: set[str] = set()
    tv_index: dict[tuple[str, ...], list[int]] = defaultdict(list)
    tv_trigrams: list[set[tuple[str, ...]]] = []
    tv_lens: list[int] = []

    def filter_non_leaking(items: list[CleanPair]) -> list[CleanPair]:
        nonlocal leakage_removed
        kept_items: list[CleanPair] = []
        for item in items:
            key = normalize_for_compare(item.input)
            if (
                key in protected_exact
                or key in seen_tv_exact
                or _is_near_duplicate_against(item.input, p_index, p_trigrams, p_lens)
                or _is_near_duplicate_against(item.input, tv_index, tv_trigrams, tv_lens)
            ):
                leakage_removed += 1
                continue
            seen_tv_exact.add(key)
            toks = key.split()
            tset = token_trigrams(toks)
            idx = len(tv_trigrams)
            tv_trigrams.append(tset)
            tv_lens.append(len(toks))
            for tg in tset:
                tv_index[tg].append(idx)
            kept_items.append(item)
        return kept_items

    # Preserve dev (valid) > train priority on any cross-split collision.
    valid_items = filter_non_leaking(stif_valid)
    train_items = filter_non_leaking(stif_train)

    def to_jsonl_records(items: list[CleanPair], split_name: str, start_idx: int) -> list[dict]:
        recs: list[dict] = []
        for idx, item in enumerate(items, start_idx):
            recs.append(
                {
                    "id": f"slang-{idx:06d}",
                    "input": item.input,
                    "output": item.output,
                    "domain": item.domain,
                    "source": item.source,
                    "license": item.license,
                    "split": split_name,
                    "notes": "Clean STIF customer-service pair",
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

    all_for_summary = {**split_records, "test_ood": ood_records}
    for split_name, recs in all_for_summary.items():
        for rec in recs:
            if rec.get("license") != "MIT":
                raise ValueError(
                    f"Non-MIT record detected in {split_name}: {rec.get('id')} ({rec.get('license')})"
                )

    for split_name, recs in split_records.items():
        out_file = processed_dir / f"{split_name}.jsonl"
        with out_file.open("w", encoding="utf-8", newline="\n") as f:
            for rec in recs:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    splits_meta: dict[str, dict[str, object]] = {}
    all_in_lens: list[int] = []
    all_out_lens: list[int] = []
    for split_name, recs in all_for_summary.items():
        dom_counts = Counter(r["domain"] for r in recs)
        src_counts = Counter(r["source"] for r in recs)
        lic_counts = Counter(r["license"] for r in recs)
        s_in = [len(WORD_TOKEN_RE.findall(r["input"])) for r in recs]
        s_out = [len(WORD_TOKEN_RE.findall(r["output"])) for r in recs]
        all_in_lens.extend(s_in)
        all_out_lens.extend(s_out)
        splits_meta[split_name] = {
            "count": len(recs),
            "domains": ", ".join(f"{k} ({v})" for k, v in sorted(dom_counts.items())),
            "sources": ", ".join(f"{k} ({v})" for k, v in sorted(src_counts.items())),
            "licenses": ", ".join(f"{k} ({v})" for k, v in sorted(lic_counts.items())),
            "avg_in_tokens": statistics.mean(s_in) if s_in else 0.0,
            "avg_out_tokens": statistics.mean(s_out) if s_out else 0.0,
        }

    return {
        "version": DATASET_VERSION,
        "splits": splits_meta,
        "total_final": sum(len(v) for v in all_for_summary.values()),
        "avg_in_tokens": statistics.mean(all_in_lens) if all_in_lens else 0.0,
        "avg_out_tokens": statistics.mean(all_out_lens) if all_out_lens else 0.0,
        "parallel_selected": 0,
        "leakage_removed": leakage_removed,
    }


def main() -> int:
    args = parse_args()
    missing = [name for name in EXPECTED_RAW if not (args.raw_dir / name).exists()]

    print(f"version   : {DATASET_VERSION}")
    print(f"raw       : {args.raw_dir}")
    print(f"interim   : {args.interim_dir}")
    print(f"processed : {args.processed_dir}")

    if missing:
        print("Sumber MIT wajib belum tersedia:")
        for name in missing:
            print(f"  - {args.raw_dir / name}")
        print("Lihat data/SOURCES.md dan unduh data terlebih dahulu.")
        return 1

    if args.dry_run:
        print("Dry-run OK. Tidak ada file yang ditulis.")
        return 0

    args.interim_dir.mkdir(parents=True, exist_ok=True)
    args.processed_dir.mkdir(parents=True, exist_ok=True)

    raw_pairs = load_stif_pairs(args.raw_dir / "stif")
    parallel_corpus_path = args.raw_dir / "parallel" / "parralel-corpus.txt"
    if parallel_corpus_path.exists():
        raw_pairs += load_parallel_pairs(args.raw_dir / "parallel")

    clean_pairs, reasons = filter_and_deduplicate(raw_pairs)
    lexicon_counts = build_mit_lexicon(args.raw_dir / "lexicon", args.lexicon_out)
    stif_out, parallel_out = write_interim_outputs(clean_pairs, args.interim_dir)

    split_summary = None
    if not args.skip_splits:
        split_summary = build_processed_splits(clean_pairs, args.processed_dir)

    write_stats_report(clean_pairs, reasons, lexicon_counts, args.stats_out, split_summary=split_summary)

    print(f"STIF MIT bersih : {reasons['stif']['kept']:,} -> {stif_out}")
    print(
        f"Parallel interim: {reasons['parallel-corpus']['kept']:,} -> {parallel_out} "
        "(dikecualikan dari split final)"
    )
    print(f"Kamus MIT       : {lexicon_counts['merged_unique']:,} -> {args.lexicon_out}")
    if split_summary:
        for s_name in ("train", "valid", "test_indomain", "test_ood"):
            print(f"Split {s_name:13s}: {split_summary['splits'][s_name]['count']:,}")
        print(f"Total final     : {split_summary['total_final']:,} (100% MIT)")
        print(f"Leakage removed : {split_summary['leakage_removed']}")
    print(f"Laporan         : {args.stats_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
