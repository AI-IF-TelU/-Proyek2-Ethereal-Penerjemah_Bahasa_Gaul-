"""Dictionary baseline for informal -> formal normalization.

Reads a TSV (informal<TAB>formal) or JSON object ({"informal": "formal"}).
This is a deterministic baseline, not the main model.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def load_lexicon(path: Path) -> dict[str, str]:
    if not path.exists():
        raise FileNotFoundError(path)

    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON lexicon must be an object")
        return {str(k).lower(): str(v) for k, v in data.items()}

    mapping: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) >= 2:
            mapping[parts[0].strip().lower()] = parts[1].strip()
    return mapping


def normalize_text(text: str, lexicon: dict[str, str]) -> str:
    tokens = TOKEN_RE.findall(text)
    out: list[str] = []
    i = 0
    # Longest-match first for multi-word entries.
    keys = sorted(lexicon, key=lambda k: len(k.split()), reverse=True)
    while i < len(tokens):
        matched = False
        for key in keys:
            parts = key.split()
            if not parts:
                continue
            window = tokens[i : i + len(parts)]
            if [w.lower() for w in window] == parts:
                out.append(lexicon[key])
                i += len(parts)
                matched = True
                break
        if not matched:
            out.append(tokens[i])
            i += 1
    return " ".join(out)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lexicon", type=Path, required=True)
    parser.add_argument("--text", type=str, default=None)
    parser.add_argument("--input", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    lexicon = load_lexicon(args.lexicon)

    if args.text:
        print(normalize_text(args.text, lexicon))
        return 0

    if args.input:
        lines = args.input.read_text(encoding="utf-8").splitlines()
        results = [normalize_text(line, lexicon) for line in lines]
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text("\n".join(results) + "\n", encoding="utf-8")
        else:
            print("\n".join(results))
        return 0

    print("Berikan --text atau --input. Lihat --help.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
