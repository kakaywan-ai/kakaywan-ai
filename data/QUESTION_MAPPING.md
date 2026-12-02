# Kordi Question Mapping and Dictionary Structure

## Purpose

`question_map.json` is an explicit retrieval index over the existing foundational dictionary. It does not create answer text. Every mapping points to one or more existing dictionary entry IDs, and each target carries the document title, source locator, and line number.

## Current structure

- **Topic**: the existing heading in `processed.txt`.
- **Category**: one of the eight existing category labels.
- **Dictionary entry**: the original passage, stored verbatim in `knowledge_base.json`.
- **Possible question**: a fixed question template filled with the existing topic heading.
- **Trigger words**: category-intent phrases plus terms extracted from the topic heading.
- **Keywords**: topic terms plus frequent terms extracted from the original passage text.
- **Target entries**: IDs of the exact passages that can support the question.
- **Source reference**: document title, original `[Document, Section]` locator, and line number in `processed.txt`.

## Build

From the repository root:

```bash
python -m kordi.build_kb
python -m kordi.question_map
python -m kordi.organize
```

`build_kb` verifies the entry text against the source file. `question_map` verifies every target ID and source locator against the built dictionary. `organize` writes `processed_organized.txt` and checks that all entries remain unchanged.

## Mapping rules

The generator creates one mapping for each populated topic/category pair. It uses fixed templates and deterministic term extraction; it does not call an LLM, infer new facts, or paraphrase source passages. The mapping is a search aid, not an authoritative answer. Kordi must return the referenced passage(s), not the generated question or keyword list.

The question map currently contains **1,193 mappings** across **676 topics** and **4,192 source entries**. Every mapping target was checked against the dictionary.

## Example mapping

The following is a structural example only. The live `question_map.json` contains the exact topic, passage IDs, and source references:

```json
{
  "possible_question": "What is Adaptation?",
  "category": "Description",
  "trigger_words": ["what is", "meaning", "definition", "adaptation"],
  "target_entry_ids": ["..."],
  "targets": [
    {
      "document": "Baguio City Local Climate Change Action Plan (LCCAP) 2021-2030",
      "source_reference": "LCCAP, Definition of Terms",
      "source_line": 123
    }
  ]
}
```

## Source visibility

The web UI hides source labels by default. For a local demonstration with source references visible, start Kordi with:

```powershell
$env:KORDI_SHOW_SOURCES="1"
python -m kordi.web
```

The source register distinguishes internal project use from public redistribution. Internal approval does not authorize committing or publishing original documents or processed passages publicly.
