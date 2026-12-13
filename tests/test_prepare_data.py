from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.prepare_data import (
    CleanPair,
    RawPair,
    _build_trigram_index,
    _is_near_duplicate_against,
    build_processed_splits,
    collapse_consecutive_stif_numbers,
    detokenize_punctuation,
    filter_and_deduplicate,
    has_consistent_numbers,
    has_raw_pii,
    has_tracking_or_order_code,
    is_predominantly_english,
    normalize_for_compare,
    sanitize_stif_pair,
    write_stats_report,
)


PROCESSED_DIR = ROOT / "data" / "processed"


def test_collapse_and_sanitize_stif_consecutive_numbers() -> None:
    raw_in = "min , paket xxxnumberxxx xxxnumberxxx gb yg xxxnumberxxx xxxnumberxxx k knp hilang xxxuserxxx cc"
    raw_out = "admin , paket xxxnumberxxx gb yang xxxnumberxxx ribu mengapa hilang xxxuserxxx cc ?"
    assert collapse_consecutive_stif_numbers(raw_in).count("xxxnumberxxx") == 2

    sanitized = sanitize_stif_pair(raw_in, raw_out)
    assert sanitized is not None
    clean_in, clean_out = sanitized
    assert "3 3" not in clean_in
    assert "3 3" not in clean_out
    assert "xxx" not in clean_in.lower()
    assert "xxx" not in clean_out.lower()
    assert has_consistent_numbers(clean_in, clean_out)


def test_sanitize_stif_drops_contact_placeholders_and_handles_empty() -> None:
    assert sanitize_stif_pair("hubungi xxxemailxxx segera", "Hubungi xxxemailxxx segera.") is None
    assert sanitize_stif_pair("nomor hp xxxphonexxx", "Nomor telepon xxxphonexxx.") is None
    assert sanitize_stif_pair("", "") == ("", "")


@pytest.mark.parametrize(
    "sample",
    [
        "eg713315489kr tp belum msk indo kak",
        "update transaksi bl1913selqlqinv barang sudah di pick up",
        "min info resi id191432841909e dong",
        "resi socad11806063319 belum sampai",
        "nomor pelaporan mandiri c190909991030424630",
        "nomor resi tbs000020314169 tidak ditemukan",
        "trouble ticket id ttb000003452245 mohon dibantu",
        "no . pesanan " + " ".join(["xxxnumberxxx"] * 11) + " apg9 belum sampai",
        "tolong cek nomor + xxxnumberxxx xxxnumberxxx - xxxnumberxxx - xxxnumberxxx",
        "no order adr - xxxnumberxxx - xxxnumberxxx - xxxnumberxxx",
        "komplain inv / xxxnumberxxx / xix / vii / xxxnumberxxx mohon dibantu",
        "ivr / xxxnumberxxx / xix / vii / xxxnumberxxx cek dong",
        "sm20 . xxxnumberxxx sukses . sn / ref : xxxnumberxxx . saldo xxxnumberxxx",
        "+ xxxnumberxxx xxxnumberxxx xxxnumberxxx xx apakah benar anda providernya ?",
    ],
)
def test_has_tracking_or_order_code_positive(sample: str) -> None:
    assert has_tracking_or_order_code(sample)


@pytest.mark.parametrize(
    "sample",
    [
        "kode emoney25 bisa digunakan 3 x selama periode promo",
        "paket sensa51 flash sale kuotanya berkurang 3 gb",
        "aplikasi myim3 tidak bisa dibuka dari pagi",
        "mau order dari siang tadi ga bisa2 padahal jaringan normal",
        "konsumen2nya pada komplain karena tiba2 error",
    ],
)
def test_has_tracking_or_order_code_negative(sample: str) -> None:
    assert not has_tracking_or_order_code(sample)


