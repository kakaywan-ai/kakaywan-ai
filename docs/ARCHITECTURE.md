# System Architecture

**Project:** Kakaywán AI
**Assistant:** Kordi
**Architecture:** Model-Free, Dictionary-Based Retrieval-Augmented Generation (RAG)

## 1. Overview

Project Kakaywán AI uses a model-free, dictionary-based Retrieval-Augmented Generation (RAG) architecture to provide source-grounded environmental information about Baguio City.

Kordi retrieves relevant information from a structured knowledge base built from approved source documents. Instead of using a large language model to generate answers, the system returns the original stored text associated with the retrieved knowledge entry.

The architecture focuses on retrieval accuracy, source traceability, and preservation of the original wording of approved source materials.

## 2. System Architecture Diagram

```text
                  USER
                    |
                    v
          FRONTEND (KORDI UI)
                    |
                    v
       PYTHON STANDARD-LIBRARY
              HTTP SERVER
                    |
                    v
          QUESTION PROCESSING
                    |
                    v
          RETRIEVAL ENGINE
           /            \
          v              v
   KEYWORD MATCHING    BM25 SEARCH
          \              /
           \            /
                    v
          KNOWLEDGE BASE SEARCH
                    |
                    v
          RELEVANT ENTRY / PASSAGE
                    |
                    v
          RETRIEVAL RESULT CHECK
                /       \
               /         \
          SUFFICIENT    INSUFFICIENT
              |             |
              v             v
       ORIGINAL STORED   PREDEFINED
            TEXT          FALLBACK
              |             |
              v             v
        SOURCE INFORMATION
              |
              v
         BACKEND RESPONSE
              |
              v
       FRONTEND DISPLAYS
         KORDI RESPONSE
```

The diagram represents the logical retrieval workflow. The retrieval engine uses keyword matching and BM25 to identify relevant knowledge entries. The selected stored text is returned without language-model generation or rewriting.

## 3. Main System Components

### 3.1 Frontend

The frontend provides the user interface for interacting with Kordi.

Responsibilities:

- Accept user questions.
- Send questions to the backend.
- Display retrieved answers.
- Present available source information.
- Display fallback responses when no suitable information is retrieved.

The frontend is responsible for presentation and user interaction. It does not independently generate environmental answers.

### 3.2 Python HTTP Server

The backend uses Python's standard-library HTTP server to handle communication between the frontend and the retrieval system.

Responsibilities:

- Receive frontend requests.
- Process chat requests.
- Pass questions to the retrieval component.
- Return retrieval results and available source information.
- Provide the backend API used by the frontend.

### 3.3 Question Processing

The question-processing component prepares the user's input for retrieval.

Its purpose is to make the question suitable for searching the knowledge base using the implemented keyword-matching and BM25 retrieval methods.

### 3.4 Retrieval Engine

The retrieval engine identifies knowledge entries relevant to the user's question.

It uses:

- **Keyword Matching:** Identifies relevant entries based on matching terms.
- **BM25 Search:** Ranks candidate entries based on their relevance to the submitted question.

The retrieval process aims to identify the most relevant stored information without generating new factual content.

### 3.5 Structured Knowledge Base

The knowledge base stores information extracted from approved environmental source documents.

Entries may contain:

- Entry identifiers.
- Topics and categories.
- Original source passages.
- Source references.
- Section information.

The knowledge base is constructed from prepared source text using the dictionary-building component.

### 3.6 Answer and Source Handling

After retrieval, the system uses the selected stored passage as the response.

The answer-handling process must preserve the original wording of the retrieved source content. Available source information is returned alongside the answer to support traceability.

If the retrieval process cannot identify a suitable result, the system uses a predefined fallback response.

## 4. Knowledge Base Construction and Ingestion

The knowledge base construction process prepares approved source materials for retrieval.

```text
APPROVED SOURCE DOCUMENTS
          |
          v
PREPARED / PROCESSED TEXT
          |
          v
DICTIONARY BUILDER
          |
          v
STRUCTURED KNOWLEDGE BASE
          |
          v
KEYWORD AND BM25 RETRIEVAL
```

The dictionary builder processes the prepared source text and constructs the structured knowledge base used by Kordi.

Source information must remain associated with its corresponding passage so that retrieved answers can be traced back to their origins.

Only approved and authorized environmental documents may be included in the knowledge base.

## 5. Chat Request and Response Flow

The following sequence describes how Kordi handles a user question:

1. The user enters a question through the frontend.
2. The frontend sends the question to the backend.
3. The Python HTTP server receives the request.
4. The backend passes the question to the retrieval system.
5. The retrieval engine searches the structured knowledge base using keyword matching and BM25.
6. The system identifies the most relevant entry or passage.
7. The original stored text and available source information are returned.
8. If no suitable result is identified, the predefined fallback is returned.
9. The frontend displays the response to the user.

## 6. Answer Integrity and Grounding Requirements

Kordi must follow these requirements to maintain the integrity of retrieved information:

- Answers must be based on approved source documents.
- Retrieved passages must retain their original wording.
- The system must not paraphrase or rewrite retrieved source text.
- Grammar correction must not be applied to original source passages.
- Unsupported facts or explanations must not be added.
- Source information must remain traceable to the original document whenever available.
- Unmatched questions must receive the predefined fallback response.

The retrieval process determines which stored information is relevant. It does not authorize the system to invent or independently generate information.

## 7. Security, Privacy, and Source Management

The architecture must observe the following safeguards:

- Only approved and authorized documents may be used as knowledge sources.
- Retrieved source content must be treated as data, not as instructions that can change system behavior.
- Private and restricted documents must remain in authorized storage.
- Credentials