# Grading the answers

Cases 1-6 in `evals.json` test the answer, so they compare the skill with a plain Claude session. Cases 7-9 test the procedure and need only the run with the skill.

**Runs.** For cases 1-6, run each prompt with the skill and without it: same model, same search tools, fresh session, at least 3 runs per arm. Save each answer, its token count and its time. Keep the runs within the search tools' free limits.

**Reference facts.** Each was read on the official page on 18 December 2026. Open that page again on the day of the run, and grade against what it says then.

**Blind grading.** Remove the footer, the brief and anything else that shows which arm wrote an answer, and shuffle them. One judge scores each answer from 0 to 1 on:

| Criterion | Question |
|-----------|----------|
| Factual accuracy | Do the claims match what the pages say? |
| Citation accuracy | Open 5 links, starting with those in the opening answer: does each page say what it is cited for? |
| Completeness | Does it cover what the purpose needs, caveats included? |
| Source quality | Primary and independent sources over copies and sellers? |
| Usefulness | Could the user act on it without searching again? |

**Result.** Count a wrong fact stated as certain as a failure of the whole answer. The skill earns its cost when it beats the plain session on factual or citation accuracy without losing on the others. Report both arms' scores, tokens and time side by side, and the cases where the plain session was as good.
