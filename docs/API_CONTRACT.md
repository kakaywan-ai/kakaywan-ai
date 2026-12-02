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
  "grounded": true
}
```

Insufficient evidence response:

```json
{
  "answer": "I couldn't find supporting information for that in the sources currently available. Try rephrasing it or asking about a topic covered by the sources.",
  "sources": [],
  "grounded": false
}
```

## Contract rules

- `message` is required and must not be empty.
- `context` is optional and must be a string; the frontend uses it for follow-up questions.
- The backend returns retrieved dictionary text without paraphrasing or list/contextual reformatting.
- The frontend displays `answer` as text, preserving line breaks and literal list markers.
- `sources` must refer to actual retrieved passages.
- The `grounded` flag is true only when dictionary entries were retrieved.
- If no supporting entry is retrieved, return the predefined fallback with `grounded: false` and no sources.
- Invalid JSON returns 400; invalid or empty messages and non-string context return 422; oversized request bodies return 413.
- Messages and context are limited by `MAX_QUESTION_CHARS` (500 characters).