def test_has_consistent_numbers_allows_reduplication_and_rejects_mismatches() -> None:
    # Valid reduplication shorthand "2" and matching numeric entities.
    assert has_consistent_numbers(
        "mau order dari siang tadi ga bisa2",
        "Ingin memesan sejak siang tadi tidak bisa-bisa.",
    )
    assert has_consistent_numbers(
        "paket 3 gb harga Rp50.000 berlaku sampai 12 Mei jam 09.00 diskon 10%",
        "Paket 3 gb harga Rp50.000 berlaku sampai 12 Mei pukul 09.00 diskon 10%.",
    )

    # Numeric inconsistencies must be rejected.
    assert not has_consistent_numbers(
        "udah 3 x top up ga masuk2",
        "Sudah dua kali isi ulang tidak masuk-masuk.",
    )
    assert not has_consistent_numbers("belanja rp. 3 gratis ongkir", "Belanja rp0 gratis ongkos kirim.")
    assert not has_consistent_numbers("paket 3 gb rp. 3?", "Paket 3 gb rp80. 3?")
    assert not has_consistent_numbers("sinyal di lt15 bagus", "Sinyal di lantai 3 bagus.")
    assert not has_consistent_numbers("sejak jam 3 tadi", "Sejak jam 09.00 tadi.")
    assert not has_consistent_numbers("paket 3 3 gb hilang", "Paket 3 3 gb hilang.")


