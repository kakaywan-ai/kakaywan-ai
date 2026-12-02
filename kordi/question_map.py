"""Build explicit, source-linked question mappings for Kordi.

Questions are fixed retrieval templates, not dictionary answers. Trigger terms are
derived from the topic headings and the exact text already present in the knowledge
base. No language model or paraphrasing is used.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from . import build_kb
from .categories import (
    DESCRIPTION, RULES, PENALTIES, DUTIES, PROGRAMS, HAZARDS, DATA, OVERVIEW,
)
from .search import STOPWORDS

QUESTION_TEMPLATES = {
    DESCRIPTION: "What is {topic}?",
    RULES: "What rules or restrictions apply to {topic}?",
    PENALTIES: "What penalties or fees are associated with {topic}?",
    DUTIES: "Who is responsible for {topic}, and what are their duties?",
    PROGRAMS: "What programs, projects, or plans address {topic}?",
    HAZARDS: "What hazards or risks are associated with {topic}?",
    DATA: "What data, figures, or statistics are provided about {topic}?",
    OVERVIEW: "What information do the sources provide about {topic}?",
}

INTENT_TRIGGERS = {
    DESCRIPTION: ["what is", "what are", "meaning", "definition", "defined", "refers to"],
    RULES: ["allowed", "permitted", "prohibited", "illegal", "rules", "requirements", "must", "shall not"],
    PENALTIES: ["penalty", "fine", "fees", "charges", "pesos", "sanction", "imprisonment"],
    DUTIES: ["who is responsible", "in charge", "office", "duties", "functions", "authority", "mandate"],
    PROGRAMS: ["program", "project", "initiative", "plan", "activity", "strategy", "implementation"],
    HAZARDS: ["hazard", "risk", "vulnerability", "flood", "landslide", "typhoon", "drought"],
    DATA: ["data", "table", "figure", "statistics", "how many", "how much", "percentage", "total", "amount"],
    OVERVIEW: ["about", "information", "details", "explain", "describe", "overview"],
}

# Deliberately modest: these are retrieval cues, not an exhaustive vocabulary.
MAX_SOURCE_KEYWORDS = 12


def _terms(text: str) -> list[str]:
    """Return source/topic terms without adding synonyms or generated concepts."""
    out = []
    for word in re.findall(r"[A-Za-z][A-Za-z0-9'-]*", text.lower()):
        word = word.strip("'-")
        if len(word) >= 3 and word not in STOPWORDS and word not in out:
            out.append(word)
    return out


def _source_keywords(entries: list[dict], topic: str) -> list[str]:
    counts: Counter[str] = Counter()
    for entry in entries:
        counts.update(_terms(entry["text"]))
    topic_terms = _terms(topic)
    # Topic terms always lead; remaining terms are selected by corpus frequency.
    ranked = sorted(
        (term for term in counts if term not in topic_terms),
        key=lambda term: (-counts[term], term),
    )
    return (topic_terms + ranked)[:MAX_SOURCE_KEYWORDS]


def build_question_map(kb: dict) -> dict:
    """Create one explicit possible-question mapping for each populated topic/category."""
    questions = []
    for topic in sorted(kb["topics"], key=str.casefold):
        entries = kb["topics"][topic]
        categories = sorted({entry["category"] for entry in entries})
        for category in categories:
            selected = [entry for entry in entries if entry["category"] == category]
            template = QUESTION_TEMPLATES.get(category, QUESTION_TEMPLATES[OVERVIEW])
            question = template.format(topic=topic)
            question_id = "Q-" + hashlib.sha1(
                f"{topic}\0{category}".encode("utf-8")
            ).hexdigest()[:10].upper()
            topic_terms = _terms(topic)
            targets = [
                {
                    "entry_id": entry["id"],
                    "document": entry["document"],
                    "source_reference": entry["source"],
                    "source_line": entry["line"],
                    "category": entry["category"],
                }
                for entry in selected
            ]
            questions.append({
                "question_id": question_id,
                "topic": topic,
                "category": category,
                "possible_question": question,
                "trigger_words": list(dict.fromkeys(
                    INTENT_TRIGGERS.get(category, []) + topic_terms
                )),
                "keywords": _source_keywords(selected, topic),
                "target_entry_ids": [entry["id"] for entry in selected],
                "targets": targets,
            })
    return {
        "meta": {
            "schema_version": 1,
            "source_file": kb["meta"]["source_file"],
            "source_sha256": kb["meta"]["source_sha256"],
            "topic_count": kb["meta"]["topics"],
            "entry_count": kb["meta"]["entries"],
            "question_mapping_count": len(questions),
            "generation": "deterministic templates and source-text term extraction; no LLM",
        },
        "questions": questions,
    }


def verify_question_map(question_map: dict, kb: dict) -> int:
    """Check every target ID and source locator against the built dictionary."""
    by_id = {
        entry["id"]: (topic, entry)
        for topic, entries in kb["topics"].items()
        for entry in entries
    }
    checked = 0
    seen = set()
    for mapping in question_map["questions"]:
        key = (mapping["topic"], mapping["category"])
        if key in seen:
            raise AssertionError(f"duplicate mapping for {key}")
        seen.add(key)
        if not mapping["target_entry_ids"]:
            raise AssertionError(f"{mapping['question_id']} has no target entries")
        for target in mapping["targets"]:
            entry_id = target["entry_id"]
            if entry_id not in by_id:
                raise AssertionError(f"unknown target entry: {entry_id}")
            topic, entry = by_id[entry_id]
            if topic != mapping["topic"] or entry["category"] != mapping["category"]:
                raise AssertionError(f"target mismatch for {entry_id}")
            if (target["document"] != entry["document"]
                    or target["source_reference"] != entry["source"]
                    or target["source_line"] != entry["line"]):
                raise AssertionError(f"source reference mismatch for {entry_id}")
            checked += 1
    return checked


def main() -> None:
    source = build_kb.resolve_source()
    raw = build_kb.read_source(source)
    kb = build_kb.build(raw, source_file=source.relative_to(build_kb.ROOT).as_posix())
    build_kb.verify(kb, raw)
    result = build_question_map(kb)
    checked = verify_question_map(result, kb)
    out = build_kb.DATA_DIR / "question_map.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Wrote {out.name}: {result['meta']['question_mapping_count']} mappings, "
        f"{checked} source-linked targets verified."
    )


if __name__ == "__main__":
    main()
