# Kordi Knowledge Gaps and Source Review Flags

**Review date:** 2 December 2026  
**Scope:** Current processed corpus and source register. This report flags unresolved source issues; it does not supply missing facts.

## Confirmed source scope

The processed corpus contains three source documents: the Environment Code, the Baguio City LCCAP 2021–2030, and the Vegetative Report excerpt. The user confirmed that all three are approved for **internal project use** on 2 December 2026. Public redistribution remains pending for all three.

The CEPMO main reference document (S01) is still marked pending in `SOURCES.md` and is not part of the three-document processed corpus. Do not use it to answer until it is received, verified, and approved.

## Known gaps requiring source-owner review

| Source | Gap / issue | Required action before relying on it |
|---|---|---|
| S01 – CEPMO main reference | Title and permission status remain pending; it is not in `processed.txt`. | Obtain the exact title, version, source details, and internal-use approval before ingestion. |
| S02 – Environment Code | Official URL is still marked for verification. The source register says the original is an 82-page scanned PDF and the project text is a team-prepared text summary. | Verify the official publication/URL and retain the original section locator. Do not claim public redistribution approval. |
| S03 – LCCAP 2021–2030 | June–August baseline rainfall discrepancy: digest says 1,734.6 mm while source text reads “1734. 9”. The source register notes 449 of 453 numbers matched during spot-check. | Recheck the exact source page/table and resolve the number before answering rainfall-baseline questions. |
| S04 – Vegetative Report | Section 2.2 is missing from the supplied excerpt. Full report title is not confirmed. | Obtain the missing section and confirm the report title/version if those details are needed. |
| S04 – Vegetative Report | African Tulip and Calliandra are described as invasive in text but listed as suitable in Table 9. | Preserve both passages and flag the conflict. Do not choose one statement without authoritative clarification. |

## Coverage limitations

- The question map is generated only for topic/category pairs that have at least one dictionary entry. A category absent from a topic means **no passage is currently indexed under that category**; it does not prove that the subject has no such rule, penalty, duty, or program.
- `topic_coverage.csv` lists categories present and absent for each topic. Treat absent categories as review prompts, not as evidence.
- Questions about topics absent from the processed corpus, newer ordinances, current operational schedules, contact details, or information not represented in the three sources must receive Kordi's unsupported-question fallback or be referred for additional approved source material.
- Some source locators are broad (for example, a document section rather than a page). The current processed text does not provide a page locator for every entry. Do not invent page numbers.

## Answerability rule

An answer is supported only when the retrieved dictionary passage directly supports it. If no passage supports the requested detail, mark the question **Needs source** and do not add a definition, number, rule, or explanation from general knowledge.
