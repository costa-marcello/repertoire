---
name: claudia-md
description: Audits, reviews, improves, reorganises, updates, and creates CLAUDE.md files and .claude/rules files, so Claude follows them better. Keeps the meaning of every user rule, previews each change, and backs files up before editing. Use when the user asks to audit, review, improve, split, or tidy a CLAUDE.md or its rules, to sync a CLAUDE.md with the codebase, to create one for a project, or to give subdirectories their own CLAUDE.md. Not for README files, system prompts, settings.json, or writing an AGENTS.md for other agents.
allowed-tools: Read, Glob, Grep
license: MIT
---

<!-- v2.0.0 | 2026-12-18 -->

# Claudia MD

A good CLAUDE.md holds only what Claude cannot work out from the repo, in words concrete enough to check, with no two rules in conflict. The file belongs to the user: improve how a rule reads, never what it means.

## Modes

| Mode | Asked for as | Result | Changes files |
|------|--------------|--------|---------------|
| **Audit** | "Audit my CLAUDE.md files" | Scores and the main issue for every file | No |
| **Review** | "Review this CLAUDE.md" | Full report on the files named | No |
| **Improve** | "Fix my CLAUDE.md rules" | Reworded, corrected, or removed lines | After a yes |
| **Refactor** | "Split up my CLAUDE.md" | Rules moved to a better place | After a yes |
| **Update** | "Sync CLAUDE.md", "Init CLAUDE.md" | File matches the codebase, or a new file | After a yes |
| **Generate** | "CLAUDE.md files for my packages" | New subdirectory files | After a yes |

Default to Review when the request names no mode. Claude Code 2.1.283 and later also has `/doctor prompt-audit`, which finds stale, outdated, and conflicting instructions across rules, skills, and commands. For an audit that wide, suggest the user runs it.

## Where It Works

Every mode works on files in a folder, in Claude Code and Cowork, with or without git or a shell.

- **Skill folder:** Use `${CLAUDE_SKILL_DIR}` unless it is blank, unexpanded, or a bundled file is missing there. Then use the "Base directory for this skill" if it holds `references/quality-criteria.md`, else the folder two levels above the last match Glob lists for `**/claudia-md/references/quality-criteria.md` in `~/.claude`, skipping `.trash`. That folder replaces `CLAUDE_SKILL_DIR` and anchors every relative bundled path. If nothing matches, work from this file and say the reference files were not read.
- **Project folder:** the current working directory in Claude Code; the connected folder in Cowork. With no connected folder in Cowork, ask the user to connect the one that holds the CLAUDE.md. If they attach a single file instead, work on it and save the result in the outputs folder.
- **User-wide files:** `~/.claude/CLAUDE.md` and `~/.claude/rules/` (in `$CLAUDE_CONFIG_DIR` instead when the user has set it). Cowork cannot read them, so say that they were skipped and offer to review a copy placed in the connected folder. When the user limits the work to one folder, leave them alone and say so. When the user names a stand-in folder for them, use only that.

## How Claude Code Loads These Files

Source: https://code.claude.com/docs/en/memory. Recheck it when behaviour does not match.

| File | Loads | After a compact |
|------|-------|-----------------|
| CLAUDE.md, `.claude/CLAUDE.md`, and CLAUDE.local.md in the working directory and above; `~/.claude/CLAUDE.md` | Every session | Project-root file reloaded |
| `.claude/rules/**/*.md` and `~/.claude/rules/**/*.md` without `paths:` | Every session | Reloaded |
| The same with `paths:` | When Claude reads or edits a matching file | Gone until the next match |
| CLAUDE.md in a subdirectory | When Claude reads or edits a file there | Gone until the next file there |
| `@path` import | With the file that holds it, so it saves no context. The path is relative to that file | Not stated in the docs |
| AGENTS.md | By default, only while no project CLAUDE.md or CLAUDE.local.md is in the working directory or above it. The "Project instructions" setting in `/config` can load both | Not stated in the docs |

- Never import a `.claude/rules/` file or a parent CLAUDE.md: they load anyway.
- A subdirectory's own CLAUDE.md stops Claude reading the AGENTS.md beside it, unless it imports it.
- The docs' size target is under 200 lines per CLAUDE.md, because long files reduce adherence. It is a target, never a reason on its own to cut or hide a rule.

## Rules for Every Change

