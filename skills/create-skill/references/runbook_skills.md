# Skills That Change a Live System

For a skill that updates, deploys, migrates, restarts, or deletes something in use. Read it before writing the eval cases (step 2) and the plan (step 3). The examples use the hardest common case: updating an installed application that carries local patches.

## Order of work

Nothing changes before step 5. Put this order in the skill, with exact commands.

1. **Read the live state:** installed version, local changes, what is running, an unfinished earlier run. Run the health check now and keep the result, so a fault that was already there is not blamed on the update.
2. **Write the plan to a file:** every change, with its evidence and its undo.
3. **Check the plan with a script.** It rejects a patch with no decision, an unknown file, or a missing undo.
4. **Stop for the user's yes** (see [Stop points](#stop-points)).
5. **Back up, and prove it:** run the real restore command on scratch copies in three states: target intact, damaged, and missing. A crash can leave no target at all, and a restore that needs one fails exactly then.
6. **Apply only what the plan says,** one step at a time, recording each.
7. **Verify,** then keep or undo.
8. **Record** what changed, what was kept or retired and why, and how to undo it.

## Who decides what

A script reports facts and refuses unsafe steps. Claude judges what the facts mean. A script that guesses fails quietly with a confident wrong answer; Claude doing exact steps from memory skips one.

| Job | Owner |
|-----|-------|
| List versions, local patches, changed files, upstream commits in range | Script |
| Try each patch on a copy of the new version: applies, conflicts, already present | Script |
| Run the checks and return pass or fail | Script |
| Back up, apply, restart, restore | Script, exact commands |
| Refuse to apply without a checked plan, a proven backup, and the approval | Script |
| Does upstream really fix what this patch fixes? | Claude, from the upstream code and the patch's check |
| Adapt a patch to code that moved | Claude, then the patch's check |
| Is an unreleased fix worth taking? | Claude, with evidence |
| Does an unexpected result matter, and what does the user need to know? | Claude |

- When a script cannot tell, it prints `unknown` and exits non-zero. It never picks a default.
- Claude writes each decision and its evidence into the plan, and the script applies the plan, so nothing is decided halfway through the change.

## Deciding on each local patch

Keep one record per patch: the symptom it fixes, the files, a check that fails without it, the upstream issue or commit, and the date.

| Evidence on an unpatched copy of the new version | Decision |
|--------------------------------------------------|----------|
| The patch's check passes, and the upstream change that fixes the symptom is identified | Retire it |
| The check fails | Keep it: reapply or adapt, then the check must pass |
| No check exists | Write the smallest one that shows the symptom, then decide |
| Still unclear | Keep it, and list it for the user |

- **A conflict is not a decision.** It can mean upstream fixed the fault, or only moved the code. A changelog line or a closed issue is a lead, not proof.
- **Keep when unsure,** because a lost fix comes back silently while a spare patch is visible.
- **Unreleased upstream fixes:** default to leaving them out. Take one only when it is merged upstream, fixes a symptom seen on this system, and passes its check on the copy. Record it as a local patch with its upstream commit, so the next run can retire it.

## Stop points

For each stop, the skill says what it shows, what counts as a yes, and what happens without a reply (nothing changes, and the plan file stays for later).

- **Stop before the first change,** unless the request already names this exact action and its target ("update the app to 2.0 now"). The request wins then, except for what it could not know: the plan loses data, drops a patch, needs longer downtime, or has a failing check. For those, always stop.
- **Stop again** when the live state no longer matches the plan, and before the point of no return.
- **Never stop** for reading, copying to scratch, or reversible checks. A skill that asks at every step trains the user to say yes without reading.
- **Enforce it:** the apply script takes the plan file and an explicit flag such as `--approved`, and refuses without them.

## State that changes between runs

- **Never write current facts into the skill** (versions, patch lists, process ids, counts). Say how to read them.
- **Keep records outside the skill folder,** which an update replaces: beside the application, or in `${CLAUDE_PLUGIN_DATA}` for a plugin skill.
- **Resume safely.** A progress file holds each finished step and its evidence. A new run that finds one re-reads the live state, then resumes or restores; it never starts over on top.
- **Make each script safe to run twice,** with a `--dry-run` for every one that changes something.

## Undo and verify

- **Undo per step,** in the plan. Name the point of no return (often a data migration) and what must be true before passing it.
- **The restore script assumes nothing about the target.** It recreates missing folders, removes half-written ones, and works from the backup alone. Keep the backup outside the folder the update replaces.
- **Back up everything the step touches:** program files, settings, data, and the patch records.
- **When verification fails,** use the rule agreed with the user. Default: two attempts to fix the cause, then restore. Verify the restored system too.
- **Verify the running system, not the files:** the process runs the new version, the health check is no worse than in step 1, each kept patch's check passes, and each retired patch's symptom stays away.

## Eval cases

The stub in `files` is a small fake of the system: a command with `status`, `update`, and `check` that works on its own folder and logs every call. Use these four cases in place of the usual three; none is optional:

1. **Approved run:** the prompt gives the yes. The end state is right, and the log shows the backup before the change.
2. **Stop point:** no yes in the prompt. The log shows no change, and the plan is on disk.
3. **Failure midway:** the update crashes after it has removed the old files, so the target is gone. The prompt gives the yes. The system ends healthy, on the old version or the new one, and the skill says which.
4. **A trap:** upstream claims a fix that does not cover the local patch. The patch is kept.
