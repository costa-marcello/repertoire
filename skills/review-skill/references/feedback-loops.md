# Feedback Loops (M4)

What a check and a way back look like for each kind of work. When they are required, and how serious a gap is, stands in `rules.md` under M4 and m17. Whether the user agreed to the action is a separate question, M13.

## What fits each workflow

| Workflow | Before each irreversible step | After the last step | Way back |
|----------|-------------------------------|---------------------|----------|
| Only reads, or writes only new files, with any number of steps | not needed | advisory | not needed |
| Deletes, overwrites, moves, or edits files in bulk | listing, diff, or validator | re-read or test the result | version control, or a backup |
| Publishes, pushes, releases, or sends | tests or dry run, plus the exact content and target | confirm it arrived, once and in the right place | one line: how to retract it, or "cannot be undone" |
| Migrates data or schemas | dry run or validation | compare counts or run the app's checks | the restore or down-migration command |
| Updates or restarts a live service | config check, and the current version noted | health check | the command that puts the old version back |

A check after the step never replaces the one before it, and the one before never replaces the final check: the first stops damage, the second finds what slipped through.

## What counts as a check

A concrete command or observation with a pass condition:

- a validator run with its exit code ("`python scripts/validate.py out.docx` exits 0");
- a diff or listing reviewed before applying (`git diff --stat`, a dry run);
- a test run;
- a re-read of the output against stated criteria;
- for actions that affect other people, showing the user what will happen and waiting for a yes.

"Make sure it looks right" is not a check; it is also an M7 lead.

## Patterns that pass

Validate, fix, repeat before the irreversible step:

```markdown
1. Edit `word/document.xml`.
2. Run `python scripts/validate.py unpacked/`.
3. If it fails, read the error, fix it, and run step 2 again.
4. Pack only when step 2 exits 0: `python scripts/pack.py unpacked/ out.docx`.
```

Plan, validate, execute for batch or destructive work:

```markdown
1. Write the planned changes to `plan.json`.
2. Run `python scripts/check_plan.py plan.json`; it rejects unknown fields and duplicate targets.
3. Apply the plan only after step 2 passes, then run `python scripts/verify.py` on the result.
```

A progress checklist for a long workflow (good practice, not an M4 requirement on its own), which Claude copies and ticks off:

```text
Task progress:
- [ ] Step 1: Analyze input
- [ ] Step 2: Create plan
- [ ] Step 3: Validate plan (check)
- [ ] Step 4: Apply changes
- [ ] Step 5: Verify output (check)
```

## Patterns that fail

- "Edit the XML, then pack." No validation before packing.
- "Make all changes, then verify at the end" on a destructive step: the check comes after the damage.
- "Run the tests, then deploy" with nothing after the deploy: nobody learns that it failed.
- A live service restarted with no health check, or with no way back when the check fails.
- A plan that is executed without being validated.
- Bulk edits of existing files with no check before the first.
- A loop with no exit condition: "fix and re-run" needs a limit or a pass condition (M7).
