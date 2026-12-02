# Project Kakaywán AI

**A Grounded RAG Chatbot for Baguio City Eco-Literacy and Climate Action**

Project Kakaywán AI is a University of Baguio School of Information Technology project. Its assistant, **Kordi**, helps users access information about Baguio City's environment, waste management, parks, trees, watersheds, and climate action.

Kordi uses a model-free, dictionary-based Retrieval-Augmented Generation (RAG) approach. It retrieves relevant information from approved source documents and returns the corresponding stored text without requiring an LLM to generate or rewrite answers.

## Project Status

The project currently uses a Python-based retrieval system with a structured knowledge base, keyword matching, and BM25 search.

The system is designed to retrieve relevant passages from approved environmental documents and provide responses based on the stored source content.

## Core Goals

- Build a curated knowledge base from approved and authorized documents.
- Organize information into searchable dictionary entries.
- Support possible questions and relevant trigger words.
- Retrieve relevant passages using keyword matching and BM25.
- Preserve the original wording of retrieved source passages.
- Provide a predefined fallback when no relevant information is found.
- Maintain source traceability for retrieved information.
- Support environmental literacy and climate action in Baguio City.

## System Architecture

Kordi follows a dictionary-based retrieval workflow:

1. The user submits a question through the frontend.
2. The backend receives and processes the question.
3. The retrieval engine searches the knowledge base using keyword matching and BM25.
4. The system identifies the most relevant dictionary entry or source passage.
5. The original stored text is returned as the answer.
6. If no relevant entry is found, the system provides a predefined fallback response.

The system does not require an LLM, pretrained language model, embeddings, or model fine-tuning to retrieve and return answers.

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python |
| HTTP Server | Python Standard Library |
| Retrieval | BM25 and keyword matching |
| Knowledge Base | Structured JSON dictionary |
| Text Processing | Python standard-library utilities |
| Frontend | HTML, CSS, and JavaScript |
| Testing | Python unittest |
| Version Control | Git and GitHub |

## Repository Structure

```text
kakaywan-ai/
├── data/
│   ├── README.md
│   └── SOURCES.md
├── docs/
│   ├── API_CONTRACT.md
│   ├── ARCHITECTURE.md
│   └── setup/
├── eval/
│   ├── questions.txt
│   └── run_eval.py
├── frontend/
│   ├── assets/
│   └── prototype/
├── kordi/
│   ├── __init__.py
│   ├── __main__.py
│   ├── build_kb.py
│   ├── categories.py
│   ├── chatbot.py
│   ├── organize.py
│   ├── search.py
│   └── web.py
├── tests/
│   ├── fixture_processed.txt
│   └── test_kordi.py
├── .github/
├── CONTRIBUTING.md
├── README.md
├── TASKS.md
└── requirements.txt
```

*Note: This is a representative project structure. Some directories may contain additional files.*

## Quick Start

### Requirements

- Git
- Python 3
- A local copy of the project repository

### 1. Clone the repository

```bash
git clone https://github.com/kakaywan-ai/kakaywan-ai.git
cd kakaywan-ai
```

### 2. Run Kordi

```bash
python -m kordi.web
```

### 3. Open the application

Open the following address in your browser:

`http://127.0.0.1:8000`

### 4. Health Check

Visit:

`http://127.0.0.1:8000/api/health`

## Knowledge Base

Kordi uses a structured knowledge base built from approved source documents.

The knowledge base contains organized entries that can include:

- Entry identifiers
- Topics and categories
- Original document passages
- Source references
- Section information

The dictionary can be extended with explicitly defined possible questions and trigger words to improve question matching and retrieval coverage. These additions must map to existing source entries and must not modify the original answer text.

The dictionary builder is responsible for constructing the knowledge base from the prepared source text.

## Answer Integrity

Kordi follows these response principles:

- Retrieved source text must retain its original wording.
- Answers must not be paraphrased or rewritten.
- Grammar correction must not be applied to source passages.
- Unsupported information must not be added.
- Retrieved information should remain traceable to its source.
- Unmatched questions should receive a predefined fallback response.

## API Contract

The backend exposes a local chat endpoint:

`POST /api/chat`

Example request:

```json
{
  "message": "What is waste segregation?"
}
```

The response contains the retrieved answer and its available source information.

Refer to [docs/API_CONTRACT.md](docs/API_CONTRACT.md) for the current API contract.

## Testing

Run the automated test suite using:

```bash
python -m unittest discover -s tests -v
```

Testing should cover:

- Dictionary construction
- Keyword matching
- BM25 retrieval
- Question variations
- Exact answer preservation
- Source traceability
- Unmatched questions
- Follow-up question handling

Tests requiring actual processed source documents must be run with the approved project data available.

## Evaluation Expectations

Kordi should be evaluated using questions that reflect actual user interactions and the available knowledge base.

Testing should include:

- Answerable questions with relevant supporting passages.
- Alternative questions using different trigger words.
- Unanswerable questions outside approved sources.
- Ambiguous questions requiring clarification.
- Follow-up questions.
- Questions involving multiple relevant source passages.

Evaluation should consider retrieval accuracy, source correctness, exact answer preservation, fallback behavior, and response consistency.

All evaluation results should be documented, including failed and skipped test cases.

## Team and Responsibilities

| Member | Responsibility |
|---|---|
| Colleen Jose | System Architecture and Integration |
| Jerlyn Jyd M. Cortez | Testing and Validation |
| Theo U. Acosta | Knowledge Base and Dictionary |
| Isaac A. Bagsangi | Retrieval and Exact Answer Integrity |
| Karl Angelo B. Marteja | Frontend and API Integration |

## Data, Privacy, and Source Management

This repository is public. Public code does not mean every project document is approved for public distribution.

- Use only approved project sources.
- Keep private and restricted documents in authorized storage.
- Do not commit personal information, credentials, API keys, or confidential records.
- Maintain source references and permission information in `data/SOURCES.md`.
- Verify redistribution permissions before publishing source documents.

## License and Attribution

No open-source license has been selected for this project yet.

Until the team agrees on a license and verifies third-party assets and dependencies, the repository should not imply unrestricted permission to reuse or redistribute its contents