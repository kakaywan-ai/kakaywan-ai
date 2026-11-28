"""Lay data/processed.txt out as topic cards with labelled sections.

Run:  python -m kordi.organize

Writes data/processed_organized.txt:

    Open burning
    ## Description
    * [Environment Code, Article 4, Section 5] Open burning means ...
    ## Rules and Prohibited Acts
    * [Environment Code, Article 28, Section 201] ...

Nothing is removed, merged or reworded: every entry of processed.txt is kept exactly,
only grouped under its topic and a section heading. Copy the result over
data/processed.txt (keep the old one as a backup) and run  python -m kordi.build_kb.
"""
from __future__ import annotations

import sys
from pathlib import Path

from . import build_kb
from .categories import ORDER

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed_organized.txt"


def organize(raw: str) -> str:
    kb = build_kb.build(raw)
    blocks = []
    for topic in sorted(kb["topics"], key=str.casefold):
        entries = kb["topics"][topic]
        parts = [topic]
        for label in ORDER:
            group = [e for e in entries if e["category"] == label]
            if group:
                parts.append(f"## {label}")
                parts += [build_kb.exact_lines(e) for e in sorted(group, key=lambda x: x["line"])]
        blocks.append("\n".join(parts))
    return "\n\n".join(blocks) + "\n"


def main() -> None:
    if not build_kb.SOURCE.is_file():
        sys.exit(f"Missing {build_kb.SOURCE}")
    raw = build_kb.read_source()
    out = organize(raw)
    before, after = build_kb.build(raw), build_kb.build(out)
    key = lambda kb: sorted((e["source"], e["text"]) for es in kb["topics"].values() for e in es)
    assert key(before) == key(after), "an entry was lost or changed"
    build_kb.verify(after, out)
    OUT.write_text(out, encoding="utf-8")
    print(f"Wrote {OUT.name}: {after['meta']['topics']} topics, {after['meta']['entries']} entries "
          f"(same entries as processed.txt, now grouped into sections).")


if __name__ == "__main__":
    main()
