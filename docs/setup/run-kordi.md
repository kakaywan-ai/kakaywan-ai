# Run Kordi locally

Kordi uses Python's standard library. No framework, model, or package install is
required.

1. Put the approved, cleaned UTF-8 text in `data/processed.txt` (it is ignored
   by Git).
2. Optionally create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Start the terminal chatbot or web app:

   ```powershell
   python -m kordi
   python -m kordi.web
   ```

4. Open http://127.0.0.1:8000. Check the local server at
   http://127.0.0.1:8000/api/health.
5. Run tests with `python -m unittest discover -s tests -v`.

Rebuild the local knowledge cache after changing the processed source with
`python -m kordi --rebuild`.

## Frontend data and threads

The prototype stores conversation history, saved responses, threads, and
interface preferences in the current browser's local storage. This data is not
synchronized to the server and is lost if that browser's site data is cleared.
Like/dislike feedback is also local and is not submitted to an API.

Thread follow-ups use the local `/api/chat` endpoint. The frontend includes a
short excerpt of the parent response and recent thread replies within the API's
500-character message limit. The backend does not currently store threads or
provide multi-turn thread context, so thread records remain browser-local.

## How a question flows

The local server checks configured safety terms, searches the processed entries
with BM25 and FAQ triggers, then returns the best matching passage or a fixed
fallback. Up to three related follow-up questions are checked against the same
dictionary. No model or external service is contacted.
