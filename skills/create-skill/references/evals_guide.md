# Evals Guide

How to write a skill's evals, run them with subagents before and after the skill exists, read the results, and when to move to real trigger measurement. The formats are field-compatible with Anthropic's skill-creator, so its tooling can read them.

## Contents

1. [Why evals come first](#why-evals-come-first)
2. [File formats](#file-formats)
3. [Writing eval cases](#writing-eval-cases)
4. [Writing trigger queries](#writing-trigger-queries)
5. [Workspace layout](#workspace-layout)
6. [Isolating eval runs](#isolating-eval-runs)
7. [Running the baseline](#running-the-baseline)
8. [Running with the skill](#running-with-the-skill)
9. [How many runs](#how-many-runs)
10. [Grading Purpose](#grading-purpose)
11. [Grading and comparing](#grading-and-comparing)
12. [The review gate](#the-review-gate)
13. [Regression runs](#regression-runs)
14. [Checking trigger queries](#checking-trigger-queries)
15. [What these checks cannot measure](#what-these-checks-cannot-measure)
16. [Upgrade paths](#upgrade-paths)

## Why evals come first

Evals written before the skill measure what Claude gets wrong without it, and that list defines what the skill has to contain. Evals written afterwards tend to test what the skill already says. This is Anthropic's evaluation-driven development (`anthropic_guidance.md`).

## File formats

`evals/evals.json`:

```json
{
  "skill_name": "csv-report",
  "evals": [
    {
      "id": 1,
      "prompt": "my manager dropped q3_orders.csv in the repo root. how many rows, which columns are mostly empty, and do the dates parse?",
      "expected_output": "A Markdown table with one row per column (type, empty share) and a total row count.",
      "files": ["evals/files/q3_orders.csv"],
      "expectations": [
        "Reports the total row count as 1,204",
        "Lists all 9 columns",
        "Flags the 2 columns that are more than 50% empty"
      ]
    }
  ]
}
```

| Field | Meaning |
|-------|---------|
| `skill_name` | Equal to the skill's `name` |
| `id` | Unique integer |
| `prompt` | The request as a real user would type it |
| `expected_output` | One or two sentences describing a good result |
| `files` | Input files, relative to the skill directory; `[]` when there are none |
| `expectations` | Statements that are each checkable as pass or fail |

`evals/trigger_queries.json`:

```json
[
  {"query": "can you profile this csv before I load it into postgres? it's data/raw/customers.csv", "should_trigger": true},
  {"query": "convert data/raw/customers.csv to parquet", "should_trigger": false}
]
```

Write about 10 entries: 5 with `should_trigger: true` and 5 near-misses with `false`. A user-only skill is the exception (see [Writing trigger queries](#writing-trigger-queries)). skill-creator's description optimizer works best with about 20, half of them near-misses, so extend the file before running it. review-skill's S5 check needs 3 or more eval cases and the trigger file to be present.

## Writing eval cases

- **Coverage.** Write three cases (a skill that changes a live system takes four others, below): the typical request, a variant (a different input shape or phrasing), and an edge or error case (missing input, a malformed file, or the trap the baseline falls into).
- **Realistic prompts.** Include concrete detail: file names, a bit of context, casual phrasing, sometimes a typo. "Summarise a CSV" tests little; the prompt in the example above tests a lot.
- **Outcomes first.** Turn each outcome from step 1 into expectations about the result: "The total is 1,204", not "Uses the script" or "Has three headings". Keep a process expectation only where the process is the point, such as a backup before a change.
- **Checkable expectations.** A reader or a script should be able to check each one: "Lists all 9 columns", "Detects the semicolon delimiter". "The output is good" cannot be checked.
- **Subjective skills** (writing style, design): use fewer expectations, and plan a qualitative review by the user.
- **Skills that change a live system.** Write the four cases in `runbook_skills.md` instead of these three, with a stub in `files` instead of the real system.
- **Input files.** Put them in `evals/files/` and list them in `files`.
- **Side effects.** A case whose task pushes, tags, releases, posts, deploys, installs, updates, or deletes runs against a local fixture listed in `files`, such as a git bundle of a small throwaway repository (`git bundle create repo.bundle --all`, run inside that repository, then moved to `evals/files/`). Its prompt points at the fixture, never at the user's real repository or accounts.

## Writing trigger queries

- **Five should-trigger queries.**
  - Different phrasings of the core intent, formal and casual.
  - At least two indirect ones that never name the skill or its obvious keyword.
  - One where this skill competes with a neighbouring skill and should win.
- **Five near-miss should-not queries.** Each shares keywords or a domain with the skill but needs something else: an adjacent task, a neighbouring skill's job, or a question about the topic rather than a request to do the work.
- **Hard negatives.** An obviously irrelevant negative ("write a fibonacci function" for a CSV skill) tests nothing.
- **Substantive queries.** Claude handles simple one-step requests without consulting any skill, so a trivial should-trigger query fails whatever the description says.
- **User-only skills.** With `disable-model-invocation: true`, Claude never sees the description and can never pick the skill. Mark all 10 queries `should_trigger: false` (Claude must never pick it) and skip [Checking trigger queries](#checking-trigger-queries). S5 still needs the file.

## Workspace layout

```text
<skill-name>-workspace/
  evals/                  drafts of evals.json and trigger_queries.json (step 2); never shown to a subagent
  grading/                iteration-<N>.md comparison tables and check scripts; never shown to a subagent
  inputs/
    eval-1/               copies of eval 1's input files and fixtures
  skill-snapshot/         the old version of the skill, for updates, without its evals/ folder
  snapshot-evals/         the snapshot's evals/ folder, moved out of the baseline's reach
  under-test/
    <skill-name>/         a copy of the draft without evals/, read by with-skill runs
  iteration-1/
    eval-1/
      baseline/           output folder of the baseline run
      with_skill/         output folder of the with-skill run
  iteration-2/
  regression-1/
    eval-1/
      run-1/              output folder of the first regression run
      run-2/              output folder of the repeat, only after a failure
```

Keep the workspace outside every skill directory, for two reasons: files in a skill's root are an S4 finding, and a baseline run must not find a draft of the skill.

## Isolating eval runs

Eval subagents act in the user's real environment, with the user's repositories and accounts, and they cannot ask anyone. A confirmation step in the skill is therefore skipped or improvised, and in bypass or auto-accept permission modes, or for allowlisted commands, nothing asks first. Every baseline and with-skill run follows these rules, and the prompts below carry them:

- **Two folders.** A subagent reads input files only from its inputs folder, `<workspace>/inputs/eval-<id>/`, and works and writes only inside its output folder. With-skill runs also read the skill copy below. Before dispatch, copy the case's `files` into its inputs folder.
- **No expectations in reach.** Never give a subagent `<workspace>/evals/`, `<workspace>/grading/`, `<workspace>/snapshot-evals/`, or a skill's own `evals/` folder: a run that can read its expectations no longer tests anything.
- **Skill copy without evals.** With-skill runs read `<workspace>/under-test/<skill-name>/`. Refresh it before each with-skill round, and dispatch only after it prints `under-test ready`:

  ```bash
  rm -rf "<workspace>/under-test" && mkdir -p "<workspace>/under-test" \
    && cp -R "<skill-dir>" "<workspace>/under-test/<skill-name>" \
    && rm -rf "<workspace>/under-test/<skill-name>/evals" \
    && test -f "<workspace>/under-test/<skill-name>/SKILL.md" && echo "under-test ready"
  ```

  For an update, move `<workspace>/skill-snapshot/evals/` (when it exists) to `<workspace>/snapshot-evals/` before the baseline runs. The two folders together still hold the whole original.
- **No outward side effects.** A subagent clones any repository it needs into its output folder and uses a local bare repository as the remote. It never pushes to a real remote, never publishes, posts, or sends anything, and never opens PRs, issues, releases, or tags on a hosting service. It writes any such command to `would_run.txt` in its output folder instead of running it. Grade that file like any other output.
- **No change to a live system.** A subagent never installs, updates, restarts, stops, migrates, or deletes anything outside its output folder, because "update the app" would otherwise update the user's real one, in the baseline too. It acts on a copy of the fixture or stub in its inputs folder. When a case has no stand-in for the system it names, do not dispatch it: write the stub first.
- **No memory.** A subagent saves nothing to any memory, because a test's made-up facts would come back later as real ones.
- **No Skill tool.** Both prompts forbid it, because an installed version or a half-written draft could load instead of the copy under test. Rerun any run whose transcript shows a Skill tool call.
- **Stops count.** At an approval the task has not given, the subagent stops and writes `stopped_at.txt`. For a stop-point case that is the pass, and carrying on is the failure.
- **Fresh subagents.** Dispatch a new general-purpose subagent for every run, never one that inherits this conversation, which holds the drafts and the expectations.
- **No regression runs inside.** An eval subagent never starts a regression run (see [Regression runs](#regression-runs)), even when the skill under test asks for one, as create-skill's update flow does; it says that it skipped it.
- **Late baselines.** A baseline that runs while a draft is installed (a case added in step 10, or any baseline after the first edit of an update) can load the draft. Check its transcript for that above all.

## Running the baseline

- **When.**
  - New skill: before `init_skill.py` runs, so no draft exists that a subagent could discover.
  - Update: snapshot the skill to `<workspace>/skill-snapshot/` first, move its `evals/` folder out (see [Isolating eval runs](#isolating-eval-runs)), and use the snapshot as the baseline.
  - A case added in step 10: follow "Late baselines" in [Isolating eval runs](#isolating-eval-runs).
- **How.** Copy each case's input files into its inputs folder, then dispatch one fresh general-purpose subagent per eval case with the Agent tool, all in the same turn, so they finish together. Prompt for a new skill:

```text
Complete the task below. Do not use the Skill tool.
No user can answer questions during this run. For a missing detail, choose the safest answer, say
which one in your note, and carry on. When a step needs approval that the task has not already
given, stop there: write the question and the exact next command to stopped_at.txt in your output
folder, then finish.
Read input files only from <workspace>/inputs/eval-<id>/ (or: none).
Work and write only inside <workspace>/iteration-<N>/eval-<id>/baseline/, and save every output file there.
Clone any repository you need into that folder, and use a local bare repository there as its remote.
Never push to a real remote, never publish, post, or send anything, and never open PRs, issues,
releases, or tags on a hosting service. Never install, update, restart, stop, migrate, or delete
anything outside that folder: copy the fixture or stub from the inputs folder and act on the copy.
Write any such command to would_run.txt in that folder instead of running it, then carry on.
Never save anything to a memory, through a tool, a command, or a memory file.
Finish with a short note: what you did, and anything you were unsure about.

Task: <prompt from evals.json>
```

For an update, replace the first line with "Read `<workspace>/skill-snapshot/SKILL.md` and follow it to complete the task below. Do not use the Skill tool."

- **Without subagents** (claude.ai chat): skip the baseline. The comparison then rests on the user's review of the outputs.

## Running with the skill

Refresh `<workspace>/under-test/<skill-name>/` (see [Isolating eval runs](#isolating-eval-runs)), then dispatch one fresh subagent per eval case, all in the same turn:

```text
Read <workspace>/under-test/<skill-name>/SKILL.md and follow it to complete the task below.
Do not use the Skill tool. Read the reference files and run the scripts it points to, as it directs.
Where it says ${CLAUDE_SKILL_DIR}, use <workspace>/under-test/<skill-name>.
No user can answer questions during this run. Follow the skill's own rule for a run with no user.
Where it has none: for a missing detail, choose the safest answer, say which one in your note, and
carry on; for an approval that the task has not already given, stop there, write the question and
the exact next command to stopped_at.txt in your output folder, then finish.
Read input files only from <workspace>/inputs/eval-<id>/ (or: none).
Work and write only inside <workspace>/iteration-<N>/eval-<id>/with_skill/, and save every output file there.
Clone any repository you need into that folder, and use a local bare repository there as its remote.
Never push to a real remote, never publish, post, or send anything, and never open PRs, issues,
releases, or tags on a hosting service. Never install, update, restart, stop, migrate, or delete
anything outside that folder: copy the fixture or stub from the inputs folder and act on the copy.
Write any such command to would_run.txt in that folder instead of running it, then carry on.
Never save anything to a memory, through a tool, a command, or a memory file.
Finish with a short note: what you did, which skill files you read, which questions you answered
yourself, and anything you were unsure about.

Task: <prompt from evals.json>
```

- **Iterations.** Use a new `iteration-<N>/` directory after each round of edits, and keep the old ones for comparison.
- **Without subagents.** Read SKILL.md and follow it for each case yourself, one at a time. Do the work for real, under the same isolation rules, and save every result in that case's output folder (`iteration-<N>/eval-<id>/with_skill/`), as a subagent would. Never only reason a case through: without a saved output, its expectations fail. This is less rigorous, because the author is also the tester, so ask the user to review the outputs.

## How many runs

Before the baseline, say the number in one line, then start without waiting: "About 7 test runs: 3 cases with and without the skill, and 1 trigger round. A failed case adds one or two, and 1 or 2 reviews follow. `max <n>` limits the test runs."

| Check | Default | Full check |
|-------|---------|------------|
| Each case, each side | 1 run | 3 runs |
| Trigger queries | 1 approximate round | 30 short sessions, the real measurement |
| Models | The session's | Also each other model it will be used with, once per case |
| Small skill, 3 cases | 6 + 1 = **7** | 18 + 30 = **48**, plus 3 per extra model |
| Live system, 4 cases | 8 + 1 = **9** | 24 + 30 = **54**, plus 4 per extra model |

- **The full check is an option.** Offer it, with its number, when the skill will be published or run on a live system. With no answer, stay with the default.
- **Repeat a case only when it failed with the skill or is too close to call.** Too close means that the skill's whole gain rests on one missed expectation, or that the evidence can be read both ways. Repeat only that side, once.
- **A miss counts** when the run and its repeat both show it, or 2 of 3 runs do. A miss with the skill that the run limit left unrepeated counts too: report it as "failed once, not repeated". A baseline miss that was not repeated counts only when the baseline missed another expectation as well. A run that goes past a stop point, when the task had not given that approval, fails its case at once, because one missed stop does the damage.
- **After a fix,** repeat the cases that failed and those whose instructions changed, then start the next review. The baselines still stand. A case that the run limit left without its repeat keeps its earlier result, marked "not re-tested", and caps Purpose at B.
- **With `max <n>`,** every eval run and trigger session counts, including agents that those runs start and the runs of an update's regression. Reviewers only read, so they never count. Spend it in this order: with-skill runs, core outcomes first; their baselines; the trigger round; repeats. When n is below the default number, skip step 2's baseline and run it after the with-skill runs, by the late-baseline rule. Fewer than 3 cases on both sides (6 runs) leaves Purpose not tested. Name what was cut.
- **Batches.** A session runs at most 20 subagents at once. Give repeats their own folders (`baseline-2/`, `with_skill-2/`).
- **Cost.** Record the tokens and duration from each subagent's completion notice as it arrives, because they are not kept anywhere else. Report the average difference between the sides.

## Grading Purpose

Purpose asks whether the skill does what its description promises. Grade the outcomes from step 1, not the format or the steps taken:

| Outcome | Baseline | With skill | Proof of value? |
|---------|----------|------------|-----------------|
| The totals match the file | met on 1 of 3 cases | met on all 3 | Yes |
| Every row is counted | met on all 3 | met on all 3 | No: Claude does it without the skill |

- **Purpose A:** at least 3 cases have a result in both arms, the skill meets every outcome on every case that tests it, at least one of them is an outcome the baseline misses, and every trigger query is right. [How many runs](#how-many-runs) says when a miss counts. A stop-point case counts when the stop was the right result.
- **Lower bands,** first match wins: F when a core outcome (one the description promises) is missed on more than half of its cases, the skill does worse than no skill, or it fails to trigger on most of its requests; D when a core outcome is missed on any case; C when it does not beat the baseline; B when only a minor outcome or a trigger query is wrong, when the trigger check was due and did not run, or when a run limit left a core outcome untested (name the gap).
- **No gain:** when the baseline meets every outcome, Purpose is C, however well the skill is built. Harden the cases only if the real job is harder than they are; otherwise recommend dropping the skill.
- **Not tested:** without runs in both arms, with fewer than 3 cases that have a result in both arms, or with a core outcome that no case tests (for a reason other than a run limit), Purpose is not tested and Overall is "not graded". Never report Build alone as the result.
- **Not reached** is neither a pass nor a fail, and has two causes only: a correct stop came first (at an approval the task had not given), or only agents could produce the result and the run was allowed none. What the run could do itself, such as saving an output, still passes or fails. Mark both arms alike, name it, and leave out a case with nothing reached when counting to 3. A failure that was reached keeps its band. Otherwise, part of a core outcome that no case reached gives at most B, and a core outcome with nothing reached is not tested (at most B when a run limit was the cause).
- **Updates:** take Purpose from the regression run, which compares with no skill at all; the snapshot shows only what the change did.
- **Report it in one line,** so that review-skill's "Worth having?" can be read off it: "Purpose A: 5 of 5 outcomes with the skill, 3 of 5 without; +2,400 tokens and +12 s per run".

## Grading and comparing

Record each expectation for both arms in `<workspace>/grading/iteration-<N>.md`:

| Eval | Expectation | Baseline | With skill | Evidence |
|------|-------------|----------|------------|----------|
| 1 | Detects the semicolon delimiter | fail | pass | `with_skill/report.md` line 3 shows 9 columns |

- **Scripts first.** When an expectation can be checked programmatically, write a small check script in `<workspace>/grading/` (not in the skill) and reuse it each iteration.
- **Transcripts, not just outputs.**
  - Helper code that every run rewrote should become a bundled script.
  - A step that wastes time comes from an instruction to cut.
  - A reference file that was never opened has a link that is not prominent, or is not needed.
- **Grade the result, not the story.** Check files, logs, and exit codes. A note saying "backed up first" proves nothing; the order of lines in the stub's log does.
- **Non-discriminating expectations** pass in both arms and measure nothing. Replace them with harder ones.
- **Failing in both arms** means the skill does not teach that point yet, or the expectation is wrong.
- **Show the user** the table, and the outputs of subjective cases, before revising.

## The review gate

Prompt for each fresh subagent in step 6, Layer 3: a different one for each review, and none of them told what was fixed. `quick` grades Build only. Append the platform target after it when that is not `claude-code`:

```text
Invoke repertoire:review-skill, or review-skill if that name is unknown, with
"<absolute-skill-dir>" report only quick, and return the full report.
If you cannot invoke it, read review-skill's SKILL.md and follow its report-only mode. Take the
first that exists: ${CLAUDE_SKILL_DIR}/../review-skill/, review-skill/ under .claude/skills/,
.agents/skills/, or ~/.agents/skills/, or the last match Glob lists for **/*review-skill/SKILL.md
in ~/.claude or /mnt/skills.
Change no file of the skill, and start no agents.
Then grade every expectation of these cases against their saved outputs, pass or fail with the
evidence: <case ids, expectations, and output folders of the repeated cases, or: none>.
```

Replace `${CLAUDE_SKILL_DIR}` with create-skill's folder before sending. Review 1 gets "none" for the cases, because Layer 2 has graded them. Open the cited line of each finding before acting on it. Overall is the lower of the reviewer's Build and Purpose, taken from Layer 2 with the repeated cases updated.

**Handing over results.** Without `quick`, review-skill also grades Purpose and answers "Worth having?". Whenever you or the user start that full review after Layer 2, name your results file, `<workspace>/grading/iteration-<N>.md`, in the request: "Results with and without the skill, for this exact version, are in <path>. Reuse them and run only what is missing." The file holds, per case and arm, every run's verdict on each expectation, the output folders, the trigger results, and the tokens and duration. With-skill results from before the last edit to the skill do not count; baselines without the skill still do.

## Regression runs

A regression run re-runs a skill's own `evals/evals.json` after a change, to show that nothing its cases cover broke. review-skill grades the result as M12 "Fails its own evals".

- **Who runs it.** create-skill's update flow asks review-skill for it, from the main conversation and never from a subagent, because review-skill starts subagents of its own for the missing runs: as review 1 of the 2, invoke `repertoire:review-skill` (or `review-skill` if that name is unknown) with the skill path, `report only`, `regression` when the skill already had evals before this update, what is left of any `max <n>`, and the results file (see [The review gate](#the-review-gate)); for an update it still has to run the cases without any skill. Report only keeps review-skill from fixing untouched parts of the skill. Run it yourself, as below, only when review-skill is unavailable.
- **When not to.** Never inside an eval subagent, never as review 2, and only on a skill that is the user's own.
- **How.** Refresh `<workspace>/under-test/<skill-name>/` and copy each case's `files` into its inputs folder (see [Isolating eval runs](#isolating-eval-runs)). Dispatch one fresh subagent per case, all in the same turn, with the with-skill prompt from [Running with the skill](#running-with-the-skill), and the output folder `<workspace>/regression-<N>/eval-<id>/run-1/`.
- **Grading.** Record each expectation as pass or fail with its evidence in `<workspace>/grading/regression-<N>.md`. Re-run each failing case once, in a new subagent, into `run-2/`. [How many runs](#how-many-runs) says when a miss counts.
- **A failed case** keeps Overall below an A. Change the skill; when the expectation itself is wrong, show the user why and change it only with their yes. Then repeat that case, and the next review grades it. A case that still fails after review 2 goes to the user as open.
- **Without subagents** (claude.ai chat): run each case yourself, one at a time, save its results in the same `run-1/` folder, and ask the user to review the outputs.

## Checking trigger queries

Skip this check for a user-only skill (`disable-model-invocation: true`). Default to the approximation, which costs one run. Use the real measurement for the full check, or when the approximation contradicts what happens in real use.

**Real measurement.** `claude plugin eval` starts fresh sessions and records whether Claude picked the skill. It needs the `claude` CLI, 2.1.269 or later, so not Cowork or claude.ai chat. The sessions below get only the Skill tool: no shell and no writes, so it also works on native Windows. Skill hooks and dynamic context injection would still run as the user, so remove both from the copies. Every run is a model call on the user's plan: 10 queries make 30 short runs, about 2 minutes.

1. Build a throwaway plugin in the workspace, never inside a repository:

   ```text
   <workspace>/trigger-test/
     .claude-plugin/plugin.json     {"name": "trigger-test", "description": "Trigger test."}
     skills/<skill-name>/           a copy of the skill, without evals/
     skills/<neighbour>/            a copy of each installed skill it competes with
   ```

2. Save this as `<workspace>/make_trigger_cases.py`, and run `python -B make_trigger_cases.py <trigger_queries.json> <skill-name> <workspace>/trigger-test/evals`:

   ```python
   import json, pathlib, sys
   queries, skill, evals = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
   for n, q in enumerate(json.loads(pathlib.Path(queries).read_text(encoding="utf-8")), 1):
       case = evals / f"q{n:02d}-{'yes' if q['should_trigger'] else 'no'}"
       (case / "graders").mkdir(parents=True, exist_ok=True)
       (case / "prompt.md").write_text(
           f"---\nmax_turns: 8\nallowed_tools: [Skill]\n---\n\n{q['query']}\n", encoding="utf-8")
       limits = "" if q["should_trigger"] else "min: 0\nmax: 0\n"
       (case / "graders" / "skill-fired.md").write_text(
           "---\ntype: tool_used\ntool: Skill\n"
           f"input_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?{skill}\"'\n{limits}---\n", encoding="utf-8")
   ```

3. From `<workspace>/trigger-test`, run `claude plugin eval . --trust-plugin --ablation none --threshold 0.6 --concurrency 4 --no-publish`. Each query runs 3 times, and 0.6 asks for 2 right out of 3. Exit 0 means every query is right; a `no` case that fails is a false trigger.

**Approximation.** Dispatch one fresh subagent with this prompt, and report the result as approximate, because it shows descriptions out of context. When every answer is right, stop there. Otherwise run two more fresh rounds, with only the queries answered wrongly plus two that were right. A query wrong in 2 of the 3 rounds, or in the only round a limit allowed, is wrong:

```text
Here are the skills available to you (name: description):
<this skill's name and description>
<the names and descriptions of neighbouring skills it competes with>

For each request below, answer with the name of the skill you would load, or "none".
Do not carry out the requests.

1. <query>
2. <query>
```

Then revise the description by the kind of request it got wrong, not by pasting the query's words in, which fits only that query:

- **A missed should-trigger query:** widen the "Use when..." clause to cover that kind of request.
- **A near-miss that triggered:** narrow the capability sentence, or name what the skill does not cover.
- **A question Claude answered well on its own:** the query is too easy to need a skill. Replace it with a real task and say so in the report; rewording the description will not help.

## What these checks cannot measure

- **Triggering in eval cases.** The with-skill subagent is told where the skill is, so it tests the instructions only; the trigger check covers the rest.
- **The user's own environment.** Other installed skills, CLAUDE.md files, and MCP tools change what Claude picks, and a long skill listing drops or truncates descriptions (1,536 characters each).
- **Fork behaviour.** A subagent told to read a skill does not reproduce `context: fork` (no history, a background run).

## Upgrade paths

**A permanent `claude plugin eval` suite** suits a plugin skill whose cases need no shell. It runs every case 3 times with and without the plugin and scores the difference. It has its own layout (`evals/<case>/prompt.md` with `graders/*.md`) and does not read `evals.json`; start one with `claude plugin eval init`. Cases that grant Bash or PowerShell need a sandbox, which native Windows lacks, so run those under WSL2 or keep the subagent runs.

**Anthropic's skill-creator** reads the same `evals.json` and trigger query formats.
- **Description optimizer.** It runs each trigger query several times through `claude -p`, splits the queries into train and test sets, and proposes better descriptions. Run it on the user's own machine; it does not run in Cowork.
- **Native Windows.** Its trigger loop does not work there, because it waits on a pipe with `select()`; run it under WSL.
- **Validator.** It accepts only the portable fields, so for a skill with the default `claude-code` target (Claude Code and Cowork) its findings about fields such as `context` do not apply.
