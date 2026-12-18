# Templates

Use only the sections that have content that passes the two questions in `quality-criteria.md`. Leave the others out.

## Contents

1. [Project root](#project-root)
2. [Monorepo root](#monorepo-root)
3. [Rules file](#rules-file)
4. [Subdirectory](#subdirectory)

## Project root

```markdown
# <Project name>

<One line: what it is>

## Commands

- Install: `<command>`
- Test: `<command>`; one file: `<command>`
- Lint and typecheck: `<command>`

## Rules

- <Rule from the user, with its reason when known>

## Gotchas

- <Trap, required setting, or misleading code>
```

- With an AGENTS.md, put `@AGENTS.md` on the first line, above the title, and repeat nothing from it.
- With no known rules or gotchas, leave those sections out and ask the user: "What have you had to correct Claude on twice?"

## Monorepo root

The project root template, plus the workspace commands (how to build or test one package) and any build order between packages. Package facts go in the package's own file.

## Rules file

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# API rules

- Validate request bodies with the zod schemas in `src/api/schemas/`.
- Add every new endpoint to `openapi.yaml`: CI fails without it.
```

Leave the frontmatter out when the rules apply to any task. For files in `~/.claude/rules/`, the globs are relative to the session's working directory.

## Subdirectory

```markdown
# Payments

Stripe subscriptions and one-time payments.

- Pass an idempotency key on every call that creates or changes an object, so a retry never charges twice.
- Webhooks need `STRIPE_WEBHOOK_SECRET`. Without it every event is rejected.
```

A few lines are normal. List a file only when its name misleads.
