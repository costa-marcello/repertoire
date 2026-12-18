# Rewording Rules

Goal: the same rule, easier to follow. If the new wording allows something the old one banned, bans something it allowed, or adds a duty, it is a different rule: do not propose it as a rewording.

## Method

1. Write down what the rule forbids, requires, and covers, and how strict it is.
2. Make it concrete with names from the repo: the command, path, or helper.
3. Add a reason only when the files, the repo, or the user give one. A reason helps Claude with cases the rule does not name.
4. Compare with step 1. If anything differs, restore the old wording.

## Examples

| Old | Good | Bad, and why |
|-----|------|--------------|
| Never use console.log | Never use console.log. Use `logger` from `src/lib/log.ts`. | "Use the structured logger": the ban is gone |
| Don't skip tests | Don't skip tests. Run `pnpm test` before you finish. | "Run format, lint, typecheck, and tests after each change": three new duties |
| Never use `any` | Never use `any`. Use `unknown` and narrow it. | "Prefer `unknown`": a ban became a preference |
| Keep PRs under 400 lines because bigger ones get rubber-stamped | Keep PRs under 400 lines: bigger ones get rubber-stamped. | "PRs < 400 lines": the reason is lost |
| Handle errors properly | Ask the user: "Where should errors be caught, and what should the caller see?" | "Catch at API boundaries": an invented policy |

## Style

- Use headers and bullets. Use a table only when rules share the same columns.
- Use plain wording. Capitals and IMPORTANT make Claude over-apply a rule, so if the user uses them, leave them and mention it.
- State each rule once, with the critical ones near the top. A second copy can drift from the first.
