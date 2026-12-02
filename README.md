# Project Kakaywán AI

**A Dictionary-Based RAG Chatbot for Baguio City Eco-Literacy and Climate Action**

Project Kakaywán AI is a University of Baguio School of Information Technology project. Its assistant, **Kordi**, helps users find information about Baguio City's environment, waste management, parks, trees, watersheds, and climate action.

Kordi uses Retrieval-Augmented Generation (RAG) **without any pretrained model**. It reads `data/processed.txt`, or `data/processed_organized.txt` when the former is absent. For each question, Kordi retrieves relevant passages with a keyword search written from scratch (BM25). Grounded API replies contain exact text from the selected file. The interface and terminal chat display section titles without their section numbers; the interface may also reformat source lists for readability. Neither adds facts. Simple greetings receive a fixed conversational reply; no model is used.

## How Kordi answers

```text
data/processed.txt (or processed_organized.txt) --(kordi.build_kb)--> knowledge_base.json
question + short follow-up context --> clean + stem words --> BM25 search over the dictionary
         --> exact source passage(s) + document / section / line number
         --> evidence check (or the fallback)
```

1. **Dictionary.** `python -m kordi.build_kb` splits the selected processed file into three documents (LCCAP, Environment Code, Vegetative Report), then sections, subsections, and entries. Each entry is `{id, line, text}`. The build fails if any entry is not an exact copy of the file.
2. **Retrieval.** BM25 ranking with everyday-word synonyms, contextual spelling correction from dictionary vocabulary, and small bonuses for section-title matches and two-word phrases. No embeddings and no neural network. Kordi does not use a fixed list of accepted question phrasings; evaluation questions are regression examples only.
3. **Evidence check.** A passage must contain enough of the question's important words. Otherwise Kordi returns the fallback instead of guessing.
4. **Answer.** `POST /api/chat` returns the selected source passage(s) exactly. The interface separates section titles from their text and formats source lists for readability without changing the API passage. Kordi confirms each passage against the selected processed file.
5. **Interface.** `kordi/web.py` serves the frontend and answers `POST /api/chat` with `{answer, sources, grounded}`. The sources list shows the document, section, entry id, and selected-file line of the answer (plus up to two related passages). Responses are not cached, so local frontend updates appear after a normal page refresh. It is plain Python (standard library), not a framework.

## Quick start

Only Python 3.9 or newer is needed. There is nothing to install.

```powershell
python -m kordi.build_kb     # builds data/knowledge_base.json from either processed file
python -m kordi.web          # the system: Kordi with the frontend, open http://127.0.0.1:8000
python -m kordi              # or chat in the terminal
python -m kordi "How do I segregate my waste?"
python -m unittest discover -s tests -v
python eval/run_eval.py      # answers every question in eval/questions.txt
python -m eval.validate_dictionary  # validates curated retrieval cases and source evidence
```

Place the approved, cleaned UTF-8 text at `data/processed.txt` or `data/processed_organized.txt`. If both exist, `processed.txt` takes priority. Both files and the generated dictionary are git-ignored.

## Repository map

```text
kakaywan-ai/
├── kordi/
│   ├── build_kb.py      either processed file -> dictionary, with exact-copy check
│   ├── search.py        tokenizer, word stemmer, BM25 (written from scratch)
│   ├── chatbot.py       Kordi: ask(), evidence check, exact-line lookup
│   ├── web.py           small standard-library server for the frontend (no FastAPI)
│   └── __main__.py      terminal chat (python -m kordi, or --web for the frontend)
├── data/
│   ├── SOURCES.md       Register of approved sources
│   ├── processed.txt    Local cleaned text (git-ignored; add it yourself)
│   └── knowledge_base.json   Generated dictionary (git-ignored)
├── eval/                Test questions and run_eval.py
├── tests/               Dictionary, exact-answer, and fallback tests
├── frontend/prototype/  Clickable UI, served by kordi/web.py
├── docs/                Public technical documentation
├── CONTRIBUTING.md      Git workflow and collaboration rules
└── TASKS.md             Roles, deliverables, and project schedule
```

## Team and role ownership

| Member | Role |
|---|---|
| Colleen Jose | System Architect and Integration Lead |
| Jerlyn Jyd M. Cortez | Ollama and LLM Lead |
| Theo U. Acosta | RAG Pipeline and Guardrails Lead | 
| Isaac A. Bagsangi | Knowledge Base and Data Lead |
| Karl Angelo B. Marteja | Frontend and API Lead |

See [`TASKS.md`](TASKS.md) for detailed responsibilities, handoffs, learning requirements, and the two-week plan. See [`CONTRIBUTING.md`](CONTRIBUTING.md) before making changes.

## Data, privacy, and public-repository rules

This repository is public. **Public code does not mean every project document is approved for public release.**

- Commit only code and technical documentation that the team is authorized to publish.
- Keep original CEPMO files, correspondence, signed approvals, internal meeting notes, and any non-public materials in the team's restricted storage.
- Do not commit citizen complaint logs, resident records, personal data, credentials, API keys, `.env` files, model weights, or local vector database files.
- Record source provenance and permission status in `data/SOURCES.md`.
- Do not redistribute official documents unless their publication or redistribution permission is clear.
- If permission is uncertain, do not upload the file. Ask the team leader and verify with the issuing office.

The project is designed to minimize personal-data use. This README is not a legal determination or a certification of compliance with RA 10173; the team must follow applicable institutional guidance and confirm its actual data-handling practices.

## Evaluation expectations

Test at least these categories:

- Answerable questions with clear supporting passages.
- Unanswerable questions outside the approved documents.
- Ambiguous questions that need clarification.
- Adversarial or prompt-injection questions.
- Questions where multiple sources conflict or have different dates.

Measure retrieval quality, source correctness, answer faithfulness, fallback behavior, response time, and usability. Keep test data free of personal information.

## License and attribution

No open-source license has been selected yet. Until the team agrees on a license and checks third-party assets and dependencies, do not add a license file or imply that the repository is available for unrestricted reuse.
