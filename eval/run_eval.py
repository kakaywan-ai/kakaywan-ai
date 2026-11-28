"""Answer every question in eval/questions.txt.   python eval/run_eval.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
for stream in (sys.stdout,):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

from kordi.chatbot import Kordi  # noqa: E402

bot = Kordi()
questions = [q.strip() for q in (ROOT / "eval" / "questions.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
found = 0
for q in questions:
    a = bot.ask(q)
    if a.found:
        e = a.entries[0]
        found += 1
        preview = e.text[:110].replace("\n", " ")
        print(f"[answered ] {q}\n            {e.id}  line {bot.locate(e)}  {preview}...\n")
    else:
        print(f"[fallback ] {q}\n\n")
print(f"{found} of {len(questions)} questions answered from the dictionary.")
