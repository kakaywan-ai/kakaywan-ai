"""Run Kordi with the clickable frontend.   python -m kordi.web   then open http://127.0.0.1:8000

Standard library only (no FastAPI, no extra packages). The page in frontend/prototype
sends each question to POST /api/chat and this file answers it from the dictionary.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import webbrowser
from functools import lru_cache
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .chatbot import MAX_QUESTION_CHARS, Kordi

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend" / "prototype"
ASSETS = ROOT / "frontend" / "assets"
MAX_BODY_BYTES = 64 * 1024
# Source lines are kept out of the web page by default (data privacy). The terminal
# chat and eval/run_eval.py still show where every answer sits in the selected source.
SHOW_SOURCES = os.getenv("KORDI_SHOW_SOURCES", "0") == "1"


@lru_cache
def get_bot() -> Kordi:
    return Kordi()


def source_label(bot: Kordi, entry, related: bool = False) -> str:
    """One line the UI shows under 'Show sources': where to find the passage."""
    line = bot.locate(entry)
    where = f"{bot.source_path.name} line {line}" if line else f"NOT FOUND in {bot.source_path.name}"
    prefix = "Also related: " if related else ""
    return f"{prefix}{entry.source} | Topic: {entry.topic} | {entry.id}, {where}"


def chat(message: str, bot: Kordi | None = None, context: str | None = None) -> dict:
    """Answer a message. It may hold several questions; each is answered in order.
    The reply may include up to three related, answerable follow-up questions."""
    bot = bot or get_bot()
    answers = bot.ask_many(message, context=context)

    if len(answers) == 1:
        a = answers[0]
        if not a.found:
            return {"answer": a.message, "sources": [], "grounded": False, "followups": []}
        best, *related = a.entries
        sources = [{"document": source_label(bot, best)}]
        sources += [{"document": source_label(bot, e, related=True)} for e in related]
        return {
            "answer": best.text,
            "sources": sources if SHOW_SOURCES else [],
            "grounded": True,
            "followups": bot.suggest_followups(best, a.question or message),
        }
    blocks, sources, followups = [], [], []
    for n, a in enumerate(answers, 1):
        if a.found:
            blocks.append(f"{n}. {a.question}\n{a.entries[0].text}")
            sources.append({"document": f"{n}. " + source_label(bot, a.entries[0])})
            for candidate in bot.suggest_followups(a.entries[0], a.question):
                if candidate not in followups and len(followups) < 3:
                    followups.append(candidate)
        else:
            blocks.append(f"{n}. {a.question}\n{a.message}")
    return {"answer": "\n\n".join(blocks), "sources": sources if SHOW_SOURCES else [],
            "grounded": all(a.found for a in answers), "followups": followups}


class KordiRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND), **kwargs)

    def translate_path(self, path: str) -> str:
        parsed_path = urlsplit(path).path
        if parsed_path.startswith("/assets/"):
            directory = self.directory
            self.directory = str(ASSETS)
            try:
                return super().translate_path(parsed_path[len("/assets"):])
            finally:
                self.directory = directory
        return super().translate_path(path)

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        if path == "/api/health":
            self._send_json(200, {"status": "ok", "model": "none (dictionary lookup)",
                                  "entries_indexed": len(get_bot().entries)})
        elif path.startswith("/api/"):
            self._send_json(404, {"detail": "Not found"})
        else:
            super().do_GET()

    def do_POST(self) -> None:
        if urlsplit(self.path).path != "/api/chat":
            self._send_json(404, {"detail": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"detail": "Invalid Content-Length"})
            return
        if length <= 0:
            self._send_json(400, {"detail": "Request body is required"})
            return
        if length > MAX_BODY_BYTES:
            self._send_json(413, {"detail": "Request body is too large"})
            return
        try:
            payload = json.loads(self.rfile.read(length))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"detail": "Request body must be valid JSON"})
            return
        message = payload.get("message") if isinstance(payload, dict) else None
        if not isinstance(message, str) or not message.strip():
            self._send_json(422, {"detail": "message must not be empty"})
            return
        if len(message.strip()) > MAX_QUESTION_CHARS:
            self._send_json(422, {"detail": "message is too long"})
            return
        context = payload.get("context", "") if isinstance(payload, dict) else ""
        if not isinstance(context, str):
            self._send_json(422, {"detail": "context must be a string"})
            return
        if len(context.strip()) > MAX_QUESTION_CHARS:
            self._send_json(422, {"detail": "context is too long"})
            return
        self._send_json(200, chat(message.strip(), context=context.strip() or None))

    def log_message(self, format, *args):   # keep the terminal quiet
        pass


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run Kordi with the frontend")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args(argv)
    get_bot()   # load the dictionary now so a missing file shows up immediately
    server = ThreadingHTTPServer((args.host, args.port), KordiRequestHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"Kordi is running at {url}  (press Ctrl+C to stop)")
    if (args.open_browser or getattr(sys, "frozen", False)) and not webbrowser.open(url):
        print(f"Could not open a browser automatically. Visit {url}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Kordi.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
