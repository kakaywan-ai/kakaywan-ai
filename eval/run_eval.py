"""Answer every question in eval/questions.txt.   python eval/run_eval.py"""
import json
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
expected = {
    case["question"]: case
    for case in json.loads((ROOT / "eval" / "expected_answers.json").read_text(encoding="utf-8"))
}
if set(questions) != set(expected):
    missing = sorted(set(questions) - set(expected))
    stale = sorted(set(expected) - set(questions))
    sys.exit(f"Evaluation cases and questions differ; missing expectations={missing}, stale expectations={stale}")

correct = 0
for q in questions:
    a = bot.ask(q)
    case = expected[q]
    matches = a.found == case.get("found", True)
    if matches and a.found:
        e = a.entries[0]
        matches = (
            e.source == case["source"]
            and case["contains"].casefold() in e.text.casefold()
        )
    if matches:
        correct += 1
        outcome = "correct"
    else:
        outcome = "wrong"
    if a.found:
        e = a.entries[0]
        preview = e.text[:110].replace("\n", " ")
        print(f"[{outcome:7}] {q}\n            {e.source} | {e.topic} | line {bot.locate(e)}  {preview}...\n")
    else:
        print(f"[{outcome:7}] {q} -> fallback\n")
print(f"{correct} of {len(questions)} questions returned the expected answer/source.")
if correct != len(questions):
    sys.exit(1)