def test_pipeline_excludes_parallel_preserves_test_priority_and_blocks_leakage(tmp_path: Path) -> None:
    raw_pairs = [
        RawPair(
            source="stif",
            license="MIT",
            domain="customer-service",
            orig_split="train",
            raw_input="min paket xxxnumberxxx xxxnumberxxx gb ga bisa2 dipakai hari ini",
            raw_output="admin , paket xxxnumberxxx gb tidak bisa - bisa dipakai hari ini .",
        ),
        RawPair(
            source="stif",
            license="MIT",
            domain="customer-service",
            orig_split="train",
            raw_input="tolong cek paket ku yg blm nyampe dari kemarin",
            raw_output="tolong periksa paket saya yang belum sampai sejak kemarin .",
        ),
        RawPair(
            source="stif",
            license="MIT",
            domain="customer-service",
            orig_split="test",
            raw_input="tolong cek paket ku yg blm nyampe dari kemarin",
            raw_output="tolong periksa paket saya yang belum sampai sejak kemarin .",
        ),
        RawPair(
            source="stif",
            license="MIT",
            domain="customer-service",
            orig_split="dev",
            raw_input="kenapa jaringan dr pagi lemot bgt min",
            raw_output="mengapa jaringan sejak pagi sangat lambat admin ?",
        ),
        RawPair(
            source="parallel-corpus",
            license="research-only",
            domain="media-sosial",
            orig_split="unsplit",
            raw_input="gw gak ngerti kenapa jaringan hari ini lemot banget",
            raw_output="saya tidak mengerti mengapa jaringan hari ini sangat lambat .",
        ),
    ]

    clean_pairs, reasons = filter_and_deduplicate(raw_pairs)
    assert reasons["stif"]["drop_exact_duplicate"] == 1
    # Test pair must win over identical train pair.
    assert any(p.orig_split == "test" for p in clean_pairs if p.source == "stif")

    processed_dir = tmp_path / "processed"
    processed_dir.mkdir()
    ood_record = {
        "id": "ood-0001",
        "input": "ayo mabar skrng masih kurang satu pemain",
        "output": "Ayo bermain bersama sekarang, masih kurang satu pemain.",
        "domain": "gaming",
        "source": "manual-ood-a1",
        "license": "MIT",
        "split": "test_ood",
    }
    (processed_dir / "test_ood.jsonl").write_text(
        json.dumps(ood_record, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    summary = build_processed_splits(clean_pairs, processed_dir)
    assert summary["parallel_selected"] == 0
    assert summary["splits"]["train"]["count"] == 1
    assert summary["splits"]["valid"]["count"] == 1
    assert summary["splits"]["test_indomain"]["count"] == 1
    assert summary["splits"]["test_ood"]["count"] == 1

    for split_name in ("train", "valid", "test_indomain"):
        lines = (processed_dir / f"{split_name}.jsonl").read_text(encoding="utf-8").splitlines()
        for line in lines:
            rec = json.loads(line)
            assert rec["license"] == "MIT"
            assert rec["source"] == "stif"


def test_build_processed_splits_rejects_non_mit_ood(tmp_path: Path) -> None:
    processed_dir = tmp_path / "processed"
    processed_dir.mkdir()
    bad_ood = {
        "id": "ood-bad",
        "input": "tes kalimat informal satu dua tiga",
        "output": "Tes kalimat baku satu dua tiga.",
        "domain": "gaming",
        "source": "manual",
        "license": "research-only",
        "split": "test_ood",
    }
    (processed_dir / "test_ood.jsonl").write_text(json.dumps(bad_ood) + "\n", encoding="utf-8")

    sample_clean = [
        CleanPair(
            source="stif",
            license="MIT",
            domain="customer-service",
            orig_split="train",
            raw_input="min paket ga bisa2",
            raw_output="admin paket tidak bisa-bisa",
            input="min paket ga bisa2",
            output="Admin, paket tidak bisa-bisa.",
        )
    ]
    with pytest.raises(ValueError, match="Non-MIT"):
        build_processed_splits(sample_clean, processed_dir)


def test_sanitize_mention_punctuation_leading_dot_and_invisible_unicode() -> None:
    sanitized = sanitize_stif_pair(
        ". min paket ga bisa2 \u200d \ufe0f",
        "halo , xxxuserxxx . mengapa tidak bisa - bisa , xxxuserxxx ?",
    )
    assert sanitized is not None
    clean_in, clean_out = sanitized
    assert clean_in == "min paket ga bisa2"
    assert clean_out == "Halo. Mengapa tidak bisa-bisa?"
    assert detokenize_punctuation("\u2066 \u2069 kok gak bisa") == "kok gak bisa"
    assert detokenize_punctuation("... kok gak bisa") == "... kok gak bisa"


def test_has_raw_pii_rejects_residential_rt_rw_addresses() -> None:
    assert has_raw_pii("xxxnumberxxx tr / rw xxxnumberxxx / xxxnumberxxx kec . kebonpedes")
    assert has_raw_pii("alamat saepul hidayat 3 kp coblong talang rt 3 / 3 desa sukakarya kec mega mendung")
    assert not has_raw_pii("sinyal di daerah kab bandung hilang sejak pagi")


def test_is_predominantly_english_filters_pure_english_and_keeps_indonesian_loanwords() -> None:
    assert is_predominantly_english(
        "kiwi students-check out this seriously cool opportunity! work for one of indonesia leading tech companies"
    )
    assert is_predominantly_english("dear, please check my dm.")
    assert not is_predominantly_english(
        "selamat pagi, min! you have no internet connection. please check your connection and try again"
    )
    assert not is_predominantly_english("mohon follow up tiket refund saya min")


def test_build_processed_splits_preserves_valid_over_train_priority(tmp_path: Path) -> None:
    processed_dir = tmp_path / "processed"
    processed_dir.mkdir()
    dup_train = CleanPair(
        source="stif",
        license="MIT",
        domain="customer-service",
        orig_split="train",
        raw_input="min paket kuota belum masuk sejak pagi",
        raw_output="admin paket kuota belum masuk sejak pagi",
        input="min paket kuota belum masuk sejak pagi",
        output="Admin, paket kuota belum masuk sejak pagi.",
    )
    dup_dev = CleanPair(
        source="stif",
        license="MIT",
        domain="customer-service",
        orig_split="dev",
        raw_input="min paket kuota belum masuk sejak pagi",
        raw_output="admin paket kuota belum masuk sejak pagi",
        input="min paket kuota belum masuk sejak pagi",
        output="Admin, paket kuota belum masuk sejak pagi.",
    )
    summary = build_processed_splits([dup_train, dup_dev], processed_dir)
    assert summary["splits"]["valid"]["count"] == 1
    assert summary["splits"]["train"]["count"] == 0
    assert summary["leakage_removed"] == 1


def test_empty_input_pipeline_safe(tmp_path: Path) -> None:
    clean_pairs, reasons = filter_and_deduplicate([])
    assert clean_pairs == []
    stats_out = tmp_path / "stats.md"
    write_stats_report(clean_pairs, reasons, {"merged_unique": 0}, stats_out)
    assert stats_out.exists()


def _load_processed_splits() -> dict[str, list[dict]]:
    splits: dict[str, list[dict]] = {}
    for name in ("train", "valid", "test_indomain", "test_ood"):
        path = PROCESSED_DIR / f"{name}.jsonl"
        assert path.exists(), f"Missing split file: {path}"
        raw_bytes = path.read_bytes()
        assert b"\r\n" not in raw_bytes, f"CRLF line endings found in {path.name}"
        raw_lines = raw_bytes.decode("utf-8").splitlines()
        assert all(line.strip() for line in raw_lines), f"Blank line found in {path.name}"
        splits[name] = [json.loads(line) for line in raw_lines]
    return splits


def test_processed_dataset_v1_1_mit_clean_invariants() -> None:
    splits = _load_processed_splits()
    all_records = [rec for recs in splits.values() for rec in recs]

    # 100% MIT and 0 parallel-corpus rows across all 4 splits.
    assert all(rec["license"] == "MIT" for rec in all_records)
    assert all(rec["source"] != "parallel-corpus" for rec in all_records)

    # Unique IDs across all splits.
    ids = [rec["id"] for rec in all_records]
    assert len(ids) == len(set(ids))

    # OOD split strictly 100 curated pairs (50 gaming + 50 kampus) and isolated from train/valid/test_indomain.
    assert len(splits["test_ood"]) == 100
    assert sum(1 for r in splits["test_ood"] if r["domain"] == "gaming") == 50
    assert sum(1 for r in splits["test_ood"] if r["domain"] == "kampus") == 50
    for rec in splits["test_ood"]:
        assert not has_raw_pii(rec["input"]) and not has_raw_pii(rec["output"])
        assert not has_tracking_or_order_code(rec["input"]) and not has_tracking_or_order_code(rec["output"])
    for name in ("train", "valid", "test_indomain"):
        assert len(splits[name]) > 0
        assert all(r["domain"] not in {"gaming", "kampus"} for r in splits[name])

    # Zero tracking/resi codes, zero consecutive "3 3", zero number mismatches, zero PII/xxx/punctuation artifacts.
    for name in ("train", "valid", "test_indomain"):
        for rec in splits[name]:
            inp, out = rec["input"], rec["output"]
            joined = f"{inp} {out}"
            assert not has_tracking_or_order_code(inp), f"Tracking code in {name}:{rec['id']}"
            assert not has_tracking_or_order_code(out), f"Tracking code in {name}:{rec['id']}"
            assert not re.search(r"\b3(?:\s+3)+\b", joined), f"Repeated 3 in {name}:{rec['id']}"
            assert has_consistent_numbers(inp, out), f"Number mismatch in {name}:{rec['id']}"
            assert not has_raw_pii(inp) and not has_raw_pii(out), f"PII in {name}:{rec['id']}"
            assert "xxx" not in joined.lower(), f"Residual placeholder in {name}:{rec['id']}"
            assert not re.search(r",\s*[.!?]", joined), f"Comma-punct artifact in {name}:{rec['id']}"
            assert not re.match(r"^\.(?!\.)", inp), f"Leading dot in {name}:{rec['id']}"
            assert not any(unicodedata.category(ch) == "Cf" for ch in joined), f"Format char in {name}:{rec['id']}"
            assert not is_predominantly_english(inp), f"Predominantly English input in {name}:{rec['id']}"
            assert normalize_for_compare(inp) != normalize_for_compare(out), f"Identical in {name}:{rec['id']}"


def test_processed_dataset_zero_cross_split_leakage() -> None:
    splits = _load_processed_splits()
    split_names = list(splits.keys())

    for i in range(len(split_names)):
        for j in range(i + 1, len(split_names)):
            s1, s2 = split_names[i], split_names[j]
            keys_1 = {normalize_for_compare(r["input"]) for r in splits[s1]}
            keys_2 = {normalize_for_compare(r["input"]) for r in splits[s2]}
            assert not (keys_1 & keys_2), f"Exact leakage between {s1} and {s2}"

            idx2, tgs2, lens2 = _build_trigram_index([r["input"] for r in splits[s2]])
            for rec in splits[s1]:
                assert not _is_near_duplicate_against(
                    rec["input"], idx2, tgs2, lens2, threshold=0.90
                ), f"Near-duplicate leakage between {s1}:{rec['id']} and {s2}"
