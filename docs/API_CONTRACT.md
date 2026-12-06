# API Contract

Status: implemented by the local Python standard-library HTTP server.

## Endpoint

`POST /api/chat`

Request:

```json
{
  "message": "What are the city's watershed protection guidelines?"
}
```

Successful grounded response:

```json
{
  "answer": "The exact retrieved passage text, including its original line breaks.",
  "sources": [
    {
      "document": "processed"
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

Insufficient evidence response:

```json
{
  "answer": "I couldn't find supporting information for that in the sources currently available. Try rephrasing it or asking about a topic covered by the sources.",
  "sources": [],
  "grounded": false,
  "followups": []
}
```

## Contract rules

- `message` is required and must not be empty.
- `context` is optional and must be a string; the frontend uses it for follow-up questions.
- The backend returns retrieved dictionary text without paraphrasing or list/contextual reformatting.
- `followups` contains up to three related questions checked against the local dictionary.
- The frontend displays `answer` as text, preserving line breaks and literal list markers.
- `sources` must refer to actual retrieved passages.
- The `grounded` flag is true only when every question part in the response has a retrieved dictionary entry. A mixed response containing both an answer and a fallback is false.
- If no supporting entry is retrieved, return the predefined fallback with `grounded: false` and no sources.
- Source details are omitted by default. Set `KORDI_SHOW_SOURCES=1` to return the retrieved processed-file labels and line numbers; only enable this when those details are appropriate to expose.
- Safety redirects and unsupported questions return an empty `followups` list.
- Invalid JSON returns 400; invalid or empty messages and non-string context return 422; oversized request bodies return 413.
- Messages and context are limited by `MAX_QUESTION_CHARS` (500 characters).

## Retrieval evaluation

Run `python eval/run_eval.py` to check the local question set against expected
source tags and answer evidence. A question counts as correct only when its
expected answer/fallback state, source tag, and configured evidence text match.
This tests retrieval selection; source facts and permissions still require
separate review in `data/SOURCES.md`.
