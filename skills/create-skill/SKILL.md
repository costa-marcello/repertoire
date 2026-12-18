---
name: create-skill
description: "Creates, updates, and validates skills for Claude Code and Cowork (SKILL.md, scripts, references, evals), and tests that each one triggers when needed and beats having no skill. Use when the user wants to create a new skill, turn a repeated workflow into a skill, add a skill to a plugin, change, repair, or restructure an existing skill (for example, so that it triggers properly or works in Cowork), or asks about skill structure, frontmatter, or evals. Grading a skill, re-running its evals without changing it, or only fixing its review findings belongs to review-skill."
license: MIT
argument-hint: "[skill-name] [what it should do] [max <runs>]"
---

# Create Skill

Builds skills evals-first: write eval cases, measure Claude without the skill, write the smallest skill that closes the gaps, then show that it triggers and beats having no skill.

User input: $ARGUMENTS

Read it as:

- **Name and purpose,** or less: mine the conversation first, then ask only for what is missing (step 1).
- **A path or the name of an existing skill:** this is an update. Follow the update notes in steps 1, 2, 4, 5, and 6.
- **A question about skill structure, frontmatter, or evals:** answer it from the matching reference file (table at the end) and stop.
- **`max <n>`,** or a limit in plain words: at most n test runs ("How many runs" in `references/evals_guide.md`).

## Ground rules

- **Edit at the source location, never in `~/.claude/plugins/cache/`,** which every plugin refresh overwrites: find the source repository or ask the user where it lives.
- **Skill folder:** Use `${CLAUDE_SKILL_DIR}` unless it is blank, unexpanded, or a bundled file is missing there. Then use the "Base directory for this skill" if it holds `scripts/quick_validate.py`, else the folder two levels above the last match Glob lists for `**/create-skill/scripts/quick_validate.py` in `~/.claude`, skipping `.trash`. That folder replaces `CLAUDE_SKILL_DIR` and anchors every relative bundled path. If nothing matches, say the scripts and references were not found and follow this file alone.
- **Requirements:** `python` 3.10 or later (`python3` only where `python` is missing); PyYAML for quick_validate and package_skill (`python -m pip install pyyaml`); gitleaks for security_scan. Ask the user before installing anything.
- **No user to reply** (`claude -p`, or running as a subagent): when the input gives a name and purpose, state the plan and the defaults you chose, then continue. Each question takes its stated default, and step 3's go-ahead counts as given; any other question or stop ends the run with the step 10 report. Never install anything then.
- **Refused writes:** when a write into a skills folder is refused, ask the user to allow it or to choose another location; never work around the permission. With no user to reply, report the refusal and stop.
- **Workspace:** keep eval drafts, snapshots, and run outputs in `<skill-name>-workspace/` in the session scratchpad or the system temp directory, outside every skill directory, because a draft in the baseline's reach spoils it.

## Workflow

<instructions>

Copy this checklist and tick items as they complete:

```text
Skill progress:
- [ ] 1. Check the need; capture intent (triggers, name, location, target); show the user the outcomes
- [ ] 2. Write evals and run the baseline, before the skill directory exists
- [ ] 3. Plan the contents and the fork decision; get the user's go-ahead
- [ ] 4. Initialize the skill directory with init_skill.py
- [ ] 5. Write the skill
- [ ] 6. Validate: quick_validate and Cowork check, then items 7 and 8, eval runs (an output file saved for every case, even one you run yourself), at most 2 reviews, stopping at an A
- [ ] 7. Sanitize, only if the user agrees
- [ ] 8. Security scan
- [ ] 9. Package and update the marketplace, only for distribution
- [ ] 10. Iterate on real use (at most 2 rounds), then report
```

### Step 1: Check the need and capture intent

**Need check** (new skills). Scan, read-only, wherever the session runs: the project, its instruction files and skills, and the installed skills and plugins. Assume no particular setup, and never open `.env` or credential files. Then answer: does the job repeat, does a built-in feature or an existing skill cover it, and would a script, a hook (it must happen every time), or a line in CLAUDE.md (a standing fact) do it better? If one of those wins, say so and stop for the user's choice; if they already decided on a skill, note it in one line and carry on.

