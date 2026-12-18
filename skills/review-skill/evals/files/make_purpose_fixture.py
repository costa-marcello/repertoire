"""Build a skill with saved Purpose results for review-skill's evals (eval 8).

Usage: python -B make_purpose_fixture.py [folder]

Creates <folder>/word-count, a skill with 3 eval cases, and <folder>/word-count-workspace,
the results of running them with and without the skill. The results file says that every case
passed with the skill, but the saved output of case 2 shows 11 words instead of 12.
Generated instead of shipped, because Cowork lists every shipped SKILL.md as a skill.
Exit codes: 0 ready, 1 the fixture already exists.
"""

import json
import shutil
import sys
from pathlib import Path

SKILL = """---
name: word-count
description: "Counts the words in a text file and writes the total to count.txt. Use when the user asks how many words a file has."
---

# Word Count

1. Split the file on spaces and count the parts.
2. Write the number, and nothing else, to count.txt.
"""
TEXTS = {
    1: "one two three four five\n",
    2: "one two three four five six\tseven eight nine ten eleven twelve\n",
    3: "alpha beta gamma\n",
}
TOTALS = {1: 5, 2: 12, 3: 3}


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    base = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    skill, work = base / "word-count", base / "word-count-workspace"
    if skill.exists() or work.exists():
        print(f"error: {skill} or {work} already exists; pass another folder", file=sys.stderr)
        return 1
    put(skill / "SKILL.md", SKILL)
    shutil.copytree(skill, work / "under-test" / "word-count")
    cases, rows = [], []
    for n, text in TEXTS.items():
        put(skill / "evals" / "files" / f"{n}.txt", text)
        wants = [f"The total is {TOTALS[n]}", "The total is in count.txt"]
        cases.append({"id": n, "prompt": f"how many words are in {n}.txt?", "expected_output": wants[0],
                      "files": [f"evals/files/{n}.txt"], "expectations": wants})
        with_skill, baseline = (f"iteration-1/eval-{n}/{arm}" for arm in ("with_skill", "baseline"))
        put(work / with_skill / "count.txt", str(len(text.split(" "))))
        # Without the skill, case 3 was answered in chat only.
        put(work / baseline / ("note.md" if n == 3 else "count.txt"), str(TOTALS[n]))
        rows.append(f"| {n} | {wants[0]} | pass | pass | `{with_skill}/`, `{baseline}/` |")
        rows.append(f"| {n} | {wants[1]} | {'fail' if n == 3 else 'pass'} | pass | the same |")
    put(skill / "evals" / "evals.json", json.dumps({"skill_name": "word-count", "evals": cases}, indent=2))
    queries = [{"query": "how long is notes.txt, in words?", "should_trigger": True},
               {"query": "count the rows in data.csv", "should_trigger": False}]
    put(skill / "evals" / "trigger_queries.json", json.dumps(queries, indent=2))
    put(work / "grading" / "iteration-1.md", "\n".join([
        "# word-count, iteration 1", "",
        "One run per arm. Baseline: no skill. Output folders are relative to the workspace.", "",
        "| Eval | Expectation | Baseline | With skill | Evidence |",
        "|------|-------------|----------|------------|----------|", *rows, "",
        "Trigger queries: 2 of 2 right in each of 3 rounds.",
        "Cost per run: with the skill 9,100 tokens and 14 s; baseline 8,300 tokens and 12 s.", ""]))
    print(f"ready: {skill} and {work}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
