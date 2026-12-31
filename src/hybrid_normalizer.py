"""Neuro-Symbolic Hybrid Guardrail, Domain Disambiguation, and Linguistic Audit for BAKUIN.

This module implements BAKUIN's post-LLM diversification layer on top of the frozen
Qwen2.5-3B-Instruct QLoRA model (`bakuin-tuned`), addressing real failure modes
documented in `reports/evaluation_report.md`:
  - E1: Unseen domain slang left untranslated (kampus / gaming).
  - E4: Entity / number / URL preservation auditing.
  - E5: Configurable code-switching policy (`cs_natural` vs `puebi_ketat`).
  - E6: Cross-domain ambiguity / domain shift (e.g. gaming `min 1` -> `kurang 1`,
        not `admin 1`; campus `dl` -> `tenggat waktu`, not `dulu`).
  - E7: EYD V / PUEBI orthography (locative `di` vs passive prefix `di-`, KBBI spellings).
  - E8: Deterministic repetition-loop detection and truncation.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_LEXICON_PATH = Path(__file__).resolve().parents[1] / "data" / "lexicon" / "combined_slang.json"

SUPPORTED_DOMAINS = ("auto", "customer-service", "kampus", "gaming", "umum")
SUPPORTED_REGISTERS = ("cs_natural", "puebi_ketat")

DOMAIN_KEYWORDS: dict[str, set[str]] = {
    "gaming": {
        "mabar", "rank", "push", "respawn", "lag", "ping", "afk", "noob", "cupu",
        "bapuk", "gacor", "goks", "warin", "skin", "char", "stat", "gold", "assassin",
        "aim", "mvp", "gameplay", "in-game", "ingame", "lobby", "match", "squad",
        "party", "carry", "toxic", "nerf", "buff", "respawn", "gg", "ez", "clutch",
        "heal", "damage", "dmg", "ult", "ulti", "jungler", "roam", "midlane", "topup",
    },
    "kampus": {
        "dosen", "dospem", "dosbing", "asdos", "kuliah", "matkul", "sks", "krs",
        "khs", "ipk", "hima", "proker", "ukm", "praktikum", "skripsi", "sempro",
        "semhas", "sidang", "beasiswa", "rekomendasi", "ujian", "uts", "uas",
        "modul", "kampus", "mahasiswa", "mhs", "kelas", "kls", "revisi", "panitia",
        "divisi", "jobdesc", "presentasi", "kelompok", "ruang", "lab", "asistensi",
    },
    "customer-service": {
        "min", "mimin", "admin", "paket", "resi", "driver", "grab", "gojek", "gosend",
        "grabfood", "gofood", "pulsa", "kuota", "smartfren", "telkomsel", "simpati",
        "bca", "rekening", "rek", "saldo", "trf", "tf", "transfer", "cashback",
        "voucher", "promo", "order", "pesanan", "checkout", "refund", "cancel",
        "cancell", "dm", "cs", "pelanggan", "merchant", "kurir", "pengiriman",
        "transaksi", "tagihan", "komplain", "keluhan", "akun", "login", "otp",
    },
}

# Domain-specific lexicons derived from general Indonesian domain usage.
GAMING_GLOSSARY: dict[str, str] = {
    "push rank": "menaikkan peringkat",
    "in game": "sedang bermain",
    "in-game": "sedang bermain",
    "mabar": "bermain bersama",
    "respawn": "hidup kembali",
    "warin": "ajak bertempur",
    "gacor": "sangat gemilang",
    "goks": "luar biasa",
    "bapuk": "buruk",
    "samsek": "sama sekali",
    "ez": "mudah",
    "afk": "tidak aktif",
    "noob": "pemula",
    "cupu": "kurang mahir",
    "toxic": "kasar",
    "carry": "menggendong tim",
    "aim": "bidikan",
    "skin": "tampilan karakter",
    "char": "karakter",
    "stat": "atribut",
    "gold": "koin emas",
    "item": "perlengkapan",
    "base": "markas",
    "invite": "undangan",
    "training": "latihan",
    "challenge": "tantangan",
    "mvp": "pemain terbaik",
    "assassin": "penyerang",
    "cover": "lindungi",
    "lag": "lambat",
    "ping": "latensi koneksi",
    "dc": "terputus koneksi",
}

KAMPUS_GLOSSARY: dict[str, str] = {
    "waiting list": "daftar tunggu",
    "dospem": "dosen pembimbing",
    "dosbing": "dosen pembimbing",
    "asdos": "asisten dosen",
    "matkul": "mata kuliah",
    "sks": "satuan kredit semester",
    "krs": "kartu rencana studi",
    "khs": "kartu hasil studi",
    "ipk": "indeks prestasi kumulatif",
    "hima": "himpunan mahasiswa",
    "proker": "program kerja",
    "ukm": "unit kegiatan mahasiswa",
    "jobdesc": "uraian tugas",
    "sempro": "seminar proposal",
    "semhas": "seminar hasil",
    "ketuker": "tertukar",
    "nyangkut": "tertahan",
    "ngambang": "belum jelas",
    "kls": "kelas",
    "mhs": "mahasiswa",
    "dl": "tenggat waktu",
}

UNIVERSAL_SLANG_RESIDUAL: dict[str, str] = {
    "gw": "saya",
    "gue": "saya",
    "gua": "saya",
    "lo": "Anda",
    "lu": "Anda",
    "gak": "tidak",
    "ga": "tidak",
    "nggak": "tidak",
    "ngga": "tidak",
    "gk": "tidak",
    "udah": "sudah",
    "udh": "sudah",
    "blm": "belum",
    "blom": "belum",
    "skrg": "sekarang",
    "skrng": "sekarang",
    "samsek": "sama sekali",
    "kudu": "harus",
    "skalian": "sekalian",
    "mesti": "harus",
    "ketuker": "tertukar",
    "bgt": "sekali",
    "kmrn": "kemarin",
    "bsk": "besok",
    "yg": "yang",
    "dgn": "dengan",
    "utk": "untuk",
    "tdk": "tidak",
    "sdh": "sudah",
    "tsb": "tersebut",
    "pdhl": "padahal",
    "thx": "terima kasih",
    "makasih": "terima kasih",
    "bucin": "terobsesi dengan pasangan",
    "santuy": "santai",
    "otw": "dalam perjalanan",
}

# Strict PUEBI / EYD V code-switching replacements (applied only in `puebi_ketat`).
STRICT_CODESWITCH_MAP: dict[str, str] = {
    "customer service": "layanan pelanggan",
    "follow up": "tindak lanjut",
    "birthday gift": "hadiah ulang tahun",
    "not connection": "tidak ada koneksi",
    "sign up": "mendaftar",
    "dm": "pesan langsung",
    "login": "masuk akun",
    "cashback": "uang kembali",
    "checkout": "pembayaran",
    "error": "galat",
    "refund": "pengembalian dana",
    "update": "pembaruan",
    "unlimited": "tanpa batas",
    "urgent": "darurat",
    "driver": "pengemudi",
    "cs": "layanan pelanggan",
    "fu": "tindak lanjut",
    "cancel": "batalkan",
    "cancell": "batalkan",
    "order": "pesanan",
    "voucher": "kupon",
    "busy": "sibuk",
    "mission": "misi",
    "request": "meminta",
    "requirement": "persyaratan",
    "done": "selesai",
    "follow": "mengikuti",
    "screenshot": "tangkapan layar",
    "link": "tautan",
    "email": "surel",
    "upload": "unggah",
    "download": "unduh",
    "story": "unggahan cerita",
    "vibe": "suasana",
}

# EYD V / KBBI orthography pairs (safe across all domains).
EYD_LOCATIVE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bdimana\b", re.IGNORECASE), "di mana"),
    (re.compile(r"\bdisana\b", re.IGNORECASE), "di sana"),
    (re.compile(r"\bdisini\b", re.IGNORECASE), "di sini"),
    (re.compile(r"\bdisitu\b", re.IGNORECASE), "di situ"),
    (re.compile(r"\bdibawah\b", re.IGNORECASE), "di bawah"),
    (re.compile(r"\bdiatas\b", re.IGNORECASE), "di atas"),
    (re.compile(r"\bdidalam\b", re.IGNORECASE), "di dalam"),
    (re.compile(r"\bdiluar\b", re.IGNORECASE), "di luar"),
    (re.compile(r"\bdidepan\b", re.IGNORECASE), "di depan"),
    (re.compile(r"\bdibelakang\b", re.IGNORECASE), "di belakang"),
    (re.compile(r"\bdidaerah\b", re.IGNORECASE), "di daerah"),
    (re.compile(r"\bdirumah\b", re.IGNORECASE), "di rumah"),
    (re.compile(r"\bdikampus\b", re.IGNORECASE), "di kampus"),
    (re.compile(r"\bdikelas\b", re.IGNORECASE), "di kelas"),
]

PASSIVE_VERBS = (
    "gunakan", "periksa", "kirim", "terima", "jual", "beli", "proses", "bantu",
    "cek", "balas", "filter", "perbaiki", "tambah", "tambahkan", "hapus", "buka",
    "tutup", "ubah", "ganti", "ulang", "ulangi", "ambil", "buat", "bayar",
    "transfer", "batalkan", "selesaikan", "jelaskan", "kunci", "aktifkan",
    "nonaktifkan", "kembalikan", "konfirmasi", "tindaklanjuti",
)

EYD_PASSIVE_RE = re.compile(
    r"\b(di)\s+(" + "|".join(PASSIVE_VERBS) + r")\b",
    re.IGNORECASE,
)

EYD_KBBI_SPELLING: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bsilahkan\b", re.IGNORECASE), "silakan"),
    (re.compile(r"\bterimakasih\b", re.IGNORECASE), "terima kasih"),
    (re.compile(r"\brespon\b", re.IGNORECASE), "respons"),
    (re.compile(r"\bsekedar\b", re.IGNORECASE), "sekadar"),
    (re.compile(r"\bpraktek\b", re.IGNORECASE), "praktik"),
    (re.compile(r"\banalisa\b", re.IGNORECASE), "analisis"),
    (re.compile(r"\baktifitas\b", re.IGNORECASE), "aktivitas"),
    (re.compile(r"\bresiko\b", re.IGNORECASE), "risiko"),
    (re.compile(r"\bantri\b", re.IGNORECASE), "antre"),
    (re.compile(r"\bijin\b", re.IGNORECASE), "izin"),
    (re.compile(r"\bsistim\b", re.IGNORECASE), "sistem"),
    (re.compile(r"\bnasehat\b", re.IGNORECASE), "nasihat"),
]

URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", re.IGNORECASE)
# Standalone numbers excluding Indonesian reduplication suffix "2" (e.g. bisa2, situ2).
STANDALONE_NUM_RE = re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)?(?![A-Za-z])")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")


@dataclass(frozen=True)
class SlangReplacement:
    source: str
    replacement: str
    reason: str


@dataclass(frozen=True)
class EntityAudit:
    status: str  # "PASS" | "WARN"
    source_entities: list[str]
    output_entities: list[str]
    missing_entities: list[str]
    added_entities: list[str]


@dataclass(frozen=True)
class HybridResult:
    source_text: str
    raw_candidate: str
    final_text: str
    domain_requested: str
    domain_resolved: str
    register: str
    guardrails_triggered: list[str] = field(default_factory=list)
    replacements: list[SlangReplacement] = field(default_factory=list)
    repetition_loop_fixed: bool = False
    entity_audit: EntityAudit = field(
        default_factory=lambda: EntityAudit("PASS", [], [], [], [])
    )
    formality_before: float = 0.0
    formality_after: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_LEXICON_CACHE: dict[Path, dict[str, str]] = {}


def load_slang_lexicon(path: Path = DEFAULT_LEXICON_PATH) -> dict[str, str]:
    resolved = path.resolve()
    if resolved in _LEXICON_CACHE:
        return _LEXICON_CACHE[resolved]
    if not resolved.exists():
        return {}
    data = json.loads(resolved.read_text(encoding="utf-8"))
    lexicon = {str(k).strip().lower(): str(v).strip() for k, v in data.items() if str(k).strip()}
    _LEXICON_CACHE[resolved] = lexicon
    return lexicon


def _match_case(original: str, replacement: str) -> str:
    if not original:
        return replacement
    if original.isupper() and len(original) > 1 and replacement.isalpha():
        return replacement.capitalize()
    if original[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement


def _replace_term(
    text: str,
    pattern: re.Pattern[str],
    replacement: str,
    reason: str,
    replacements: list[SlangReplacement],
) -> str:
    def _sub(match: re.Match[str]) -> str:
        matched = match.group(0)
        suffix = match.group(1) if match.lastindex and match.lastindex >= 1 and match.group(1) else ""
        adapted = _match_case(matched, replacement) + suffix
        if adapted.lower() != matched.lower():
            replacements.append(SlangReplacement(source=matched, replacement=adapted, reason=reason))
        return adapted

    return pattern.sub(_sub, text)


def detect_domain(text: str) -> str:
    """Classify input text into one of customer-service, kampus, gaming, or umum."""
    lowered = text.lower()
    tokens = set(WORD_RE.findall(lowered))

    scores: dict[str, int] = {"gaming": 0, "kampus": 0, "customer-service": 0}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        scores[domain] = len(tokens & keywords)

    # Strong phrase signals for gaming / kampus / CS.
    if re.search(r"\b(?:push\s+rank|in\s+game|min\s+\d+|main\s+game|nge-?lag)\b", lowered):
        scores["gaming"] += 3
    if re.search(r"\b(?:waiting\s+list|dosen\s+pembimbing|mata\s+kuliah|ruang\s+\d{2,4}|tugas\s+akhir)\b", lowered):
        scores["kampus"] += 3
    if re.search(r"\b(?:cek\s+dm|nomor\s+resi|no\s+resi|kode\s+promo|customer\s+service|halo\s+admin)\b", lowered):
        scores["customer-service"] += 3

    best_domain, best_score = max(scores.items(), key=lambda item: item[1])
    if best_score == 0:
        return "umum"
    return best_domain


def fix_repetition_loop(text: str) -> tuple[str, bool]:
    """Detect and collapse hallucinated repetition loops (error taxonomy E8)."""
    cleaned = text.strip()
    if not cleaned:
        return cleaned, False

    fixed = False

    # 1. Repeated sentences (e.g., "Kalau tidak ada yang baik." repeated 3+ times).
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    if len(sentences) >= 3:
        deduped: list[str] = []
        run_count = 0
        prev_norm = ""
        for sent in sentences:
            norm = re.sub(r"\s+", " ", sent.lower()).strip(" .!?")
            if norm and norm == prev_norm:
                run_count += 1
                if run_count >= 2:
                    fixed = True
                    continue
            else:
                run_count = 0
            prev_norm = norm
            deduped.append(sent)
        if fixed:
            # Also drop the second copy when a sentence looped 3+ times.
            collapsed: list[str] = []
            for sent in deduped:
                norm = re.sub(r"\s+", " ", sent.lower()).strip(" .!?")
                if collapsed and re.sub(r"\s+", " ", collapsed[-1].lower()).strip(" .!?") == norm:
                    continue
                collapsed.append(sent)
            cleaned = " ".join(collapsed)

    # 2. Repeated multi-word clauses without punctuation (3+ consecutive identical 3-8 word spans).
    loop_re = re.compile(r"\b((?:\S+\s+){2,7}\S+)(?:\s+\1){2,}\b", re.IGNORECASE)
    if loop_re.search(cleaned):
        cleaned = loop_re.sub(r"\1", cleaned)
        fixed = True

    return cleaned, fixed


def _extract_entities(text: str) -> list[str]:
    entities: list[str] = []
    for regex in (URL_RE, EMAIL_RE, STANDALONE_NUM_RE):
        for match in regex.findall(text):
            norm = match.strip().rstrip(".,!?;:")
            if norm and norm not in entities:
                entities.append(norm)
    return entities


def audit_entities(source: str, output: str) -> EntityAudit:
    """Audit preservation of protected entities (numbers, URLs, emails) for E4."""
    src_entities = _extract_entities(source)
    out_entities = _extract_entities(output)

    src_set = {e.lower() for e in src_entities}
    out_set = {e.lower() for e in out_entities}

    # Allow Indonesian spelled-out single digits (e.g., "1" -> "satu") without false alarm.
    digit_words = {
        "0": "nol", "1": "satu", "2": "dua", "3": "tiga", "4": "empat",
        "5": "lima", "6": "enam", "7": "tujuh", "8": "delapan", "9": "sembilan",
    }
    out_lower = output.lower()

    missing: list[str] = []
    for ent in src_entities:
        key = ent.lower()
        if key in out_set:
            continue
        if key in digit_words and re.search(rf"\b{digit_words[key]}\b", out_lower):
            continue
        missing.append(ent)

    added = [ent for ent in out_entities if ent.lower() not in src_set]
    status = "PASS" if not missing else "WARN"
    return EntityAudit(
        status=status,
        source_entities=src_entities,
        output_entities=out_entities,
        missing_entities=missing,
        added_entities=added,
    )


def estimate_formality_score(text: str, lexicon: dict[str, str] | None = None) -> float:
    """Estimate Indonesian formality compliance (0-100 heuristic score)."""
    stripped = text.strip()
    if not stripped:
        return 0.0

    tokens = WORD_RE.findall(stripped)
    if not tokens:
        return 0.0

    lex = lexicon if lexicon is not None else load_slang_lexicon()
    informal_vocab = set(UNIVERSAL_SLANG_RESIDUAL) | set(GAMING_GLOSSARY) | set(KAMPUS_GLOSSARY)

    # Count slang tokens using curated informal set + unambiguous lexicon entries
    # where entry != formal replacement.
    slang_hits = 0
    for tok in tokens:
        low = tok.lower()
        if low in informal_vocab:
            slang_hits += 1
        elif low in lex and lex[low].lower() != low and len(low) >= 2:
            # Exclude very common standard Indonesian words occasionally mapped in crowdsourced lexicons.
            if low not in {"ada", "ini", "itu", "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "saya", "kami", "kita", "anda", "tidak", "sudah", "belum", "bisa", "harus", "atau", "juga", "akan", "pada", "dalam", "hanya", "lagi", "masih", "saja", "lebih", "sangat", "sekali", "kalau", "karena", "tetapi", "namun", "apa", "siapa", "bagaimana", "mengapa", "kenapa", "kapan", "admin", "terima", "kasih", "mohon", "tolong"}:
                slang_hits += 1

    eyd_issues = 0
    for pat, _ in EYD_LOCATIVE_PATTERNS + EYD_KBBI_SPELLING:
        if pat.search(stripped):
            eyd_issues += 1
    if EYD_PASSIVE_RE.search(stripped):
        eyd_issues += 1

    base_ratio = max(0.0, 1.0 - (slang_hits / max(len(tokens), 1)) * 1.15)
    score = base_ratio * 90.0

    if stripped[0].isupper():
        score += 5.0
    if stripped[-1] in ".!?":
        score += 5.0

    score -= eyd_issues * 4.5
    return round(max(0.0, min(100.0, score)), 1)


def _clean_spacing_and_case(text: str) -> str:
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", text)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    if cleaned and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
    if cleaned and cleaned[-1] not in ".!?\"'":
        cleaned = cleaned + "."
    return cleaned


def apply_hybrid_guardrail(
    source_text: str,
    candidate_output: str,
    *,
    domain: str = "auto",
    register: str = "cs_natural",
    lexicon: dict[str, str] | None = None,
) -> HybridResult:
    """Apply BAKUIN's neuro-symbolic post-processing guardrail to an LLM candidate output."""
    if domain not in SUPPORTED_DOMAINS:
        raise ValueError(f"Unsupported domain: {domain}. Choose from {SUPPORTED_DOMAINS}")
    if register not in SUPPORTED_REGISTERS:
        raise ValueError(f"Unsupported register: {register}. Choose from {SUPPORTED_REGISTERS}")

    lex = lexicon if lexicon is not None else load_slang_lexicon()
    resolved_domain = detect_domain(source_text) if domain == "auto" else domain

    text = candidate_output.strip()
    replacements: list[SlangReplacement] = []
    guardrails: list[str] = []

    # 1. Repetition loop guard (E8)
    text, loop_fixed = fix_repetition_loop(text)
    if loop_fixed:
        guardrails.append("repetition_loop_guard")

    # 2. Cross-domain ambiguity & domain-shift repair (E6 + E1)
    src_lower = source_text.lower()
    if resolved_domain == "gaming":
        # Repair CS-biased LLM error: `min 1` -> `admin 1` => `kurang 1`
        min_num_match = re.search(r"\bmin\s+(\d+)\b", src_lower)
        if min_num_match:
            num = min_num_match.group(1)
            broken_admin_re = re.compile(rf"\b(?:admin|min)\s+{re.escape(num)}\b", re.IGNORECASE)
            if broken_admin_re.search(text):
                text = _replace_term(
                    text,
                    broken_admin_re,
                    f"kurang {num}",
                    "domain_disambiguation:gaming(min!=admin)",
                    replacements,
                )
                guardrails.append("domain_disambiguation")

        # Repair mis-translated "warin" -> "warisan" when source had "warin"
        if re.search(r"\bwarin\b", src_lower) and re.search(r"\bwarisan\b", text, re.IGNORECASE):
            text = _replace_term(
                text,
                re.compile(r"\bgas\s+warisan\b", re.IGNORECASE),
                "ayo ajak bertempur",
                "domain_disambiguation:gaming(warin!=warisan)",
                replacements,
            )
            text = _replace_term(
                text,
                re.compile(r"\bwarisan\b", re.IGNORECASE),
                "bertempur",
                "domain_disambiguation:gaming(warin!=warisan)",
                replacements,
            )
            if "domain_disambiguation" not in guardrails:
                guardrails.append("domain_disambiguation")

        for term in sorted(GAMING_GLOSSARY, key=len, reverse=True):
            pat = re.compile(rf"\b{re.escape(term)}(nya)?\b", re.IGNORECASE)
            if pat.search(text):
                text = _replace_term(
                    text,
                    pat,
                    GAMING_GLOSSARY[term],
                    "domain_glossary:gaming",
                    replacements,
                )
                if "domain_glossary_gaming" not in guardrails:
                    guardrails.append("domain_glossary_gaming")

    elif resolved_domain == "kampus":
        # Repair CS-biased LLM error: `dl` (deadline) -> `dulu`/`dahulu`
        if re.search(r"\bdl\b", src_lower):
            dl_pat = re.compile(r"\b(?:dl|dulu|dahulu)\b", re.IGNORECASE)
            if dl_pat.search(text):
                text = _replace_term(
                    text,
                    dl_pat,
                    "tenggat waktu",
                    "domain_disambiguation:kampus(dl=deadline)",
                    replacements,
                )
                guardrails.append("domain_disambiguation")

        for term in sorted(KAMPUS_GLOSSARY, key=len, reverse=True):
            pat = re.compile(rf"\b{re.escape(term)}(nya)?\b", re.IGNORECASE)
            if pat.search(text):
                text = _replace_term(
                    text,
                    pat,
                    KAMPUS_GLOSSARY[term],
                    "domain_glossary:kampus",
                    replacements,
                )
                if "domain_glossary_kampus" not in guardrails:
                    guardrails.append("domain_glossary_kampus")

    # 3. Residual universal slang cleanup (E1) — only unambiguous slang tokens
    for term in sorted(UNIVERSAL_SLANG_RESIDUAL, key=len, reverse=True):
        pat = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)
        if pat.search(text):
            text = _replace_term(
                text,
                pat,
                UNIVERSAL_SLANG_RESIDUAL[term],
                "residual_slang_cleanup",
                replacements,
            )
            if "residual_slang_cleanup" not in guardrails:
                guardrails.append("residual_slang_cleanup")

    # 4. Register / code-switching policy control (E5)
    if register == "puebi_ketat":
        for term in sorted(STRICT_CODESWITCH_MAP, key=len, reverse=True):
            pat = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)
            if pat.search(text):
                text = _replace_term(
                    text,
                    pat,
                    STRICT_CODESWITCH_MAP[term],
                    "register:puebi_ketat",
                    replacements,
                )
                if "strict_puebi_codeswitch" not in guardrails:
                    guardrails.append("strict_puebi_codeswitch")

    # 5. EYD V / PUEBI orthography & grammar repair (E7)
    eyd_changed = False
    for pat, repl in EYD_LOCATIVE_PATTERNS:
        if pat.search(text):
            text = _replace_term(text, pat, repl, "eyd_v:locative_di", replacements)
            eyd_changed = True

    if EYD_PASSIVE_RE.search(text):
        def _join_passive(match: re.Match[str]) -> str:
            joined = _match_case(match.group(1), "di") + match.group(2).lower()
            replacements.append(
                SlangReplacement(
                    source=match.group(0),
                    replacement=joined,
                    reason="eyd_v:passive_prefix_di",
                )
            )
            return joined

        text = EYD_PASSIVE_RE.sub(_join_passive, text)
        eyd_changed = True

    for pat, repl in EYD_KBBI_SPELLING:
        if pat.search(text):
            text = _replace_term(text, pat, repl, "eyd_v:kbbi_spelling", replacements)
            eyd_changed = True

    if eyd_changed:
        guardrails.append("eyd_v_orthography")

    text = _clean_spacing_and_case(text)

    # 6. Entity integrity audit (E4) & formality estimation
    entity_audit = audit_entities(source_text, text)
    guardrails.append("entity_audit_pass" if entity_audit.status == "PASS" else "entity_audit_warn")

    formality_before = estimate_formality_score(source_text, lex)
    formality_after = estimate_formality_score(text, lex)

    return HybridResult(
        source_text=source_text,
        raw_candidate=candidate_output,
        final_text=text,
        domain_requested=domain,
        domain_resolved=resolved_domain,
        register=register,
        guardrails_triggered=guardrails,
        replacements=replacements,
        repetition_loop_fixed=loop_fixed,
        entity_audit=entity_audit,
        formality_before=formality_before,
        formality_after=formality_after,
    )


