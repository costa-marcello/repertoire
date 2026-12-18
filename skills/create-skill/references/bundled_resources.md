# Bundled Resources

What goes into a skill directory beside SKILL.md, how to decide what to bundle, and the naming, path, and versioning rules that keep a skill working wherever it is installed, in Claude Code and Cowork alike.

## Contents

1. [Skill directory layout](#skill-directory-layout)
2. [Planning resources from use cases](#planning-resources-from-use-cases)
3. [scripts/](#scripts)
4. [references/](#references)
5. [assets/](#assets)
6. [evals/ and tests/](#evals-and-tests)
7. [Naming files](#naming-files)
8. [Privacy and paths](#privacy-and-paths)
9. [Skill folder fallback](#skill-folder-fallback)
10. [Versioning](#versioning)

## Skill directory layout

The skill root holds only these entries; review-skill ignores dotfiles:

- `SKILL.md`
- `LICENSE*`
- `scripts/`, `references/`, `assets/`
- `evals/`, `tests/`

Anything else in the root is an S4 Style note. Keep eval workspaces, reports, and build output in a separate directory.

## Planning resources from use cases

For each eval case or concrete request, ask two questions: how would Claude do this from scratch, and what did it have to rebuild or rediscover each time? The baseline transcripts from step 2 answer the second question directly. Code they repeat and facts they had to rediscover are exactly what to bundle.

**pdf-editor.** Request: "Rotate pages 2 to 4 of this PDF."
- Every run rewrites the same rotation code.
- Bundle `pdf-editor/scripts/rotate_pdf.py`.
- Low freedom: the operation is deterministic and fragile.

**frontend-webapp-builder.** Request: "Build me a todo app" or "Build me a dashboard to track my steps."
- Every run rebuilds the same HTML and React boilerplate.
- Bundle the template project `frontend-webapp-builder/assets/hello-world/`.
- Medium freedom: a preferred pattern exists, and the implementation varies.

**big-query.** Request: "How many users logged in today?"
- Every run rediscovers the table schemas and relationships.
- Bundle `big-query/references/schema.md`.
- High freedom: many valid queries, and context decides.

| Use case | Freedom | Resource | Typical contents |
|----------|---------|----------|------------------|
| Deterministic operations | Low | `scripts/` | Format conversion, validation, migrations |
| Boilerplate | Medium | `assets/` | Project templates, document templates |
| Domain knowledge | High | `references/` | Schemas, API docs, policies |

## scripts/

**When to bundle a script**
- The eval transcripts show the agent writing the same code in every run. For example, all three baseline runs wrote a CSV-sniffing helper. Write it once.
- The operation is fragile or has to be identical on every run: file-format edits, migrations, validation.
- A rule must hold every time (no change without a backup or an approval). The script checks it and refuses; `runbook_skills.md` splits the work between scripts and Claude.
- Running the computation is cheaper than describing it.

**When not to.** Skip a script for a one-line command that Claude writes correctly anyway.

**Contract** (review-skill M6, M10, m13):
- **Run or read.** SKILL.md says for each script either "Run ..." (only the output enters context) or "Read ... for ...".
- **Requirements.** SKILL.md names the packages the script needs and the install command (`python -m pip install pypdf`), instead of assuming them.
- **Non-interactive.**
  - Inputs come from arguments, flags, or environment variables, never `input()`.
  - Provide `--help`.
  - Put data on stdout and diagnostics on stderr.
  - Return meaningful exit codes, and keep the output size predictable.
- **Errors.** Catch specific exceptions, and print what failed and how to fix it. No bare `except:`, and no `except Exception: pass`.
- **Constants.** Comment each constant with the reason for its value.
- **Output encoding.** Use plain ASCII tags such as `[OK]` and `[FAIL]`, and write UTF-8 to stdout. Emoji crash under the Windows cp1252 console encoding when output is piped.
- **Invocation.** Write commands with `python`; use `python3` only where `python` is not on the path (on Windows `python3` is often the Microsoft Store stub). In Claude Code and Cowork, reference scripts through `${CLAUDE_SKILL_DIR}/scripts/`, behind the [skill-folder block](#skill-folder-fallback); `frontmatter_reference.md` covers the variants. Inside a script, find bundled files from `Path(__file__).resolve().parent`.
- **Output.** Write results to files and print their paths; never open a window, browser, or viewer. Cowork gives scripts no display, and the user collects files from the outputs folder (M11).
- **Network.** Disclose any network use, and its purpose, in SKILL.md (M10).
- **Local services.** A script that needs a local stdio MCP server or a `localhost` service states a fallback in SKILL.md, because a cloud Cowork session with no linked computer cannot reach them (M11).

**Paths in another project.** When SKILL.md names a file that belongs to the project the skill works on, put a placeholder for that project first: `<checkout>/scripts/build.py`. A bare `scripts/build.py` means the skill's own file, so quick_validate reports it as missing (M5).

## references/

- **Purpose.** Knowledge needed in only some runs: schemas, API docs, policies, detailed guides, long examples.
- **Links.** SKILL.md links each reference file directly and says when to read it. Do not build chains in which one reference sends Claude to another for essential content (m10).
- **Length.** A reference file over 100 lines gets a `## Contents` list within its first 30 lines (m9).
- **Large files.** For very large files, SKILL.md gives a grep pattern that finds the right section, so Claude reads only that part.
- **One home per fact.** Each fact lives in SKILL.md or in a reference file, not both. Duplicates drift apart and become contradictions (M5).
- **Variants.** When a skill supports several domains, give each variant its own file (one per cloud provider or framework), so Claude reads only the one it needs.
- **Teaching material.** Examples that use substitution tokens or injection syntax belong here, not in SKILL.md.

## assets/

Files used in the output and not read into context: templates, images, fonts, icons, boilerplate projects, sample documents to copy or modify. Ask the user for brand files or templates that only they have.

## evals/ and tests/

- **evals/**
  - It holds `evals/evals.json` (3 or more eval cases) and `evals/trigger_queries.json` (about 10 trigger queries), both written before the skill.
  - Input files go in `evals/files/`.
  - The zip from `package_skill.py` leaves out `evals/`; a plugin install carries the folder, which does no harm. `evals_guide.md` has the formats.
- **tests/** (optional) holds unit tests for bundled scripts. Using the standard library's `unittest` keeps them free of dependencies.

## Naming files

- **Descriptive names.** A filename says what the file contains: `api-endpoints.md`, `database-schema.md`, `rotate-pdf.py`. Avoid names such as `reference.md`, `notes.md`, or `utils.py`. Test: can someone tell the contents from the name alone?
- **One separator per skill.** Hyphens (`api-endpoints.md`) and underscores (`api_endpoints.md`) both work. Mixing them in one skill's reference files is S7. When updating a skill, follow the separator its existing files use.

## Privacy and paths

**Leave out:**
- user-specific absolute paths: home directories with a real user name, cloud-sync folders;
- real people's names, and company, department, or product names (`sanitization_checklist.md` covers public releases);
- an install location for the skill's own files, such as `~/.claude/skills/<skill-name>/` or `.claude/skills/<skill-name>/`. The skill may be installed per project, per user, or in a plugin, and Cowork never reads those folders (M11);
- secrets: read them from environment variables, not only from a home-directory dotfile (M11).

**Use:**
- `${CLAUDE_SKILL_DIR}/...` for the claude-code target (Claude Code and Cowork), and paths relative to the skill directory for the portable target, both behind the [skill-folder block](#skill-folder-fallback);
- generic placeholders (`<project-root>`, `<user>`, `your-company`);
- forward slashes, on Windows too (m11). Fenced blocks tagged `powershell`, `ps1`, `cmd`, or `bat` are exempt.

## Skill folder fallback

Claude Code fills in `${CLAUDE_SKILL_DIR}` when a skill loads. When a Cowork or claude.ai chat loads a skill and then moves to a cloud session, the skill can get a "Base directory for this skill" (and likely a `${CLAUDE_SKILL_DIR}`) that points at a folder that does not exist, such as `/mnt/skills/plugins/<plugin>:<skill>` ([claude-code#98790](https://github.com/anthropics/claude-code/issues/98790)), or a blank or unexpanded token; the plugin's files are still in the session, under `~/.claude/plugins/synced/`. So every skill that runs, reads, or copies a bundled file carries this block once in SKILL.md. Fill in the skill's name, a file two levels down that only this skill has (`scripts/<main>.py`, `references/<file>.md`, or `assets/<file>`), and what to do without the folder:

```markdown
Use `${CLAUDE_SKILL_DIR}` unless it is blank, unexpanded, or a bundled file is missing there. Then use the "Base directory for this skill" if it holds `<marker>`, else the folder two levels above the last match Glob lists for `**/<name>/<marker>` in `~/.claude`, skipping `.trash`. That folder replaces `CLAUDE_SKILL_DIR` and anchors every relative bundled path. If nothing matches, <fallback>
```

- **Where:** before the first step that uses a bundled file: a `## Skill folder` section, a `**Skill folder:**` bullet in an existing ground-rules list, or the opening paragraph of the first `## Step N` that needs it.
- **Fallback:** a degraded path that still finishes the task (web-only research, a formula instead of a script), or a clear stop with the reason. A forked skill never asks the user here (M2).
- **Exact token:** Claude Code rewrites only the literal `${CLAUDE_SKILL_DIR}`. A shell default such as `${CLAUDE_SKILL_DIR:-...}` is never rewritten, so Claude Code would take the fallback every time.
- **Not M11:** the search names no install location of the skill's own folder. Never shorten it to `.claude/skills/<name>/`, which is M11.
- **Sibling skills:** try `${CLAUDE_SKILL_DIR}/../<other-skill>/` first, then the last match Glob lists for `**/*<other-skill>/<a file only it has>` in `~/.claude`, then `/mnt/skills`. The `*` also matches the `<plugin>:<skill>` folder names that some sessions mount.

## Versioning

- **No history in SKILL.md.** Do not add a version-history section or version numbers to the body. History lives in git, in the repository CHANGELOG, and in plugin or marketplace manifests (`marketplace_update.md`).
- **Pinned dependencies.** m3 in `authoring_rules.md` covers package and model versions.
