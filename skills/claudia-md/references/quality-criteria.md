# Quality Criteria

The points and bands are this skill's own rules of thumb. The tests behind them come from the Claude Code docs: https://code.claude.com/docs/en/memory and https://code.claude.com/docs/en/best-practices.

## What belongs in the file

Ask two questions about each fact:

1. Could Claude find this by reading the code?
2. Would it actually go and look?

If both are yes, leave it out.

| Belongs | Does not |
|---------|----------|
| Exact test, lint, and typecheck commands, and how to run one test file | Directory maps, dependency lists, architecture overviews |
| Misleading code: a pattern that new code must not copy, a folder that only looks unused | What a class or file does, when its name says it |
| Decisions and their reasons, which the repo does not record | Generic advice ("write tests", "use clear names") |
| Required settings, ordering, and other traps | One-off fixes |
| Anything the user has corrected twice | Text copied from the README |

A rule the user wrote is not a fact to filter. Keep it, even when Claude would probably do it anyway.

## Score (100 points)

| Criterion | Points | Full marks |
|-----------|--------|------------|
| Earns its place | 20 | Every fact passes the two questions |
| Clear enough to check | 20 | A reader can tell whether each rule was followed |
| Consistent | 20 | No conflict or duplicate in this file or with any other loaded file |
| Current | 15 | Every command, path, and tool exists |
| Ways to verify work | 15 | Exact test, lint, and typecheck commands that the repo has |
| Right place and mechanism | 10 | Imports resolve, scoped rules are scoped, always-needed rules always load |

For each criterion give full marks with no issue, about three quarters with one or two small ones, half with several, and 0 when most of the file fails it.

- **Not applicable:** mark "Ways to verify work" N/A in user-wide files, CLAUDE.local.md, rules files, and subdirectory files that have no commands of their own. Rescale: points earned / points available x 100.
- **No deduction** for a bare rule, a negative rule, a missing architecture section, or rules the user keeps always loaded on purpose.
- **Over 200 lines:** report it under "Earns its place" and deduct only for lines that fail the two questions.

**Grades:** A 90-100, B 70-89, C 50-69, D 30-49, F 0-29. When Current scores under half its points, give at most C, because wrong commands and paths mislead every session.
