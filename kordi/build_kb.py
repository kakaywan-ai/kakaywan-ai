"""Build the knowledge dictionary from either processed data file.

Run:  python -m kordi.build_kb

processed.txt is already organized as a dictionary. Each block is:

    Topic heading                                  <- the dictionary key
    * [Document, Section] entry text ...           <- one entry
      indented continuation line of the same entry
    * [Document, Section] next entry ...

Blocks are separated by a blank line. A heading that ends with "(continued)" is
the same topic as the heading without it, so its entries are merged under one key.

data/knowledge_base.json has the shape:

    topics -> topic -> [ {id, line, source, document, topic_line, text}, ... ]

`text` is copied character-for-character from the selected source file, and `line`
is the line of the "* [source]" marker, so any answer can be looked up exactly.
Nothing is generated, summarized or reworded.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

from .categories import OVERVIEW, categorize

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SOURCE_NAMES = ("processed.txt", "processed_organized.txt")


def resolve_source(data_dir: Path = DATA_DIR) -> Path:
    """Prefer processed.txt, falling back to its organized equivalent."""
    for name in SOURCE_NAMES:
        candidate = data_dir / name
        if candidate.is_file():
            return candidate
    return data_dir / SOURCE_NAMES[0]


SOURCE = resolve_source()
OUTPUT = ROOT / "data" / "knowledge_base.json"

ENTRY = re.compile(r"^\* \[([^\]]+)\] (.*)$")
CONTINUED = re.compile(r"\s*\(continued\)\s*$", re.IGNORECASE)

DOCUMENT_TITLES = {
    "LCCAP": "Baguio City Local Climate Change Action Plan (LCCAP) 2021-2030",
    "Environment Code": "Environment Code of the City of Baguio (Ordinance No. 18, s. 2016)",
    "Vegetative Report": "Vegetative Report (DENR-CAR and CEPMO tree inventory)",
}


def read_source(path: Path = SOURCE) -> str:
    """Return the processed text with Windows line endings normalised to \\n."""
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def document_of(source: str) -> str:
    short = source.split(",")[0].strip()
    return DOCUMENT_TITLES.get(short, short)


def split_blocks(raw: str):
    """Yield (first_line_number, [lines]) for each blank-line separated block."""
    block, start = [], 0
    for number, line in enumerate(raw.split("\n"), 1):
        if not line.strip():
            if block:
                yield start, block
                block = []
            continue
        if not block:
            start = number
        block.append(line)
    if block:
        yield start, block


def topic_key(heading: str) -> str:
    return CONTINUED.sub("", heading.strip()).strip() or heading.strip()


def build(raw: str, source_file: str = "data/processed.txt") -> dict:
    topics: dict[str, list] = {}
    count = 0
    per_document: dict[str, int] = {}
    problems = []
    for start, lines in split_blocks(raw):
        heading = lines[0]
        if ENTRY.match(heading):
            problems.append(f"line {start}: block has no heading before its first entry")
            continue
        topic = topic_key(heading)
        current = None
        label = None                       # a "## Section" line files the entries below it
        for offset, line in enumerate(lines[1:], 1):
            m = ENTRY.match(line)
            if line.startswith("## "):
                label, current = line[3:].strip(), None
            elif m:
                count += 1
                source, text = m.group(1), m.group(2)
                current = {
                    "id": f"E-{count:04d}",
                    "line": start + offset,
                    "source": source,
                    "document": document_of(source),
                    "topic_line": start,
                    "text": text,
                    "category": label,
                }
                topics.setdefault(topic, []).append(current)
                per_document[source.split(",")[0].strip()] = per_document.get(source.split(",")[0].strip(), 0) + 1
            elif current is not None and line[:1].isspace():
                current["text"] += "\n" + line          # continuation line, kept exactly
            else:
                problems.append(f"line {start + offset}: line is not an entry or an indented continuation")
    for entries in topics.values():
        for e in entries:
            e["category"] = e["category"] or categorize(e["text"], e["source"])
    return {
        "meta": {
            "source_file": source_file,
            "source_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
            "topics": len(topics),
            "entries": count,
            "entries_per_document": per_document,
            "problems": problems,
        },
        "topics": topics,
    }


def exact_lines(entry: dict) -> str:
    """The entry exactly as it is written in the selected source (marker included)."""
    first, _, rest = entry["text"].partition("\n")
    out = f"* [{entry['source']}] {first}"
    return out + ("\n" + rest if rest else "")


def verify(kb: dict, raw: str) -> int:
    """Check that every entry is an exact copy of the source at its stored line."""
    lines = raw.split("\n")
    checked = 0
    for topic, entries in kb["topics"].items():
        for e in entries:
            n = e["text"].count("\n") + 1
            span = "\n".join(lines[e["line"] - 1:e["line"] - 1 + n])
            if span != exact_lines(e):
                raise AssertionError(f"{e['id']} does not match source line {e['line']}")
            if topic_key(lines[e["topic_line"] - 1]) != topic:
                raise AssertionError(f"{e['id']} heading does not match source line {e['topic_line']}")
            checked += 1
    return checked


def main() -> None:
    source = resolve_source()
    if not source.is_file():
        sys.exit(f"Missing {source}. Put processed.txt or processed_organized.txt there first.")
    raw = read_source(source)
    source_name = source.relative_to(ROOT).as_posix()
    kb = build(raw, source_file=source_name)
    if kb["meta"]["problems"]:
        print("Warning: some lines did not fit the dictionary format:")
        for p in kb["meta"]["problems"][:10]:
            print("  ", p)
    checked = verify(kb, raw)
    OUTPUT.write_text(json.dumps(kb, ensure_ascii=False, indent=1), encoding="utf-8")
    meta = kb["meta"]
    print(f"Built {OUTPUT.name} from {source.name}: {meta['topics']} topics, {meta['entries']} entries "
          f"({', '.join(f'{k}: {v}' for k, v in meta['entries_per_document'].items())}); "
          f"{checked} entries verified as exact copies of {source.name}.")


if __name__ == "__main__":
    main()
