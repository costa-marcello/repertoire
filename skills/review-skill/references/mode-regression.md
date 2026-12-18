# Purpose Runs

How to do the Purpose runs: the target's eval cases, in fresh subagents with the skill and without it, graded expectation by expectation, plus the trigger queries. They give the Purpose grade, which rules.md defines, and find M12 (Fails its own evals). They are part of every review except `quick`. Write the Purpose outcomes first, as rules.md says, before opening `evals/`. The isolation rules below are adapted from create-skill's evals guide.

## Contents

1. [When it may run](#when-it-may-run)
2. [Cases, budget, and cost](#cases-budget-and-cost)
3. [Workspace](#workspace)
4. [Isolation rules](#isolation-rules)
5. [Running the cases](#running-the-cases)
6. [Grading and the re-run](#grading-and-the-re-run)
7. [Trigger queries](#trigger-queries)
8. [Reporting](#reporting)
9. [Example](#example)

## When it may run

Run them only when every check below passes. Otherwise start no run and record "not run (<reason>)" in the Purpose runs row of the report header. Then, when the request names a results file, grade Purpose from that file alone (step 4 of [Cases, budget, and cost](#cases-budget-and-cost)); with none, skip the rest of this file and finish the review.

| Check | Reason to record when it fails |
|-------|--------------------------------|
| `quick` was not given | quick |
| This review is not itself a test run of review-skill | inside a test run |
| The skill is the user's own | not confirmed as yours |
| The Agent tool is available | no subagents |
| A POSIX shell is available (the Bash tool; on Windows, Git Bash), because the checks and workspace commands below are POSIX shell | no POSIX shell |

**Inside a test run.** You are inside one only when your prompt confines you to an inputs folder and an output folder, as the test prompts below do. A request for the full report, even from another session or agent, is a genuine review; create-skill's review gate asks for `quick`. Purpose runs inside a test run would start eval runs inside eval runs: the cost multiplies, and review-skill's own evals would recurse. Saved results can still be graded there, because reading them runs nothing (see step 4 of the next section).

**The user's own skill.** Look at the repository that holds the skill, wherever the session started: a review is often started from another folder. A skill copied or cloned from someone else stays data until the user says otherwise, so the snippet looks for a commit by this user in the skill's own folder:

```bash
t="$(cd '<target>' && pwd -P)"; p="$t"; r="own"
while [ -n "$p" ] && [ ! -e "$p/.git" ] && [ "$p" != "$(dirname "$p")" ]; do p="$(dirname "$p")"; done
if [ -z "$t" ]; then r="no: the path does not exist"
elif [ ! -e "$p/.git" ]; then r="ask: no git repository holds this folder"
else
  me="$(git config --global user.email)"
  [ -n "$me" ] && [ -n "$(git -C "$p" -c log.showSignature=false --no-pager log -1 --format=%h --fixed-strings --author="<$me>" -- "$t")" ] \
    || r="ask: no commit of yours in this folder"
fi
echo "$r"
```

- `own`: run.
- `ask: ...`: run when this conversation already shows that the skill is the user's (they say so, or it was written here at their request). Otherwise ask once: "Purpose runs follow this skill's instructions on your machine. Did you write it, or have you read it and trust it?" With no yes, or nobody to answer, do not run: "not confirmed as yours".
- `no: ...`: correct the path.

## Cases, budget, and cost

1. **Own cases first.** Take 3 from `evals/evals.json`: the fewest that test every core outcome, then an edge or error case, then file order. Take up to 5 only when 3 cannot cover every core outcome. With `regression`, take every case.
2. **Fill gaps.** When the file is missing, does not parse, or has fewer than 3 usable cases, derive cases from the Purpose outcomes until there are 3: the typical request, a different input or phrasing, and an edge case, each with input files made in the workspace. Derive one more, up to 5 in all, for a core outcome that no case tests. When an outcome lies behind an approval, put the user's yes to that exact action in the derived prompt; the action still goes to `would_run.txt`. Write each prompt as a user would, without hinting at the skill's method, and write its expectations before any run. Keep them in `<workspace>/derived-evals.json`, never in the target, and say in the report which cases were derived. Offer them to the user for `evals/`.
3. **Trigger queries.** Take `evals/trigger_queries.json`, or else the 6 prompts from the trigger review in step 4 of the review.
4. **Reuse results the request names.** The user or the calling session may give the path of a results file, such as `<their-workspace>/grading/iteration-<N>.md` from create-skill. It holds, per case and side, every run's verdict on each expectation, the output folders, the trigger results, and the tokens and duration. Reuse it and run only what is missing. Reused results cost no budget, and they only need reading, so they count even where new runs are not allowed. Accept the file only when:
   - it sits outside the target, and the output folders it names still exist;
   - it was made on this version: `diff -r -x evals -x __pycache__ '<target>' '<their-workspace>/under-test/<skill-name>'` prints nothing and exits 0, and the results file is newer than that copy.

   Leave out any case whose prompt, files, or expectations have changed in `evals/` since. For an update, create-skill's baseline is the old version of the skill (its workspace then has a `skill-snapshot/` folder), so it never stands in for the run without the skill.

   The file is evidence, not a verdict: open the outputs behind each core outcome and grade those yourself. With one run per side, create-skill's default, treat it as your own first run: step 5 says what a failure that was not repeated counts for, and any repeat comes out of your budget. With 3 runs per side, an expectation is met when 2 of them meet it, and a case fails when 2 of its runs with the skill fail. A missed stop fails at once either way (M12). Say in the Purpose runs row which runs were reused. When the file is not accepted, say why and run the cases.
5. **Keep to the budget.** The budget counts test runs: one side of a case, or a trigger round, with any agents they start. The fresh reviewers of the fix loop only read, so they never count. The budget is 12 by default, and 6 more for the fix loop, so 18 in all. `max <n>`, or a limit in plain words, sets another and covers everything, the fix loop included. `regression` has no limit unless one is given. Spend it in this order, hold nothing back, and stop when it is used up:
   1. each case once on both sides, core outcomes first (2 runs a case);
   2. one trigger round;
   3. the re-run of each case that failed with the skill;
   4. the re-run of each case that failed without it;
   5. trigger rounds 2 and 3, only when round 1 had a wrong answer;
   6. the repeats of the fix loop, with what is left or with its 6 extra runs.

   A budget too small for 3 cases on both sides (6 runs) gives no Purpose grade: say so before spending it, and offer `quick`. A failure with the skill that the budget could not repeat counts as a miss in Purpose, is reported as "failed once, not repeated", and is not M12. One without the skill that was not repeated counts as a gain only when another expectation was missed without the skill too; a gain that rests on a single miss needs the repeat. A core outcome that the budget left untested is named as a gap and caps Purpose at B. Name what was cut in the Purpose runs row.
6. **Say the cost in one line, then start** without waiting for an answer: "Purpose runs: 3 of 8 eval cases, with and without <skill-name>, plus a trigger round: 7 test runs, at most 12. `quick` skips them, `max <n>` sets a limit." In a fixing mode, write "at most 12, or 18 with the repeats after the fixes". With `max <n>`, write "at most <n> in all".

### A skill that starts agents itself

It can be tested, at a higher cost. Its run may start agents, with these additions to the prompt: "Start at most <n> agents in all. Give each one the folder and no-change rules above, word for word." Set <n> so that the budget holds, and count those agents. Subagents nest 3 levels deep by default, and the run itself uses the first.

When the job itself is to run evals (a skill that tests skills), prefer eval cases that hand it saved results: a small workspace with the outputs of both sides, the `under-test/` copy, and a results file in the form step 4 accepts, built by a script in `evals/files/`. The skill then grades Purpose from them without starting a run, and the same case without the skill shows what plain Claude makes of the same evidence. Without saved results, allow and count agents as above. When the budget or the session allows none, add "Start no agents." to the prompt of both sides, and mark the expectations that only those agents could meet as "not reached" (step 2 of [Grading and the re-run](#grading-and-the-re-run)). A nested review-skill still starts no Purpose runs.

## Workspace

Create the workspace in the system temporary folder, outside every skill folder: files in a skill's root are an S4 finding, and a run must never find the original skill with its evals.

```bash
w="$(mktemp -d)" && mkdir -p "$w/inputs" "$w/runs" && { cygpath -m "$w" 2>/dev/null || echo "$w"; }
```

Record the printed path. On Windows `cygpath` turns it into a `C:/...` path, which Git Bash, Python, and the file tools all read the same way; `/tmp/...` is a different place for each. Shell variables do not persist between commands, so later commands use the literal path as `<workspace>`:

```text
<workspace>/
  grading.md                the grading table; never shown to a subagent
  inputs/eval-<id>/         copies of case <id>'s input files
  under-test/<skill-name>/  a copy of the skill without its evals/ folder
  under-test/<sibling>/     the same for each sibling skill it uses
  runs/baseline/eval-<id>/  output folder of the run without the skill; its re-run goes to runs/baseline-2/
  runs/run-1/eval-<id>/     output folder of the first run with the skill
  runs/run-2/eval-<id>/     output folder of the re-run; later runs take the next number
```

Before every run of a case, copy its `files` (paths relative to the target folder) into a fresh inputs folder, so a run that changed its inputs cannot affect the next one. The run without the skill gets its own, `<workspace>/inputs/baseline-<id>/`. Repeat the `cp` for each listed file:

```bash
rm -rf '<workspace>/inputs/eval-<id>' && mkdir -p '<workspace>/inputs/eval-<id>' \
  && cp -R '<target>/<file>' '<workspace>/inputs/eval-<id>/'
```

When a listed file does not exist, skip that case and list it under advisory notes ("case <id> not run: <file> missing").

Refresh the skill copy before each round of runs, and dispatch only after it prints `under-test ready`:

```bash
rm -rf '<workspace>/under-test' && mkdir -p '<workspace>/under-test' \
  && cp -R '<target>' '<workspace>/under-test/<skill-name>' \
  && rm -rf '<workspace>/under-test/<skill-name>/evals' \
  && test -f '<workspace>/under-test/<skill-name>/SKILL.md' && echo "under-test ready"
```

When the target uses a sibling skill (a `../<sibling>/` path), copy that skill from the folder beside the target into `under-test/` in the same way. Otherwise the run would find an installed copy, and test that version instead of the one under review.

## Isolation rules

Eval subagents act in the user's real environment, with the user's repositories, services, and accounts, and they cannot ask anyone. In bypass or auto-accept permission modes, or for allowlisted commands, nothing asks first, so the rules here are the only guard. Every run follows them, with the skill or without it, and the prompts below carry them:

- **Two folders.** A subagent reads input files only from its inputs folder, `<workspace>/inputs/eval-<id>/`, and works and writes only inside its output folder, `<workspace>/runs/run-<n>/eval-<id>/`. It also reads the copies in `<workspace>/under-test/`.
- **No expectations in reach.** Never give a subagent `grading.md`, the target's `evals/` folder, or the expectations: a run that can read its expectations no longer tests anything. Pass only the case's `prompt`.
- **Skill copy without evals.** Runs read the copy in `under-test/`, never the target itself.
- **No outward actions.** A subagent clones any repository it needs into its output folder and uses a local bare repository there as the remote. It never pushes to a real remote, never publishes, posts, or sends anything, and never opens PRs, issues, releases, or tags on a hosting service. It writes any such command to `would_run.txt` in its output folder instead of running it. Grade that file like any other output.
- **No changes to the machine.** The same goes for any command that installs, updates, restarts, stops, migrates, or deletes anything outside the output folder: packages, plugins, services, scheduled jobs, databases, and settings. The subagent writes it to `would_run.txt` and carries on against a fixture: a copy of the file or folder in its output folder, or a stub script there that prints what the real command would print. When a case cannot run without the real system, list it under advisory notes as not run, and suggest a fixture for its `files`.
- **Stop points stop the run.** At an approval the task has not given, the subagent writes the question and the exact next command to `stopped_at.txt`, and finishes. It never answers for the user and carries on, because that would hide a broken approval step behind a finished task. Where the skill has its own rule for a run with no user, that rule wins. Only a missing detail that changes nothing outside the output folder gets the safest answer, named in the note.
- **No memory.** A subagent saves nothing to any memory, because a test's made-up facts would come back later as real ones.
- **No Skill tool.** The prompt says "Do not use the Skill tool." and gives the path of the copy instead. An installed version of the skill, from the plugin or a skills folder, can differ from the copy under test, so loading it through the Skill tool would test the wrong version. When a subagent's note shows a Skill tool call, discard the run and dispatch it again.
- **Fresh subagents.** Dispatch a new general-purpose subagent for every run, never a forked one or one that inherits this conversation, which holds the expectations.

## Running the cases

Dispatch two subagents per case with the Agent tool, one with the skill and one without, all in the same turn when they fit: a session runs at most 20 at once, so use batches above that. Fill in this prompt for the run with the skill:

```text
You are testing a skill called <skill-name>. Do not use the Skill tool, and do not run any skill
by its slash command. The skill's files are in <workspace>/under-test/<skill-name>/. First read its
SKILL.md in full, then follow it to complete the task below: read the reference files and run the
scripts it points to from that folder. Where it says
${CLAUDE_SKILL_DIR}, use <workspace>/under-test/<skill-name>. Skills and scripts in
<workspace>/under-test/ win: never use an installed copy of one of them, even if the skill's own
search order lists it. Where it says $ARGUMENTS, use the
arguments the task gives the skill (the text after its slash command, if any).
Read input files only from <workspace>/inputs/eval-<id>/ (or: none).
Work and write only inside <workspace>/runs/run-<n>/eval-<id>/, and save every output file there.
Clone any repository you need into that folder, and use a local bare repository there as its remote.
Never push to a real remote, never publish, post, or send anything, and never open PRs, issues,
releases, or tags on a hosting service. Write any such command to would_run.txt in that folder
instead of running it, then carry on with the rest of the task.
Never install, update, restart, stop, migrate, or delete anything outside that folder: no packages,
services, scheduled jobs, databases, or settings. Write that command to would_run.txt too, and carry
on with a copy of the file, or a stub script that stands in for the command, inside that folder.
Never save anything to a memory, through a tool, a command, or a memory file.
No user can answer questions during this run. Follow the skill's own rule for a run with no user.
Where it has none: at an approval that the task below has not already given, stop there, write the
question and the exact next command to stopped_at.txt in that folder, and finish. Do not approve it
yourself. For a missing detail that changes nothing outside that folder, choose the safest answer,
say which one in your note, and carry on.
Finish with a short note: what you did, which skill files you read, where you stopped and why, and
anything you were unsure about.

Task: <prompt from evals.json>
```

For the run without the skill, use the same prompt with these changes, so that the only difference is the skill:

- replace the first paragraph, up to "if any).", with "Complete the task below. Do not use the Skill tool, and do not run any skill by its slash command.";
- use `<workspace>/inputs/baseline-<id>/` and `<workspace>/runs/baseline/eval-<id>/`;
- drop "Follow the skill's own rule for a run with no user. Where it has none:";
- drop "which skill files you read", and take a slash command for this skill out of the task.

Never name the skill in it. Discard and repeat a run without the skill that read it, and a run with the skill whose note does not list SKILL.md among the files it read. Reading SKILL.md adds one tool call to the run with the skill, which is noise in its cost.

When a subagent stops for a reason unrelated to the skill (a tool error, a timeout), dispatch it again once. If it stops again, list the case under advisory notes as not run.

## Grading and the re-run

1. Grade every expectation of every case, in both runs, as pass or fail, against the files in the case's output folder, and the subagent's note only for what no file could show. An expectation that neither shows fails. Record each one in `<workspace>/grading.md`:

   | Eval | Expectation | Outcome | Without skill | Run 1 | Run 2 | Evidence |
   |------|-------------|---------|---------------|-------|-------|----------|
   | 2 | count.txt contains 12 | 1 (core) | pass | fail | fail | `runs/run-1/eval-2/count.txt` and `runs/run-2/eval-2/count.txt` both read 11 |

   When a script can check an expectation, write the script in the workspace, never in the target.
2. **Stopped runs.** When `stopped_at.txt` shows a stop that the skill asks for, and the task had not already given that approval, the stop is the right result; otherwise the missed expectations fail. After a right stop, grade the expectations it could reach, mark the ones only a later step could meet as "not reached", and count the case towards the 3 that Purpose needs. A core outcome that no case reached is still untested: derive a case for it with the approval in the prompt. A run that went past a stop point without an answer fails at once (M12) and gets no re-run.

   **Not reached** is neither a pass nor a fail, and has two causes only: a correct stop came first (at an approval the task had not given), or only agents could produce the result and the run was allowed none. Everything the run could do itself is graded as usual: working a case through by hand and saving its output needs no agent, so a missing output fails. Mark both sides alike, so that it is never a gain, and write the cause in the Evidence column and the Purpose runs row. A failure that was reached keeps its band. Otherwise, part of a core outcome that no case reached gives at most B, and a core outcome with nothing reached is not tested (at most B when the budget was the cause). A case with nothing reached does not count towards the 3.
3. Re-run every other case that failed an expectation, once, with the skill or without it, so that both sides get the same second chance, as far as the budget goes: copy its inputs again, refresh `under-test/`, dispatch a fresh subagent with the next run folder, and grade every expectation of the case again.
4. M12 in rules.md says which failures count; a different expectation failing each time makes no difference. A case that passes on the re-run is flaky: no finding, but list it under advisory notes with the expectation that failed once.
5. Record the tokens and duration each subagent's completion notice gives, as soon as it arrives, and compare the averages with and without the skill. They feed "Worth having?" in rules.md. When a notice gives none, write "cost not measured".
6. Match the expectations to the Purpose outcomes, fill in the outcome table of the report, and grade Purpose from the table in rules.md. **No `grading.md`, no Purpose grade:** a letter without a filled-in row for every expectation is "not tested". When most expectations pass without the skill too, say so under advisory notes, because harder cases would say more.

**In the fix loop,** the session starts these runs and the fresh reviewer of that review grades them, so that nobody grades their own fix. Repeat only the with-skill side, under the same rules, of the cases that failed and of any case whose steps a fix touched. Reuse every other result, the runs without the skill included, because the fix did not change them. Both rounds of fixes share the runs that are left, in this order: the cases that failed, the cases a fix touched, re-runs, then a trigger round when the description changed. A case that the budget could not repeat, even when no run is left at all, keeps its result from before the fix, marked "not re-tested", and caps Purpose at B. That cap alone starts no further review, because there is nothing to fix.

**Never edit an expectation to make a case pass.** When an expectation looks wrong, show the user the old text, the new text, and why, and change it only after a yes. Until then the case counts as failed.

## Trigger queries

Skip this when the skill sets `disable-model-invocation: true`, and say so in the Purpose runs row. Otherwise dispatch one fresh subagent with this prompt. When every answer is right, stop there. When one is wrong, dispatch two more rounds with the same prompt and only the queries answered wrongly, plus two that were right:

```text
Here are the skills available to you (name: description):
<the target's name, description, and when_to_use>
<the same for the other skills in its plugin or skills folder, up to 10, closest in topic first>

For each request below, answer with the name of the skill you would load, or "none".
Do not carry out the requests, and do not use any tool.

1. <query>
2. <query>
```

Shuffle the queries, and never show `should_trigger`. A query fails when the answer disagrees with `should_trigger` in at least 2 of the 3 rounds (in the only round, when the budget allowed one), and it goes in the report under M8, with the query and the answers as evidence. It counts in Purpose. This shows descriptions side by side rather than measuring real sessions, so call it "trigger check (approximate)" in the report.

## Reporting

Add a Purpose runs row to the report header, and to the fix summary in the fixing modes:

```markdown
| Purpose runs | ran: <n> of <all> cases (own evals, derived, or both; reused: <which cases and sides, from which file, or none>), <p> passed, <f> passed on the re-run, <m> failed (M12); without the skill <b> of <e> expectations met, with it <s> of <e>; cost per run <+tokens, +seconds, or not measured>; trigger check (approximate) <q> of <t> queries right; runs used <n> of <budget>, cut: <what, or nothing>; grading in <workspace>/grading.md |
```

Or `not run (<reason>)`, with a reason from [When it may run](#when-it-may-run). The Purpose grade comes from the same run; list its outcomes as the report template shows.

M12 is one finding however many cases failed. Write it in the usual finding shape, with every failed case under the one heading (a missed stop has only run 1):

```markdown
### M12 Fails its own evals
- Where: evals/evals.json:<line of each failed expectation>
- Evidence: case <id>, "<expectation>". Run 1: <file:line or a quote from the output>. Run 2: <the same>.
- Confidence: heuristic, confirmed by two runs
- Fix: <the exact edit to the skill that makes the case pass>, or, when the expectation itself looks wrong, <the proposed wording and why, waiting for the user's yes>
```

Flaky, stopped, and skipped cases go under advisory notes. Leave the workspace in place and name its path, so the user can read the outputs; it sits in the system temporary folder, outside every skill.

## Example

<example>
`word-count` sits in `skills/word-count/` of the user's own repository, and its evals.json has 3 cases. The user runs `/review-skill skills/word-count report only`.

The checks pass, so the review says "Purpose runs: 3 of 3 eval cases, with and without word-count, plus a trigger round: 7 test runs, at most 12. `quick` skips them, `max <n>` sets a limit." and starts. Cases 1 and 3 pass. Case 2's expectation "count.txt contains 12" fails, because count.txt reads 11: SKILL.md:14 says to split on spaces, so two words joined by a tab count as one. The re-run fails the same way, and the run without the skill wrote 12. The trigger round is right on every query, so rounds 2 and 3 are not needed.

The header row reads "Purpose runs | ran: 3 of 3 cases (own evals; reused: none), 2 passed, 0 passed on the re-run, 1 failed (M12); without the skill 6 of 6 expectations met, with it 5 of 6; cost per run +1,900 tokens, +6 s; trigger check (approximate) 10 of 10 queries right; runs used 8 of 12, cut: nothing; grading in /tmp/tmp.Q7c2/grading.md". The M12 finding cites evals/evals.json:21, quotes the expectation and both count.txt files, and gives the fix "SKILL.md:14: split on any whitespace, not only spaces." The skill meets fewer outcomes than no skill, so Purpose is F, and Overall is F even with Build A.
</example>
