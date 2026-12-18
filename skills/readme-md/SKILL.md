---
name: readme-md
description: Writes, updates, and reviews README files, checking every command, package name, and claim against the project before it goes in. Use when writing READMEs for open source, personal, internal, or config projects, when a README is stale or missing sections, or when the user asks what a README should contain. Not for CONTRIBUTING.md, CHANGELOG.md, CLAUDE.md, API reference docs, or docs sites.
license: MIT
argument-hint: "[task and project type]"
---

# READMEs That Hold Up

A README helps its reader only if what it says is true. Work out who reads it, gather facts from the project, and write only what you can show.

<instructions>

## User Input

**User request:** $ARGUMENTS

If the request line above has text, take the task (create, add, update, review) and the project type from it. If it is empty or still shows an unfilled placeholder, take them from the user's message. If neither gives the task, ask: "What README task are you working on?"

## Skill folder

Use `${CLAUDE_SKILL_DIR}` unless it is blank, unexpanded, or a bundled file is missing there. Then use the "Base directory for this skill" if it holds `references/standard-readme-spec.md`, else the folder two levels above the last match Glob lists for `**/readme-md/references/standard-readme-spec.md` in `~/.claude`, skipping `.trash`. That folder replaces `CLAUDE_SKILL_DIR` and anchors every relative bundled path. If nothing matches, draft from the Project Types table in this file and say the templates were not found.

## Ground rules

- **Nothing invented.** Commands, flags, versions, paths, requirements, and the license come from the project's files. Reasons, benefits, numbers, comparisons, roadmap items, and lessons come from comments, commits, docs, or the user. When no source gives one, ask once; with no answer, leave it out.
- **Nothing private.** Never copy a secret value: name the variable and where to get it. Read `.env.example`, not `.env` or credential files. Write `~/` or `<user>` instead of a real home path. In a README that is public or may become public, leave out internal hosts, private registries, and staff names and emails, and tell the user what you left out. If a tracked file holds a secret, tell the user where it is without repeating the value.
- **The author's text stays the author's.** In an existing README keep the wording, headings, order, and tone. Change only what the code contradicts or the user asked for, and never reshape it to a template.
- **Stop points.** Wait for the user's yes before you remove a whole section, rewrite most of an existing README, or run anything that installs, publishes, deploys, deletes, or writes to a network or a live system. If nobody can answer, skip that step and say so. Never commit, push, or publish as part of this skill.
- **A review changes nothing.** Report and propose; edit only when the user asks.

## Step 1: Find the README

Look for an existing README, in any case and extension, in `.github/`, the project's root, and `docs/`. GitHub shows the first one it finds in that order, so a new root file stays hidden behind `.github/README.md`. Also check the `readme` field in `pyproject.toml` or `Cargo.toml`. Edit the README in use. A request to "write" a README that already exists is an update.

With none, write `README.md` in the folder that holds the project's manifest, or in the subfolder the user names. With no project folder (for example, a Cowork session with nothing connected), ask for the facts and save it in the outputs folder.

## Step 2: Gather the facts

Read the manifest, the entry points and CLI parsing code, the test and CI files, `LICENSE`, and the current README before asking anything. Read the code itself, because usage strings and comments go stale too. Ask the user only what the files cannot answer.

**Updating or reviewing:** list every checkable claim in the README (commands, flags, imports, function names, paths, versions, environment variables, links, badge targets) and search the code for each. Then look for what was added since the README last changed. In a git repository, take the hash from the first command and use it in the second:

```bash
git log -1 --format=%h -- '<README path>'
git log --oneline <hash>..HEAD
```

Sort each claim into one of three groups:

| Group | What to do |
|-------|------------|
| Contradicted by the code | Fix it, or in a review propose the replacement text with the evidence |
| Confirmed | Leave it alone |
| Can't be confirmed or disproved (a system package, a hosted URL, a tip from experience) | Keep it and put it in a "please confirm" list in your reply |

## Step 3: Draft