1. **Keep the meaning.** Never change what a rule forbids, requires, or covers, or how strict it is. Keep a ban as a ban and add the alternative after it. Keep every safety rule, however obvious.
2. **Never invent.** Take a reason or a missing detail only from the files, the repo, or the user. When there is none, ask, or leave the rule as it is.
3. **Keep the loading.** An always-loaded rule stays always loaded unless the user agrees to the change for that rule (see Refactor).

Every mode that changes files drafts its text first and writes only in Step 8.

## Workflow

<instructions>

### Step 1: Find the files (every mode)

Glob the project folder for `**/CLAUDE.md`, `**/CLAUDE.local.md`, `**/.claude/rules/**/*.md`, and `**/AGENTS.md`, and the user-wide files for `CLAUDE.md` and `rules/**/*.md`. Skip `node_modules`, `dist`, `build`, `vendor`, `.git`, and `claudia-md-backups`. Stop at 50 files and say so.

Read the files in scope, plus every file that loads every session, because a conflict can sit in either. Note each file's line count, when it loads, and the total lines loaded every session.

### Step 2: Judge (Audit, Review, Improve, Refactor)

Score each file with [references/quality-criteria.md](references/quality-criteria.md), and check each rule for the issues below. Check commands and paths by reading `package.json`, the Makefile, `pyproject.toml`, and the files themselves. Run no project command.

| Issue | Sign | Proposal |
|-------|------|----------|
| **Conflict** | Two loaded rules disagree | Ask which one wins |
| **Duplicate** | The same rule in two loaded files | Keep one, in the place the user prefers |
| **Stale** | A command, path, or tool the repo no longer has | Correct it from the repo |
| **Vague** | Nothing to check ("write clean code") | Ask what it should mean; remove only on a yes |
| **Derivable** | Directory maps, dependency lists, or architecture overviews that the code shows | Offer removal; keep any gotcha or reason inside it |
| **Wrong import** | `@path` does not resolve, or the target loads anyway | Fix or drop the import |
| **Wrong mechanism** | A rule with no exceptions lives only in text | Suggest a hook or a `permissions.deny` rule, and keep the line. CLAUDE.md is guidance that Claude can miss |
| **Wrong place** | A multi-step procedure in an always-loaded file | Suggest a skill, and keep the text until it exists |

A bare or negative rule is not an issue. Suggest adding a reason only where an edge case could be misread.

### Step 3: Report (Audit, Review, Improve)

Give the score and grade per file, its issues with the line quoted, and the total loaded every session. Say that the score is this skill's own rule of thumb, not a measure of how well Claude obeys. Audit and Review stop here.

<example>
| File | Loads | Lines | Score | Main issue |
|------|-------|-------|-------|------------|
| ./CLAUDE.md | Every session | 88 | 74 (B) | `npm start` does not exist; the script is `dev` |
| .claude/rules/api.md | `src/api/**` | 31 | 92 (A) | None |
| ~/.claude/rules/git.md | Every session | 20 | 70 (B) | Conflicts with ./CLAUDE.md line 14 on squash merges |
</example>

### Step 4: Improve

1. Rewrite with [references/rule-quality-standards.md](references/rule-quality-standards.md).
2. Ask all open questions (missing reasons, vague rules, which conflict wins) in one message. Leave a rule as it is when the user does not answer.
3. Go to Step 8 with the drafts.

<example>
| | Text |
|---|---|
| Old | Never use console.log |
| New | Never use console.log. Use `logger` from `src/lib/log.ts`. |
| Why | The repo has one logger. The ban stays as it was. |
</example>

### Step 5: Refactor

1. Stop and say the file is well organised when it has none of these: over 200 lines, conflicts, duplicates, dense prose that hides rules, or rules for one part of the codebase that load everywhere.
2. Ask: "Is it deliberate that these rules load in every session?" If yes, keep all of them always loaded, fix only conflicts, duplicates, and order, and do not raise size again.
3. Otherwise propose a place for each block:

| The rule | Place |
|----------|-------|
| Applies to any task: behaviour, safety, approvals, tools, communication, workflow | Root file, or a rules file without `paths:`. Splitting tidies, but saves no context |
| Means nothing outside files that match a glob | Rules file with `paths:` |
| Means nothing outside one directory | CLAUDE.md in that directory |
| Personal, for every project | `~/.claude/rules/` |

