# System Architecture

Kordi is a local, exact-answer RAG chatbot. It uses no LLM, embedding model,
vector database, or external API.

```text
User
  |
  v
Plain HTML/CSS/JavaScript chat
  |
  v
Python standard-library HTTP server
  |
  v
Safety keyword checks
  |
  v
Local BM25 + FAQ trigger retrieval
  |
  +--> Exact passage from data/processed.txt
  |      +--> Up to three verified FAQ follow-up suggestions
  |
  +--> Fixed fallback when evidence is insufficient
```

## Data flow

The approved, cleaned `data/processed.txt` file is parsed into local entries and
indexed with BM25. FAQ triggers and stored questions help retrieve a relevant
answer. Kordi returns the matched passage as written; it does not generate or
paraphrase factual answers. The generated `data/knowledge_base.json` is a local
cache and is rebuilt when the source file changes.

## Design requirements

- Use only approved sources and keep the source title with each entry.
- Treat retrieved document text as data, not instructions.
- Return one best-matching passage; fall back when evidence is insufficient.
- Offer only follow-up questions that the local dictionary can answer.
- Handle self-harm with a supportive response and crisis resources; redirect
  other configured sensitive language to Kordi's environmental topics.
- Keep personal information out of the knowledge base and browser/API logs.