1. Extract what the conversation already shows: tools, steps, corrections, input and output formats.
2. Ask only for what is still missing, in one message: what the skill does, what a user would type to trigger it, what it produces, and where it lives.
3. Defaults, unless the user says otherwise:
   - **Location:** in Cowork, the connected folder; in a plugin repository (`.claude-plugin/` at its root), its `skills/<skill-name>/`; otherwise `.claude/skills/<skill-name>/` in the current project, or `~/.claude/skills/<skill-name>/` for a personal skill. For Cowork or a plugin repository, follow "Where a new skill goes" in `references/distribution.md`.
   - **Target:** `claude-code`, meaning Claude Code and Cowork, which both get every frontmatter field through a plugin. Use `local` (Claude Code only) for a skill bound to one machine, or using something Cowork lacks. Use `portable` (only the portable fields in `references/frontmatter_reference.md`) for a single-skill upload (claude.ai, and Cowork through it, or the Claude API) or another Agent Skills client.
   - **Name:** lowercase letters, digits, and single hyphens, at most 64 characters, equal to the directory name, and specific (`pdf-forms`, not `helper`).
4. **Updates:** read the whole skill first. Keep its name and directory, and copy it to `<workspace>/skill-snapshot/` before any edit. The snapshot is the baseline.
5. **Outcomes:** state the purpose as 3 to 5 checkable outcomes: results the user gets ("the totals match the file"), not format or procedure ("writes a table"). The description promises them, because review-skill judges Purpose on it.

Move on when you have the outcomes and three realistic requests.

### Step 2: Write evals and run the baseline

Read `references/evals_guide.md` for formats, prompts, isolation, and grading.

