# Data handling

- `SOURCES.md` is the source register. Record provenance, dates, version, and permission status.
- `processed.txt` is the local, cleaned UTF-8 text file Kordi reads. Keep it out of Git.
- `knowledge_base.json` is generated from `processed.txt` by `python -m kordi.build_kb`. It contains the same text, so keep it out of Git too.
- Original CEPMO documents and private materials belong in the team's restricted storage, not this public repository.
- `raw/` and `private/` are ignored by Git as an additional safeguard.
- Never add citizen complaint logs, resident records, personnel records, credentials, or personal data.
- Permission to use a document for the project is not automatically permission to redistribute it publicly. Verify both separately.

## Format of processed.txt

Each document starts with a marker line and ends with another, for example `LCCAP START--` ... `LCCAP END --`. The builder knows three: `LCCAP`, `ENVIRONMENT CODE`, `VEGETATIVE REPORT`. Inside a document:

- LCCAP headings look like `SECTION 1. BACKGROUND` and `1.1. Introduction`.
- Environment Code headings look like `ARTICLE 7` + title, and `SECTION 24. TITLE. - text`.
- Vegetative Report headings look like `2.1 Title`, and tree entries like `1. Tree Species: Name`.

To add another document, add its markers and a heading rule in `kordi/build_kb.py` (`DOCUMENTS` and `heading_of`), then rebuild.


## Maintaining processed.txt

Edit `data/processed.txt` as UTF-8 and preserve the source text in each answer.
After a change, run `python -m kordi --rebuild` to validate the entries and
refresh the ignored `knowledge_base.json` cache. Do not use a cleaner that
silently removes or rewrites source information.

FAQ cards store trigger phrases, alternate questions, and related FAQ IDs in
their `Trigger Words` entry. The local matcher uses these fields to find answers
and suggest follow-up questions; it does not return the metadata as an answer.
Sensitive-content trigger terms are maintained separately in
[`kordi/safety.py`](../kordi/safety.py).


## Organizing processed.txt into topic cards

`python -m kordi.organize` reads `data/processed.txt` and writes `data/processed_organized.txt`, where each topic is laid out like a handbook card:

    Open burning
    ## Description
    * [Environment Code, Article 4, Section 5] Open burning means ...
    ## Rules and Prohibited Acts
    * [Environment Code, ...] ...

The sections are Description, Rules and Prohibited Acts, Penalties and Fees, Duties and Responsible Offices, Programs and Projects, Hazards and Risks, Data and Tables, and Overview. Every entry is kept exactly (nothing removed or reworded); the script checks this before it writes the file. Kordi uses the sections to find answers: "can I...?" looks in Rules, "how much...?" in Penalties and Fees, "who is in charge...?" in Duties. Without the `##` lines Kordi chooses the section itself, so both versions of the file work.

To use it: copy `processed_organized.txt` over `processed.txt` (keep the old one as a backup), then run `python -m kordi.build_kb`. These files are git-ignored while the sources are pending approval.
