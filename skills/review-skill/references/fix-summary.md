# Fix Summary

How reviews 2 and 3 of the fix loop run, what the fixing modes print at the end, and one full run. Grades follow `rules.md`.

## Reviews 2 and 3

Start the repeated cases first ("In the fix loop" in `mode-regression.md`; none with `quick`). Then dispatch one fresh general-purpose subagent, never a forked one, and for review 3 a different one from review 2. Do not tell it what was fixed, because that steers it to the fixes and away from what they broke:

```text
Read <review-skill folder>/SKILL.md and run steps 1 to 5 and 8 of its review procedure on
<target>, as Review Only with quick, graded for <platform target>. Change no file of the target,
and start no agents.
Then grade every expectation of these cases against their outputs, as "Grading and the re-run" in
references/mode-regression.md says: <case ids, expectations, and output folders, or: none>.
Return the Build grade, every finding with its file:line, quote, and fix, and a pass or fail with
its evidence for each expectation.
```

These reviews take no run from the budget, so a limit never cancels them. Open the cited line of each finding before acting on it. Put the case verdicts in `grading.md`, and grade Purpose from them and the reused results; a case left without a repeat is marked "not re-tested" there. With no subagent, do the same steps yourself and write "by this session" in the summary.

Overall is the lower of the reviewer's Build and that Purpose. Below an A, fix everything this review found and start the next one. Stop at an A, after review 3, or when only the author's answer or the run limit stands in the way.

## Fix summary format

Review + Auto-Fix appends this after the report; Auto-Fix prints the findings list and then this.

```markdown
## Fix summary

| Field | Value |
|-------|-------|
| Reviews | <2 or 3> of at most 3; stopped because: <an A, review 3 done, or only the author or the run limit stands in the way> |
| Review 2 | <by a fresh subagent, or by this session (reason)>: <grade, and what it found> |
| Review 3 | <the same, by a different subagent, or "not needed"> |
| Backup | <the printed path, or "not needed: tracked and clean in your own repository"> |
| Files changed | <file (before -> after lines)>, <added files> |
| Fixed | <IDs> |
| Still open | <ID: reason, and what it takes to reach an overall A>, or "none" |
| Build | <before> -> <after> |
| Purpose | <letter and the numbers behind it, or not tested (why)> |
| Overall | <the lower of the two, or not graded, purpose not tested> |
| Worth having? | <verdict: one-line reason> |
| Purpose runs | <the row format in mode-regression.md>, or <not run (reason)> |
| Style notes left as is | <IDs> (Style fixes were not requested) |
```

## Example: a finding that stays open, D to C

`release-notes` has a 7-step release workflow and triggers on "Use when the user asks to publish a release", so the request names the publish step and M13 does not apply. Before:

| ID | Where | Evidence |
|----|-------|----------|
| M3 | SKILL.md:40 | "Publish the package to the registry carefully." A fragile, irreversible step with no command |
| M4 | SKILL.md:34-41 | Ends in a publish, with no check before it or after it |
| m15 | SKILL.md:12, :20, :33, :41 | "NEVER skip the changelog", "ALWAYS use semver", "You MUST tag", "CRITICAL: bump the version", all without reasons |
| m4 | SKILL.md:8, :15, :27 | "release notes", "changelog", and "CHANGES file" name the same file, so Claude could write a second file |

Build before: 2 Major (M3, M4) and 2 Minor (m15, m4), so D ("2-3 Major").

The first review also ran the Purpose runs. Case 2 failed its first run and passed the re-run, so it is listed as flaky under advisory notes, not as M12. Its publish command went to `would_run.txt`, as the isolation rules require. The runs without the skill missed one expectation, twice.

All fixes in one go:

- M4: added a check on each side of the publish step and the way back: "Run the tests and show the version, the tag, and the new changelog entry; publish only when the tests pass. After publishing, run `git ls-remote --tags origin v<version>` and confirm the tag exists. A published version cannot be replaced: when it is broken, publish the next patch version."
- m15: rewrote the four directives in plain words with reasons, for example "Tag every release, because the deploy job builds from tags."
- m4: used "changelog" everywhere.
- M3: not applied. The exact publish command depends on the registry, and the skill does not say whether it is npm or PyPI. Inventing one would mislead Claude, so the reviewer asked the user: "Which command publishes the package: `npm publish`, `twine upload dist/*`, or another?"

Then a search for "publish", "tag", and "changelog" found no other line that states a changed rule.

Review 2: the fixes touched steps that all 3 cases use, so their with-skill side ran again, and a fresh subagent graded those outputs and Build. It found 1 Major (M3) and 0 Minor, so C ("1 Major"), and every expectation met. There is no review 3, because only the author can answer M3. Purpose is A, but the open M3 keeps Build at C, and Overall is the lower of the two.

```markdown
## Fix summary

| Field | Value |
|-------|-------|
| Reviews | 2 of at most 3; stopped because: only the author can answer M3 |
| Review 2 | by a fresh subagent: Build C, M3 still open, no missed outcome |
| Review 3 | not needed |
| Backup | not needed: tracked and clean in your own repository |
| Files changed | SKILL.md |
| Fixed | M4, m15, m4 |
| Still open | M3: needs the publish command; question sent to the user. With it in place, Build is A and so is Overall |
| Build | D -> C |
| Purpose | A: all 3 outcomes met on every case; without the skill, "the tag matches the published version" was missed on 1 of 3 |
| Overall | C |
| Worth having? | Keep: the repository's tags show regular releases, and only this skill knows its release steps, for 1,100 extra tokens a run |
| Purpose runs | ran: 3 of 3 cases (own evals), 2 passed, 1 passed on the re-run, 0 failed (M12); without the skill 7 of 8 expectations met, with it 8 of 8; cost per run +1,100 tokens, +4 s; trigger check (approximate) 10 of 10 queries right; runs used 12 of 18, cut: nothing; grading in /tmp/tmp.R8s5/grading.md |
| Style notes left as is | none |
```
