# Kordi Foundational Dictionary Improvement — Implementation Report

**Assigned to:** Theo U. Acosta  
**Deadline:** 3 December 2026  
**Work completed:** 2 December 2026

## Objective

Improve the existing foundational dictionary and knowledge base while preserving approved source text and ensuring that every question mapping can be traced to its supporting passage.

## Audit findings

The repository already contained:
- A dictionary builder (`kordi/build_kb.py`) that copies source passages without rewriting them.
- Eight rule-based categories (`kordi/categories.py`).
- A topic organizer (`kordi/organize.py`).
- BM25 keyword retrieval, stemming, and a small synonym dictionary (`kordi/search.py`).
- A chatbot that retrieves exact dictionary entries and records source locators (`kordi/chatbot.py`, `kordi/web.py`).

Baseline test suite: **52 tests passed** before changes.

## Implemented changes

1. Added `kordi/question_map.py`, a deterministic generator for possible questions, trigger phrases, source-derived keywords, and passage targets.
2. Generated `data/question_map.json`: **1193 mappings** across **676 topics**.
3. Generated `data/knowledge_base.json`: **4192 entries**, with existing text, document title, source locator, category, and original source line.
4. Generated `data/processed_organized.txt`: topic cards grouped under the eight existing category labels. The organizer verified that all passages were preserved exactly.
5. Generated `data/topic_coverage.csv` to show which categories are represented under each topic.
6. Added `data/QUESTION_MAPPING.md` describing the schema, build process, and a live mapping example.
7. Added `data/KNOWLEDGE_GAPS.md` documenting known missing or conflicting source material.
8. Updated `data/SOURCES.md` to record the user's confirmation that S02–S04 are approved for internal project use. Public redistribution remains pending; S01 remains pending.
9. Added automated tests for mapping completeness, unique IDs, nonempty trigger/keyword fields, and source-locator integrity.

## Verification

- Source dictionary entries: **4,192**
- Topics: **676**
- Entries by source: LCCAP **2,664**; Environment Code **1,459**; Vegetative Report **69**
- Populated topic/category mappings: **1,193**
- Mapping targets checked against dictionary IDs and source locators: **4,192**
- Exact source-text verification: **4,192 / 4,192**
- Final automated test suite: **57 tests passed**

The question mapping is a retrieval aid. It does not generate answers or replace the approved source passages. Kordi must answer from the mapped original passage(s); unsupported questions remain unanswered.

## Remaining source issues

- S01 (CEPMO main reference) remains pending and is not in the processed corpus.
- S02 official URL still requires verification.
- S03 rainfall baseline discrepancy remains unresolved (1,734.6 mm in digest versus “1734. 9” in source text).
- S04 Section 2.2 is missing.
- S04 has an unresolved African Tulip / Calliandra classification conflict.
- Public redistribution permission remains pending for S02–S04.

See `data/KNOWLEDGE_GAPS.md` for the required follow-up actions.