Creating: pick the type in [Project Types](#project-types) and copy its template from the line after the `---` separator. Fill the placeholders and delete every section with nothing real to say. Adding a section: match the existing README's style, and borrow from the template only what the section should cover.

Keep it as short as the reader allows and link to longer docs. Follow the Standard Readme order only when the user asks for a Standard Readme compliant README.

## Step 4: Verify

Check the draft, or the replacement text in a review, then fix what fails and check again:

1. **Run the examples.** Read what a command does first. In a review, or when an example writes files, work on a temp copy of the project. Run usage examples and the test command when they stay local: no install, no network write, no deploy, no delete, output in a temp folder that you remove afterwards. Show real output, not expected output. When an example fails, document the form that works and report the bug to the user.
2. **Trace what you can't run** through the code, and list it in your reply as not run. The old README is never evidence for itself.
3. **Check who owns the package name.** Before writing or keeping a public registry install command, look the name up: `npm view <name> name version description repository.url`, or fetch `https://pypi.org/pypi/<name>/json`, or the registry's own page for other ecosystems.
   - It is this project: use the command.
   - Not found: the package is unpublished, so give the from-source steps.
   - Another project owns the name: readers would install a stranger's package. Leave the command out, give the from-source steps, and open your reply with the clash.
   - No network: keep the command out of a new README, and say the name was not checked.
   - Skip the lookup for a private package, because it would send an internal name to a public service.
4. **Check the rest.** Every local link and path exists. Every badge has a real workflow, published package, or license file behind it and names the right license. No `[placeholder]` or template note remains. Nothing breaks the ground rules above.

## Step 5: Report

Say where the README is and, for an update, what changed, quoting anything you removed. Then list only what applies: problems found in the project, claims to confirm, examples not run, details left out, and the questions only the user can answer. For a secret you found, give the file and the variable's name, never its value.

## Project Types

| Type | Reader | Must answer | Template |
|------|--------|-------------|----------|
| **OSS** (open source) | Someone deciding whether to use it | What it does and why, requirements, install, usage, where to get help, license | `assets/templates/oss.md` |
| **Personal** | Future-you, portfolio viewers | What it does, how to run it, what is interesting inside | `assets/templates/personal.md` |
| **Internal** | Teammates, new hires | Who owns it, how to run it, how to deploy it, what breaks | `assets/templates/internal.md` |
| **Config** | Future-you, confused | What each file does, how to extend it, what will surprise you | `assets/templates/xdg-config.md` |

Judge the type from the files and the request: a public package or a licensed public repository is OSS; dotfiles or tool settings with no build are Config; on-call, deployment, or private-registry details mean Internal; a side project or portfolio piece is Personal. Ask when the signals leave it unclear.

</instructions>

## Examples

<example>
**Task:** Create a README for a CLI the user is about to publish

**First draft (every command appears in the files, and two are still wrong):**
````markdown
# imgshrink
A powerful tool that cuts image sizes by up to 80%.

```bash
npm install -g imgshrink
imgshrink --quality 70 photos/
```
````

**What Step 4 found:**
- `npm view imgshrink` returned another author's package
- `imgshrink --quality 70 photos/` failed: the parser takes `70` as the folder. `imgshrink photos/ --quality 70` worked
- Nothing in the project supports "up to 80%"

**README:**
````markdown
# imgshrink
Shrinks the PNG and JPEG files in a folder and skips any it can't make smaller.

## Requirements
Node.js 20 or later

## Installation
```bash
git clone https://github.com/example/imgshrink
cd imgshrink
npm install
npm link
```

## Usage
```bash
$ imgshrink photos/ --quality 70
banner.png  412 KB -> 188 KB
logo.png    skipped (already smaller)
```
````

**Reply:** "The npm name `imgshrink` belongs to another project, so `npm install -g imgshrink` would install their code. Choose another name before you publish. Until then the README installs from source. I ran the usage example. I did not run the install steps. Flags before the folder break the parser, which is worth fixing."
</example>

<example>
**Task:** Review a README for accuracy

**README under review:**
````markdown
# sheetsync
Copies a Google Sheet to CSV.

```js
const { sync } = require("sheetsync");
await sync("SHEET_ID", "out.csv");
```

Sheets over about 50,000 rows time out, so split them first.
````

**Findings:**
1. `require` is out of date: the package is ESM-only (`"type": "module"` in `package.json`). Use `import { pull } from "sheetsync";`
2. `sync()` is now `pull()`: `src/index.js` exports only `pull`. Use `await pull("SHEET_ID", "out.csv");`
3. Missing: the `sheetsync watch` command, added after the README last changed (`bin` in `package.json`)

**Please confirm:** the 50,000-row limit. Nothing in the code confirms or contradicts it, so I would keep it.

The README is unchanged. Should I apply 1 to 3?
</example>

<example>
**Task:** Config folder README for future-you

````markdown
# tmux Config

> Last reviewed: 2026-10-15

tmux with a `C-a` prefix, key bindings in their own file, and plugins managed by TPM.

## What's Here
| Path | Purpose |
|------|---------|
| `tmux.conf` | Entry point, sources everything else |
| `conf/keys.conf` | All custom key bindings |

## How to Extend
- **Add a plugin:** append `set -g @plugin 'owner/repo'` to `tmux.conf`, then press `prefix + I`
- **Add a key binding:** put it in `conf/keys.conf`

## Gotchas
- `prefix + y` calls `xclip`, which nothing here installs
- Edits apply only after `tmux source-file tmux.conf` or a server restart
````

**Reply:** "The files don't say why you chose `C-a` or TPM, so I left the reasons out. Tell me and I'll add them. `conf/sync.conf` line 4 holds an access token: I kept it out of the README, and it should move out of the file."
</example>

## References

| File | Read it when |
|------|--------------|
| `references/style-guide.md` | Writing or reviewing the prose |
| `references/art-of-readme.md` | The user asks to shorten or reorder a long README |
| `references/make-a-readme.md` | Deciding whether an optional section (Support, Roadmap, Visuals, Project Status) earns a place |
| `references/standard-readme-spec.md` | The user asks for a Standard Readme compliant README |
| `references/standard-readme-example-minimal.md` | Same request, to see the smallest compliant layout |
| `references/standard-readme-example-maximal.md` | Same request, to see every optional section in place |
