# Project Kakaywán AI

**A Grounded RAG Chatbot for Baguio City Eco-Literacy and Climate Action**

Project Kakaywán AI is a University of Baguio School of Information Technology project. Its assistant, **Kordi**, is intended to help users find information about Baguio City's environment, waste management, parks, trees, watersheds, and climate action.

Kordi's dictionary chatbot uses local keyword retrieval (BM25), FAQ trigger phrases,
and answer-intent/category evidence to find a matching entry in
`data/processed.txt`. Topic relevance and the requested answer type both influence
retrieval. It returns the stored answer text verbatim or a fallback when evidence
is insufficient. This path does not use an LLM, embeddings, a vector database, or
an external API.

## Project status

The current chatbot uses local BM25 retrieval and deterministic rules. It runs
with Python's standard library and does not require a separate model or vector
database service.

## Core goals

- Build a curated knowledge base from documents that the team is authorized to use.
- Match user questions against source entries and their trigger words.
- Return the exact stored answer and source location.
- Show up to three related, answerable follow-up questions from the local data.
- Keep responses emoji-free; respond supportively to self-harm mentions and redirect sexual, hateful, harassing, or bullying requests.
- Fall back when the retrieved evidence is missing or weak.
- Keep the system privacy-conscious and exclude citizen complaint logs and personal records.
- Make the interface accessible to both residents and visitors.

**Important limitation:** lexical matching can miss paraphrases or choose an incomplete source. Keep trigger phrases specific, review factual answers and dates, and test fallback behavior. Exact-copy answers avoid generated wording but do not guarantee that the source data itself is correct.

## Technology

| Layer | Tools |
|---|---|
| Local chatbot and frontend server | Python standard library |
| Retrieval | Local BM25 keyword search and FAQ trigger phrases |
| Answer generation | None; exact answer text is copied from the matched entry |
| External services | None required by the dictionary chatbot |
| Data input | Approved, cleaned UTF-8 text at `data/processed.txt` |
| Frontend | Plain HTML, CSS, and JavaScript |
| Testing | Python `unittest` and local HTTP tests |

## Standalone Windows submission

The prototype's `index.html` is not a standalone chatbot: it needs Kordi's local
server for `/api/chat`. For a submission that can be launched without typing a
command or installing Python on the recipient's computer, build the Windows
package from a machine with Python 3.12:

```powershell
.\build-standalone.ps1
```

The script creates `dist/Kordi-Windows.zip`, containing the project source,
`Kordi.exe`, and launch instructions. The executable starts the local server
and opens the chat in the default browser. Keep its console window open while
using Kordi. The ZIP includes `data/processed.txt`; include it only when
redistribution has been approved for the intended recipient. Do not open the
prototype HTML file directly to start the chat: it is only the interface and
requires the local server to search the included data. If opened directly, it
will explain that queries cannot be answered and point to the launch options.

If Windows Smart App Control blocks the unsigned executable, do not disable the
protection. Install Python 3.10 or later from python.org and double-click
`Start Kordi.bat` in the extracted ZIP instead. This fallback runs the included
source using Python. A standalone executable that Windows can verify requires
a trusted code-signing certificate.

## Safety trigger lists

The editable English and Tagalog safety keywords are in
[`kordi/safety.py`](kordi/safety.py), grouped in `TRIGGER_WORDS`. Add new words
or phrases to the relevant category there. Self-harm phrases are checked first
so Kordi can respond with support resources before redirecting to its usual
environmental topics. Restart Kordi after editing the list. Matching is local
and does not send messages to an API.

## Repository map

```text
kakaywan-ai/
├── kordi/               Offline chatbot, retrieval, parser, and local web server
├── data/
│   ├── SOURCES.md       Approved-source register
│   └── processed.txt    Local knowledge source (git-ignored)
├── frontend/            Plain HTML/CSS/JavaScript chat interface
├── tests/               Unit tests and synthetic test data
├── eval/                Local retrieval evaluation questions and runner
├── docs/                Setup, data, and technical documentation
├── .github/             Issue and pull-request templates
├── CONTRIBUTING.md      Git workflow and collaboration rules
└── TASKS.md             Team roles, deliverables, and project plan
```

## Quick start

1. Install Git and a supported Python version agreed by the team.
2. Clone the repository:

```bash
git clone https://github.com/<organization>/kakaywan-ai.git
cd kakaywan-ai
```

3. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

4. Place the approved, cleaned UTF-8 text at `data/processed.txt`. Then start
the terminal chatbot or local web server:

```powershell
python -m kordi
python -m kordi.web
```

Open `http://127.0.0.1:8000` for the web app. Questions are matched locally;
answers are copied from `processed.txt`, and unsupported questions receive the
fallback. No package installation, model download, or external service is needed.

Run the test suite and the expected-answer retrieval evaluation with:

```powershell
python -m unittest discover -s tests -v
python eval/run_eval.py
```

The evaluation checks expected source tags and evidence text as well as whether a
question is answerable. It uses only the local processed data.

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

## API contract

The standard-library local server exposes the frontend's chat contract:

`POST /api/chat`

Request:

```json
{
  "message": "What does the city say about watershed protection?"
}
```

Response when sufficient evidence is retrieved:

```json
{
  "answer": "Answer grounded in the retrieved official passages.",
  "sources": [
    {
      "document": "Document title"
    }
  ],
  "grounded": true,
  "followups": [
    "What time is Burnham Park open?",
    "What are the rules in Baguio parks?",
    "Is there a playground in Burnham Park?"
  ]
}
```

The frontend displays up to three `followups` as clickable questions. Each
suggestion is checked against the local dictionary and uses the same lookup
when clicked. The list is empty when no related, answerable question is available.

Source details are hidden by default. To return source labels and local source
line numbers, set `KORDI_SHOW_SOURCES=1` after confirming that showing those
details is appropriate for the deployment. A source line in the processed file
does not independently verify the accuracy or publication permission of its
underlying document.

Response when evidence is insufficient:

```json
{
  "answer": "I couldn't find supporting information for that in the sources currently available. Try rephrasing it or asking about a topic covered by the sources.",
  "sources": [],
  "grounded": false,
  "followups": []
}
```

For a single question, `grounded` is true only when the backend returns a matching
entry from the processed source. For a message split into multiple questions,
`grounded` is true only when every part has a retrieved entry; mixed grounded and
fallback responses are marked false.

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