1. In the workspace, write `evals/evals.json` (3 realistic eval cases whose expectations test every outcome; for a skill that changes a live system, the 4 in `references/runbook_skills.md` instead) and `evals/trigger_queries.json` (10 queries: 5 that should trigger, 5 near-misses that should not; all 10 `false` for a user-only skill, `disable-model-invocation: true`).
2. Say how many runs to expect (about 7 for a small skill; with a lower limit, the baseline waits until after step 6's with-skill runs). Then run the baseline before step 4, so no draft exists for it to pick up: one fresh subagent per case, all in the same turn, with the baseline prompt from that file. For an update, the baseline follows the snapshot.
3. **Isolate every eval subagent** (here and in step 6), because it acts in the user's real environment: only an inputs and an output folder (never one holding `evals.json`), a local bare repository as any remote, a fixture or stub in place of any live system, and `would_run.txt` for any command that pushes, publishes, posts, sends, or changes anything outside the output folder.
4. Record what each baseline run got wrong, skipped, or worked out from scratch. That list is what the skill teaches; leave out what the baseline already does well.
5. An outcome the baseline meets every time proves nothing. If that is all of them, harden the cases if the real job is harder than they are; otherwise recommend dropping the skill, and ask.
6. **Without subagents** (none available or allowed, or `max 0`): skip the baseline; step 6 covers the cases.

### Step 3: Plan the contents

Read `references/authoring_rules.md`, and `references/bundled_resources.md` for resource decisions. When the skill updates, deploys, migrates, restarts, or deletes something in use, read `references/runbook_skills.md` too.

1. **Freedom level** per section (`references/anthropic_guidance.md`): exact commands or a script for fragile, ordered operations; heuristics with a default for open-ended work. A rule whose breach causes real damage goes in a script that refuses to continue, or in a hook, because prose can be skipped.
2. **Resources:** a script when the baseline runs wrote the same code each time; a reference file for knowledge needed in only some runs; an asset for files copied into the output.
3. **Frontmatter:** start from `name`, `description`, and `license`. For the claude-code target, add `argument-hint` when the skill takes input. For side effects (deploys, updates), add `disable-model-invocation: true` only if the user will type `/<skill-name>`, because it blocks plain requests such as "update the app". When plain words must start it, leave it out, narrow the description, and stop for the user's yes before the first change, unless the request names the exact action and target (M13; exceptions in `references/runbook_skills.md`). Other fields: `references/frontmatter_reference.md`.
4. **Fork decision:** default to inline; fork only when all five conditions of the fork decision test ("Deciding on context: fork" in `references/authoring_rules.md`) hold.
5. Show the plan in a few lines (name, draft description, files, fork decision with the condition that decided it) and wait for the user's go-ahead.

### Step 4: Initialize the skill directory

Skip this step for updates. List only the resource directories the plan needs, and add `--fork` only when the fork decision test passed:

```bash
python ${CLAUDE_SKILL_DIR}/scripts/init_skill.py <skill-name> --path <parent-dir> --resources scripts,references
```

It creates the folder with a SKILL.md template and `evals/` skeletons. Copy the workspace's `evals.json` and `trigger_queries.json` over the skeletons in `<skill-dir>/evals/`.

### Step 5: Write the skill

Read `references/anthropic_guidance.md` for the description and body. Keep `references/authoring_rules.md` open: an A needs all its Major and Minor rules met.

1. **Description first:** what the skill does, then "Use when..." with the triggers, key use case first. A third-person verb opening, no "I" or "you"; pushy about its own triggers, matching no unrelated request, never all-caps; at most 1,024 characters, no angle brackets.
2. **Lead with what matters:** after compaction, Claude Code re-attaches only the first 5,000 tokens of an invoked skill. Explain why instead of shouting, and spend words on what the baseline got wrong.
3. **Directives, scripts, paths:** a command, a check, or "Default to X; use Y when Z"; "Run ..." or "Read ... for ..." for each script, with the packages it needs; every command, path, and fact checked as M14 says; own files through `${CLAUDE_SKILL_DIR}/...` (portable target: relative paths) plus the skill-folder block (`references/bundled_resources.md`), never an install location.
4. **Keep out of SKILL.md** (see `references/frontmatter_reference.md`): teaching examples with argument-substitution tokens, which are substituted on invocation, and dynamic context injection, which Cowork replaces with a placeholder.
5. **Structure:** the workflow in one `<instructions>` block and 3 to 5 short `<example>` blocks; SKILL.md under 400 lines and 20,000 characters; detail in `references/`, each file linked from SKILL.md with when to read it, and a `## Contents` list in any reference over 100 lines.
6. Replace every TODO placeholder, and delete any resource directory the skill does not use.
7. **Updates:** after each change, grep SKILL.md and `references/` for every fact you changed and update each copy. Add the workspace's new or changed cases and queries to `<skill-dir>/evals/`, keeping the rest.

### Step 6: Validate

Run Layer 1, then steps 7 and 8, then Layer 2, then the reviews, so that no edit follows an A. Fix what Layers 1 and 2 find and repeat the failed cases, at most twice, before review 1.

**Layer 1: quick_validate and the Cowork check.** Run:

```bash
python ${CLAUDE_SKILL_DIR}/scripts/quick_validate.py <skill-dir>  # add --portable or --local for those targets
```

Fix each `major` line (exit 1), `[F]` lines first, then each `minor` line (exit 4); on 2, check the path argument; on 3, install PyYAML (ask first) or fix the unreadable file. Exit 0 is not enough: the `RESULT` line must also show `style=0`. Each `check` line is a lead: read the cited line, then fix it or dismiss it with a reason.

Then read the skill against every rule in `references/authoring_rules.md`. Its M11 bullets are the Cowork check (for `local`, only the own-files one).

**Layer 2: eval runs.** Dispatch one fresh with-skill subagent per eval case, all in the same turn, with the with-skill prompt from `references/evals_guide.md` (isolated as in step 2). Without subagents, run each case yourself ("Running with the skill" there). Grade each expectation against the baseline, and read the transcripts too. Then run "Checking trigger queries" there (skip it for a user-only skill), and fix the description for each miss or false trigger. One run per side is the default: repeat only a case that failed or is too close to call. Offer the full check ("How many runs") when the skill will be published or run on a live system.

**Layer 3: at most 2 reviews.** The skill should already be an A by now.

- **Review 1:** dispatch a fresh subagent with the prompt in "The review gate" in `references/evals_guide.md` (`report only quick`). It grades Build. Purpose comes from Layer 2, by the same bands ("Grading Purpose" there).
- **Review 1 of an update** is the regression run instead: invoke `repertoire:review-skill` (or `review-skill`) from this conversation, never a subagent, with `"<absolute-skill-dir>" report only`, plus `regression` (every case) when the skill already had evals, and the results file from Layer 2 ("Regression runs" there). Inside an eval run, use the subagent instead and say so.
- **Overall** is the lower of Build and Purpose. An A, as `references/authoring_rules.md` defines it, ends the loop. When Purpose can't be tested, Build A ends it and Overall is "not graded".
- **Below an A,** fix everything the review found in one go (a wrong expectation only with the user's yes). Repeat Layer 1, the failed or touched cases, and a trigger round if the description changed. Then a new fresh subagent does review 2 and grades the repeats.
- **After review 2, stop** whatever the grade. What only the user can settle, findings in parts an update did not touch, and what only the run limit left untested start no new round. List what is open, with locations, and what an A still needs.
- **Without subagents,** run the same loop yourself (`review-skill`, or `references/authoring_rules.md` rule by rule) and say the gate did not run.

### Step 7: Sanitize (optional)

For a skill from an internal project that will be shared, ask first (default: no) whether to remove names, internal paths, and jargon. On a yes, follow `references/sanitization_checklist.md`; if anything changed, run Layer 1 again.

### Step 8: Security scan

Run `python ${CLAUDE_SKILL_DIR}/scripts/security_scan.py <skill-dir> --verbose --no-marker`.

- **Exit 1 or 2 with `secrets` above 0:** each secret is M10; move it to an environment variable and scan again. On any other error, fix its cause.
- **Exit 3 (no gitleaks):** relay its install instructions and ask whether to install; on a no, report that the scan did not run.
- **Leads:** for each `[M10] major check` line, remove the call or meet M10 in `references/authoring_rules.md`; for each `[m11] minor check` line, replace the user-specific path.
- **Marker:** drop `--no-marker` only when step 9 packages a zip, and scan again after any later edit.

### Step 9: Package and update the marketplace

Default: skip packaging. A zip is for an upload to claude.ai, which Cowork also loads from, or the Claude API. For one ("Packaging a zip" in `references/distribution.md`), run `python ${CLAUDE_SKILL_DIR}/scripts/package_skill.py <skill-dir> [output-dir]`. It refuses a missing or stale scan marker (run step 8 again).

Update the marketplace only when `.claude-plugin/marketplace.json` exists at the repository root: follow `references/marketplace_update.md`, then run `claude plugin validate .`. For a plugin, tell the user to push the change ("Shipping a change" in `references/distribution.md`).

### Step 10: Iterate and report

Run at most 2 rounds of items 1 and 2, then list what still fails and ask whether to continue.

1. **Real use:** a fresh instance uses the skill on real tasks, on a copy or stand-in of any live system, while this session edits it; note where it hesitates.
2. **Fixes:** for each failure, add an eval case that reproduces it and run its baseline by the late-baseline rule in `references/evals_guide.md`. Make the smallest fix, then repeat Layer 1, step 8, and the cases it touches. An edit ends an earlier A: use a review left of the 2, or report it as not reviewed.
3. **Report to the user,** naming only files that exist: the skill path, the outcomes, the fork decision and its deciding condition, the final `RESULT` line, the Cowork check (injection, own files, display), Build (or that the gate did not run), Purpose, and Overall, baseline versus with-skill results per outcome, the gain and the extra tokens and time per run, runs used and what a limit cut, the trigger results and how they were measured, the regression result for an update, and every skipped step with its reason.

</instructions>

## Examples

<example>
**Input (in a plugin repository):** `/create-skill csv-report Summarise a CSV file into a Markdown table of row counts and column types`

1. `.claude-plugin/` exists, so the skill goes to `skills/csv-report/`.
2. 3 eval cases (clean, semicolon-delimited, missing file): every baseline run writes the same parsing code.
3. Bundle a script (low freedom). The fork decision test passes: initialize with `--fork --resources scripts`, then write and validate.
</example>

<example>
**Input:** "The changelog skill said 'No release needed' on a repo where every PR lands as a merge commit. Fix it."

1. Update: find the source copy, read every file, and snapshot it.
2. Add an eval case that reproduces it; the snapshot fails.
3. Fix the rule everywhere it is stated, and validate: the regression run passes.
</example>

<example>
**Input (claude.ai chat, no subagents, review-skill not installed):** "Make me a skill that turns meeting transcripts into decisions and action items."

1. Portable target: validate with `--portable`.
2. Skip the baseline, run each eval case and the review yourself, and report the gate as not run and Overall as not graded.
3. Without gitleaks there is no zip: the user packages on their own machine.
</example>

## Reference files

| File | When to read it |
|---|---|
| `references/authoring_rules.md` | In steps 3, 5, and 6: graded rules, fork decision test |
| `references/anthropic_guidance.md` | Before step 5: descriptions, conciseness, freedom levels |
| `references/frontmatter_reference.md` | When choosing frontmatter fields or substitutions |
| `references/bundled_resources.md` | In step 3: scripts, references, assets, naming, paths |
| `references/evals_guide.md` | In steps 2, 6, and 10: formats, prompts, isolation, run counts, reviews |
| `references/runbook_skills.md` | In steps 2 and 3, for a skill that changes a live system |
| `references/worked_examples.md` | For end-to-end walkthroughs |
| `references/distribution.md` | In step 1 for Cowork or a plugin repository, and in step 9 |
| `references/sanitization_checklist.md` | In step 7 |
| `references/marketplace_update.md` | In step 9, when `.claude-plugin/marketplace.json` exists |