4. Move the text word for word. Reword only through Improve.
5. Draft the plan and every new or changed file, and mark each rule that stops loading every session. Go to Step 8.

<example>
| Rule | From | To | Loading |
|------|------|----|---------|
| Validate bodies with the zod schemas | CLAUDE.md | `.claude/rules/api.md`, `paths: ["src/api/**/*.ts"]` | Every session → only when an API file is touched, and after a compact not until the next one |
| Never log access tokens | CLAUDE.md | Stays | Every session |
</example>

### Step 6: Update

1. Compare the file with the repo: package manager (from the lockfile), scripts and Makefile targets, paths, environment variable names (from `.env.example`, never `.env`), test and lint tools.
2. Propose corrections for what is wrong, and additions only for facts that pass the test in `references/quality-criteria.md`. Do not add directory maps or file lists.
3. When a user's rule contradicts the repo, report it and ask. Do not rewrite it.
4. With no CLAUDE.md:
   - If an AGENTS.md exists, say that Claude Code 2.1.277 and later reads it without a CLAUDE.md, so none is needed. If the user still wants one, or has asked for it to be written, make `@AGENTS.md` its first line and add only what AGENTS.md lacks.
   - Draft `CLAUDE.md` for the project folder from [references/templates.md](references/templates.md).
5. Sort the changes into additions, corrections, removals, and rules left alone. Go to Step 8.

### Step 7: Generate

1. List directories from Glob results, skipping build output, dependencies, and directories that already have a CLAUDE.md. Stop at 100 and say so.
2. Propose a file only for a directory with at least one fact that passes the test in `references/quality-criteria.md`: a trap, a constraint with its reason, or a required setting. Most directories need none. Say which were skipped and why.
3. If the directory has an AGENTS.md, skip the directory when no project CLAUDE.md exists at the root or above, because Claude already reads that AGENTS.md. Otherwise make `@AGENTS.md` the first line.
4. Draft each file from the subdirectory template in [references/templates.md](references/templates.md). Repeat nothing from the root file.
5. Go to Step 8 with the drafts.

### Step 8: Preview, then write (Improve, Refactor, Update, Generate)

1. **Send the preview as a message to the user.** Do this before any tool call that creates or changes a file, also when the user has already approved. A summary after writing is not a preview. The message holds:
   - the full text of each new file, in a code block under its path;
   - old and new text side by side for each changed line or rule;
   - every rule removed or moved;
   - the backup folder, when an existing file will change.

<example>
Nothing is written yet. One new file:

`src/payments/CLAUDE.md`
```markdown
# Payments

- Amounts are integers in cents. Floats lose money on refunds.
```

Skipped: `src/utils/` (nothing Claude can't see in the code).
</example>

2. **Get the yes.** End the message by asking for it, and wait. Go on without waiting only when the request already approved writing, and only for new files, corrected facts, and rules for which the user gave the new wording, its full meaning, or the order to move or remove them. A rule that would stop loading every session always needs its own yes.
3. **Back up.** Copy each existing file that will change to `claudia-md-backups/<YYYY-MM-DD-HHMM>/<relative path>.bak`, inside `.claude/` of the project (or inside `~/.claude/` for user-wide files). Use the shell's copy command, or Read and Write without a shell. Never overwrite an existing backup: if the folder is already there, add `-2` to its name, or the next free number. Keep the `.bak` ending and stay out of `rules/`, because every `.md` there loads as a live rule. Read the copy back, and go on only if it matches. If it cannot be written there, ask the user for another folder.
4. **Write** exactly the text shown in the preview. If it has to change, preview it again.
5. **Check.** Re-read each changed file. Confirm that every rule from the backup is present, or on the approved list of removals and moves. If one is missing, restore it from the backup. List each file written with its path, the backup folder, and how to undo. Suggest leaving the backup folder out of git.

### Step 9: Offer a test

After a change, offer to check that it helps: give the same small task to one fresh session with the old file and one with the new, in copies of the project, and compare which rules each followed. Run it only if the user says yes.

</instructions>

## References

| File | Read when |
|------|-----------|
| `references/quality-criteria.md` | Scoring a file, or deciding whether a fact belongs in one |
| `references/rule-quality-standards.md` | Rewording a rule |
| `references/templates.md` | Writing a new root, rules, or subdirectory file |