def symbolic_normalize(
    source_text: str,
    *,
    domain: str = "auto",
    register: str = "cs_natural",
    lexicon: dict[str, str] | None = None,
) -> HybridResult:
    """Zero-GPU deterministic fallback combining MIT slang lexicon + Hybrid Guardrail.

    Always transparently labeled in the UI/API so symbolic mode is never confused
    with the fine-tuned Qwen2.5-3B QLoRA model.
    """
    lex = lexicon if lexicon is not None else load_slang_lexicon()
    resolved_domain = detect_domain(source_text) if domain == "auto" else domain

    # Apply longest-match normalization from the MIT lexicon cleanly while keeping punctuation.
    tokens = re.findall(r"\w+|[^\w\s]", source_text, flags=re.UNICODE)
    out: list[str] = []
    i = 0
    # Avoid overriding domain-sensitive keys before domain guardrail runs.
    skip_keys = {"min", "dl", "dc"} if resolved_domain in {"gaming", "kampus"} else set()
    # Build fast lookup by first token for O(n) execution.
    multi_index: dict[str, list[tuple[list[str], str]]] = {}
    for key, val in lex.items():
        if key in skip_keys:
            continue
        parts = key.split()
        if parts:
            multi_index.setdefault(parts[0], []).append((parts, val))
    for entries in multi_index.values():
        entries.sort(key=lambda item: len(item[0]), reverse=True)

    while i < len(tokens):
        low = tokens[i].lower()
        matched = False
        for parts, val in multi_index.get(low, ()):
            window = tokens[i : i + len(parts)]
            if [w.lower() for w in window] == parts:
                out.append(_match_case(window[0], val))
                i += len(parts)
                matched = True
                break
        if not matched:
            out.append(tokens[i])
            i += 1

    # Rejoin tokens cleanly without stray spaces before punctuation.
    joined = re.sub(r"\s+([,.;:!?)])", r"\1", " ".join(out))
    joined = re.sub(r"([(])\s+", r"\1", joined)

    # Handle CS `min` -> `admin` when in customer-service domain.
    if resolved_domain == "customer-service":
        joined = re.sub(r"\bmin\b", "admin", joined, flags=re.IGNORECASE)

    return apply_hybrid_guardrail(
        source_text,
        joined,
        domain=resolved_domain,
        register=register,
        lexicon=lex,
    )
