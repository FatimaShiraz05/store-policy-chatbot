"""Measures the bot on questions.csv.

    python evaluate.py          # section search and "I don't know"
    python evaluate.py --ai     # also lets the local model write the answers (needs Ollama)

"dev" questions were used while building the bot. "test" questions were written
before they were first run and the bot was not tuned on them, so "test" is the honest number.
"""
import csv
import json
import re
import sys
import time
from pathlib import Path

import bot

HERE = Path(__file__).parent
rows = list(csv.DictReader((HERE / "questions.csv").open(encoding="utf-8")))
sections = bot.load()
titles = {s.title for s in sections}
assert all(r["expected"] in titles | {"none"} for r in rows), "unknown section name in questions.csv"

# The Roman Urdu version must contain exactly the same numbers as the English policy
for s in sections:
    assert s.urdu and sorted(re.findall(r"\d+", s.urdu)) == sorted(re.findall(r"\d+", s.text)), f"numbers differ in: {s.title}"
print(f"Roman Urdu versions: {len(sections)} of {len(sections)} have the same numbers as the English policy")

for part in ("dev", "test"):
    sub = [r for r in rows if r["set"] == part]
    counts = {"answerable": [0, 0], "not in the policies": [0, 0], "language": [0, 0]}
    misses = []
    for r in sub:
        got = bot.answer(r["question"], sections)
        first = got["sources"][0] if got["sources"] else "none"
        kind = "not in the policies" if r["expected"] == "none" else "answerable"
        ok = first == r["expected"]
        counts[kind][0] += ok; counts[kind][1] += 1
        counts["language"][0] += got["language"] == r["language"]; counts["language"][1] += 1
        if not ok:
            misses.append(f"    {r['question']!r}: expected {r['expected']}, got {first} ({got['score']})")
        if got["language"] != r["language"]:
            misses.append(f"    {r['question']!r}: language {got['language']}, expected {r['language']}")
    print(f"{part}: " + ", ".join(f"{k} {a} of {b}" for k, (a, b) in counts.items()))
    print("\n".join(misses))

if "--ai" in sys.argv:
    out = []
    for r in [r for r in rows if r["set"] == "test" and r["expected"] != "none"]:
        t = time.perf_counter()
        got = bot.answer(r["question"], sections, ai=True)
        out.append({"question": r["question"], "seconds": round(time.perf_counter() - t, 1), **got})
        print(f"\n[{got['mode']}, {out[-1]['seconds']} s] {r['question']}\n  {got['answer']}\n  {got.get('note', '')}")
    (HERE / "ai_results.json").write_text(json.dumps({"model": bot.MODEL, "date": time.strftime("%Y-%m-%d"), "results": out}, ensure_ascii=False, indent=1), encoding="utf-8")
