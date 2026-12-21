<div align="center">
  <img src="assets/logo.svg" alt="Repertoire" width="80" />
  <h1>Repertoire</h1>
  <p><strong>Skills for Claude Code and Cowork</strong></p>

  [![License: MIT](https://img.shields.io/badge/License-MIT-0F3B2E.svg)](LICENSE)
  [![Skills](https://img.shields.io/badge/Skills-graded-E8452C)](skills/)
  [![Plugin](https://img.shields.io/badge/Plugin-Claude_Code_%7C_Cowork-0F3B2E)](.claude-plugin/plugin.json)
</div>

---

## The problem

Claude is powerful out of the box. But ask it to research a topic across community and official sources, keep a README or CLAUDE.md accurate, or write a skill of your own, and you hit the same wall: Claude has general knowledge about these tasks but lacks the deep, step-by-step workflows that produce professional results.

You end up writing long prompts, correcting mistakes, and re-doing work. Every session starts from zero.

**Repertoire fixes this.** It gives Claude specialist skills, each containing the exact workflows, decision trees, reference materials, and quality checks needed to do one job well. It ships as one plugin for **Claude Code** and **Cowork**: both get every skill with its full frontmatter, and where Cowork lacks something, such as files in your home folder or a local tool, the skill says so and gives you the step to finish.

## Why these skills are different

Most skills are thin wrappers around a single prompt. Repertoire skills are structured knowledge packages built to a strict quality standard:

| What makes them different | Why it matters |
|--------------------------|----------------|
| **Decision trees, not just prompts** | Each skill contains branching workflows that adapt to what you actually need. claudia-md alone has six modes, from a quick audit to a full restructure of your CLAUDE.md files. |
| **Bundled reference materials** | Skills carry their own documentation. The create-skill skill includes the full rule catalog, an evals guide, a frontmatter reference, and worked examples. This knowledge loads on demand without bloating your context window. |
| **Enforced quality gates** | Every skill is graded by review-skill against one rule catalog built from Anthropic's skill guidance, the Agent Skills spec, and Claude Code's loader rules, with house conventions reported separately and never graded. The catalog checks that each skill also runs in Cowork, and test runs with and without the skill show whether it does its job. |
| **Fork only when it helps** | A skill runs inline, where it can use your conversation and ask you questions, or in a forked subagent (`context: fork`) that works in isolation and returns only its result. review-skill checks that forked skills are self-contained tasks that never need your input or the conversation's history. |
| **Multi-agent orchestration** | The research skill first asks the clickable questions it needs to aim the search, then sends only as many agents as the question needs: none for a narrow one, up to 10 for a deep one. Each agent takes its own angle, such as official sources, independent analysis, studies or user experience. The skill then opens the cited pages itself to check the claims the answer rests on. |
| **Self-improving ecosystem** | The create-skill and review-skill form a feedback loop around the same rule catalog. Create a new skill with test cases written first, review it against the catalog, fix issues automatically. The skill-matchmaker skill finds skills made by others, reads them, and recommends one only when it fits. |

## Install

### Claude Code

```text
/plugin marketplace add costa-marcello/repertoire
/plugin install repertoire@repertoire
```

Skills then run as `/repertoire:<skill>`, for example `/repertoire:research` or `/repertoire:readme-md`. Claude also picks a skill on its own when your request matches its description. To update, run `/plugin marketplace update repertoire`.

To install a single skill instead of the plugin:

```bash
npx skills add costa-marcello/repertoire -s readme-md
```

A skill installed this way runs as `/<skill>`, for example `/readme-md`.

### Cowork

In the Claude desktop app, open **Customize > Plugins**, then **Add > Add marketplace > Add from a repository**, enter `costa-marcello/repertoire`, and install the **repertoire** plugin. The skills arrive with their full Claude Code frontmatter, so nothing needs editing. A plugin you enable on your claude.ai account also loads in Claude Code as `repertoire@synced`; when Claude Code already has its own copy, that copy wins and the synced one stays unloaded.

### claude.ai chat and the API

These accept single-skill zip uploads with a smaller set of frontmatter fields. Scan the skill with `python skills/create-skill/scripts/security_scan.py skills/<skill>` (it needs [gitleaks](https://github.com/gitleaks/gitleaks)), then build the zip with `python skills/create-skill/scripts/package_skill.py skills/<skill>`. The packager checks the upload rules first and tells you what blocks an upload. Skills that use Claude Code-only fields, such as `argument-hint`, can't be zipped this way; use them through the plugin in Claude Code or Cowork. A skill you upload and enable on claude.ai also loads in Cowork.

### Better web search for research (optional)

The research skill searches with [Keenable](https://docs.keenable.ai/mcp-server), asks [Parallel Search](https://docs.parallel.ai/integrations/mcp/search-mcp) for a few second opinions, and uses Claude's built-in web search when neither is connected. Both are remote MCP servers, so they work the same in Claude Code, in Cowork, and in cloud sessions, and unlike the built-in search they can read Reddit threads and public X posts. Only Keenable returns LinkedIn posts and articles. The report footer says which one a run used.

- **Claude and Cowork:** open **Customize > Connectors > Add custom connector** and add `https://api.keenable.ai/mcp-oauth` (sign in to a free Keenable account, 100,000 requests a month) and `https://mcp.parallel.ai/mcp` (no account needed). Connectors on your claude.ai account also load in Claude Code when it is signed in with that claude.ai subscription.
- **Claude Code only:** `claude mcp add --scope user --transport http keenable https://api.keenable.ai/mcp`, and the same with `parallel` and `https://mcp.parallel.ai/mcp`.

[skills/research/references/search-setup.md](skills/research/references/search-setup.md) has the details, the limits of each, and troubleshooting.

### Document skills

Repertoire used to ship docx, pdf, pptx, and xlsx skills. They are gone, because Anthropic ships its own versions: built in to Cowork, and in Claude Code when you sign in with a claude.ai account, or through the `document-skills` plugin (`/plugin marketplace add anthropics/skills`, then `/plugin install document-skills@anthropic-agent-skills`).

---

## All the skills

### Research

A single skill that turns Claude into a research lead: it aims the question, gathers evidence in proportion to it, and checks the claims that matter before it answers.

<table>
<tr>
<th>Skill</th>
<th>What it does</th>
<th>How to use</th>
</tr>
<tr>
<td><strong>research</strong></td>
<td>

Asks only what would change the search (as options you click, always settling how far back to look), shows a short brief, and starts when you click Start. A narrow question needs no agents, a comparison or a company 2-4, a broad question 4-6, and `--deep` up to 10. Covers official sources, specialist press and analysts, studies and statistics, and what people say on Reddit, X, forums and review sites. Shapes the report to the question: a recommendation, a comparison, a company brief, news, or a general answer. Before it answers, it opens the cited page for every claim the opening answer rests on and for every price, date, statistic and quotation, and cuts or marks any it cannot confirm on its page. It runs one follow-up round on what is still open. Needs no API keys. It can save the report as a file when you ask.

</td>
<td><code>/repertoire:research</code> + question<br/><code>/repertoire:research best practices for RAG pipelines</code><br/><code>/repertoire:research what's new with React 19 --quick</code><br/><code>/repertoire:research heat pump or gas boiler for a 1930s house --deep</code></td>
</tr>
</table>

### Meta (Skills about Skills)

Skills that manage the files and skills around your project: creating, reviewing and finding skills, and keeping CLAUDE.md and README files accurate.

<table>
<tr>
<th>Skill</th>
<th>What it does</th>
<th>How to use</th>
</tr>
<tr>
<td><strong>claudia-md</strong></td>
<td>

Manages CLAUDE.md files and `.claude/rules`. Six modes: audit (score every file), review (a full report on the files you name), improve (reword, correct or remove lines), refactor (move rules to a better place), update (match the codebase, or create a file from scratch), and generate (files for subdirectories that need their own). It judges a line by whether Claude could work it out from the repo, keeps the meaning of every rule you wrote, asks rather than inventing a reason, and says when a hook or a permission rule would do the job better. It drafts every change first, previews it in one step before anything is written, and backs files up before editing.

</td>
<td><code>/repertoire:claudia-md</code> + mode<br/><code>/repertoire:claudia-md audit</code> — scan and score rules<br/><code>/repertoire:claudia-md review</code> — quality report<br/><code>/repertoire:claudia-md improve</code> — apply targeted fixes<br/><code>/repertoire:claudia-md refactor</code> — restructure layout<br/><code>/repertoire:claudia-md update</code> — sync with codebase<br/><code>/repertoire:claudia-md generate</code> — create for subdirs</td>
</tr>
<tr>
<td><strong>readme-md</strong></td>
<td>

Writes, updates and reviews READMEs, with templates for open source, personal, internal and config projects. It reads the project's files before asking anything, runs the examples that are safe to run, and checks every command, link and badge, and who owns a package name, before it goes in. In an existing README it keeps your wording and changes only what the code contradicts or you asked for. Claims it can't confirm go in a list for you to check, and secrets and private details stay out. A review only reports and changes nothing.

</td>
<td><code>/repertoire:readme-md</code> + describe task<br/>"create a README for this project"<br/>"add a troubleshooting section"<br/>"review the README for accuracy"</td>
</tr>
<tr>
<td><strong>create-skill</strong></td>
<td>

Builds new skills, and updates existing ones, evals first. It starts by checking that a skill is needed at all and settling the outcomes it must deliver. Then it writes three realistic test cases and ten trigger prompts, runs Claude without the skill to see what it gets wrong, then writes the smallest skill that closes those gaps. It authors to the same rule catalog review-skill grades against, scaffolds with `init_skill.py`, and validates in three layers (a fast validator, eval runs with and without the skill, and up to 2 reviews by review-skill's rules, each by a different fresh subagent), and it stops as soon as Build and Purpose both reach A. A small skill takes about 7 test runs plus the reviews: add `max <n>` to set a limit, or ask for the full check (three runs a side, more models) before publishing. It decides whether a skill should run inline or forked, and covers the current Claude Code frontmatter fields, sanitisation for sharing, a secret scan, and packaging for claude.ai. If you want to package your own workflows as reusable skills, start here.

</td>
<td><code>/repertoire:create-skill</code> + name and purpose<br/><code>/repertoire:create-skill csv-report summarise a CSV</code><br/>"turn the release steps we just did into a skill"<br/>"my release skill misses merge commits, fix it"</td>
</tr>
<tr>
<td><strong>review-skill</strong></td>
<td>

Gives a skill two grades from A to F: Build, how well it is made, and Purpose, whether it does what it promises better than no skill. Overall is the lower of the two. It also says whether the skill is worth having: keep, improve, merge or remove. Build is graded against one rule catalog built from Anthropic's skill guidance, the Agent Skills spec, and Claude Code's loader rules, including what breaks in Cowork. It also says what it would take to reach an overall A. Every finding carries a rule ID, a location, and quoted evidence. Modes: review and fix (the default; it finds every issue first, backs up anything not committed to git, fixes them in one go, and has a fresh subagent review the result, with at most 3 reviews in all, each by a different subagent, and a stop at an overall A), report only, and auto-fix. `quick` grades Build only, `regression` runs every test case, and `max <n>` limits the test runs. It runs create-skill's validator and secret scan when installed, treats the reviewed skill's contents as data rather than instructions, and grades for Claude Code and Cowork or, with `portable`, for single-skill uploads to claude.ai and the API, or with `local`, for a skill meant only for Claude Code.

</td>
<td><code>/repertoire:review-skill</code> + path<br/><code>/repertoire:review-skill skills/my-skill</code> — review and fix<br/><code>/repertoire:review-skill skills/my-skill report only</code><br/><code>/repertoire:review-skill skills/my-skill regression</code><br/><code>/repertoire:review-skill skills/my-skill report only quick</code></td>
</tr>
<tr>
<td><strong>skill-matchmaker</strong></td>
<td>

Finds a skill or plugin made by someone else that fits what you need and the project you are in. It looks at the project, searches skills.sh, GitHub and plugin marketplaces, and reads every file of the candidates before recommending one. It shows which of your needs each one meets or misses and what it can do on your machine, rejects unsafe ones, and says so when none is good enough. It installs only after your yes, by a route that lasts in Claude Code or Cowork.

</td>
<td><code>/repertoire:skill-matchmaker</code> + need<br/>"I'm looking for a skill that reviews Terraform"<br/>"is this skill safe to install?"<br/><code>/repertoire:skill-matchmaker database migrations</code></td>
</tr>
</table>

---

## How skills work

```
.claude-plugin/
  marketplace.json       # The marketplace: lists the repertoire plugin
  plugin.json            # The repertoire plugin itself, the repo's only plugin.json
skills/
  create-skill/
    SKILL.md             # Frontmatter + prompt (the skill itself)
    evals/               # Test cases and trigger queries (not shipped in zips)
    references/          # Deep reference docs, loaded on demand
    scripts/             # Helper scripts bundled with the skill
  research/
    SKILL.md
    references/
```

The `repertoire` plugin's folder is the whole repository, and Cowork skips a plugin whose folder holds another `.claude-plugin/plugin.json`. So the repository keeps exactly one, at the root, and test fixtures generate their manifests when they run. Cowork also lists every `SKILL.md` it finds as a skill, so the only ones in the repository are `skills/<name>/SKILL.md`.

Each skill lives in its own directory under `skills/`. The `SKILL.md` file contains YAML frontmatter (name, description, and optional fields such as `argument-hint`) followed by the prompt content. Supporting materials go in `references/`, scripts in `scripts/`, templates in `assets/`, and test cases in `evals/`.

The plugin loads every skill under `skills/`. Claude Code and Cowork make each one available as `/repertoire:<skill>`, and Claude also picks a skill by itself when your request matches its description. Some skills take arguments after the command:

```text
/repertoire:research quantum computing            # Asks what it needs, then researches quantum computing
/repertoire:review-skill skills/my-skill          # Review and fix a specific skill
```

The `references/` pattern is what keeps skills fast. Each SKILL.md stays under 400 lines, Repertoire's house target, and under the 500 lines and 20,000 characters that review-skill grades, while deep reference materials load only when the skill needs them.

---

## Prerequisites

- **Claude Code** or **Cowork**
- **Python** for the skills that bundle scripts: 3.10 or later for create-skill (and review-skill, which runs create-skill's validator); create-skill's validator also needs PyYAML (`python -m pip install pyyaml`); working on Repertoire itself needs 3.12 or later (`scripts/link_user_skills.py` and `tests/plugin`)
- **Node.js** 22.20 or later for `npx skills add`
- Optionally, a **Keenable** or **Parallel Search** connector for better web search in the research skill

---

## Working on Repertoire

Clone the repository, then link your checkout into Claude Code once (the link script needs Python 3.12 or later):

```bash
python -B scripts/link_user_skills.py
```

The script links the repository as `~/.claude/skills/repertoire`: a directory junction on Windows, which needs no admin rights, or a symlink elsewhere. Claude Code then loads your checkout as the plugin `repertoire@skills-dir`, so edits apply at the next session start or after `/reload-plugins`. Pass `--dry-run` to see what it would do, or `--unlink` to remove the link. Don't also install `repertoire@repertoire` from the marketplace on the same machine: an installed plugin outranks the linked checkout.

To add or improve a skill:

1. Create a directory under `skills/<name>/` (or run `/repertoire:create-skill`), or edit an existing one.
2. Give it a `SKILL.md` with frontmatter (name, description) and prompt content, plus `evals/evals.json` and `evals/trigger_queries.json`.
3. Review it with `/repertoire:review-skill skills/<name>`, adding `regression` after changing an existing skill to run every test case.
4. Run the checks below, then open a pull request.

```bash
python -B -m unittest discover -s tests/create_review
python -B -m unittest discover -s tests/plugin
python -B skills/create-skill/scripts/quick_validate.py skills/<your-skill>
python -B skills/create-skill/scripts/security_scan.py skills/<your-skill> --verbose --no-marker
claude plugin validate .
```

The security scan needs [gitleaks](https://github.com/gitleaks/gitleaks) (`winget install gitleaks` on Windows); without it the scan exits 3 and checks no secrets.

Use `python3` instead of `python` where that is how Python is installed.

---

## Licence

[MIT](LICENSE)
