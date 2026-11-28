"""Terminal chat.   python -m kordi          (interactive)
                   python -m kordi "your question"
                   python -m kordi --web      (open the frontend in the browser)
                   python -m kordi --rebuild  (re-read the selected processed file)"""
from __future__ import annotations

import sys

from . import build_kb
from .chatbot import Kordi

BANNER = (
    "Kordi - Baguio City environment assistant\n"
    "Every answer is copied word for word from the selected processed data file, with its line number.\n"
    "Type a question. 'more' shows the next closest passage. 'quit' exits.\n"
)


def show(bot: Kordi, answer, start: int = 0) -> None:
    if not answer.found:
        print(f"\nKordi: {answer.message}\n")
        return
    if answer.sections:
        print(f"\nKordi: {answer.entries[0].topic}")
        for e in answer.entries:
            print(f"\n[{e.category}]\n{bot.format(e)}")
        print()
        return
    print(f"\nKordi:\n{bot.format(answer.entries[start])}\n")
    if start + 1 < len(answer.entries):
        print("  (type 'more' for the next closest passage)\n")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if args == ["--rebuild"]:
        build_kb.main()
        return
    if args and args[0] == "--web":
        from . import web
        web.main(args[1:])
        return
    bot = Kordi()
    if args:
        for a in bot.ask_many(" ".join(args)):
            show(bot, a)
        return
    print(BANNER)
    answer, shown = None, 0
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in ("quit", "exit", "q"):
            break
        if question.lower() == "more":
            if answer and answer.found and shown + 1 < len(answer.entries):
                shown += 1
                show(bot, answer, shown)
            else:
                print("\nKordi: There are no more passages for that question.\n")
            continue
        answers = bot.ask_many(question)
        if len(answers) > 1:
            for n, a in enumerate(answers, 1):
                print(f"\n[{n}] {a.question}")
                show(bot, a)
            answer, shown = None, 0
            continue
        answer, shown = answers[0], 0
        show(bot, answer)


if __name__ == "__main__":
    main()
