# Report Examples

The report format and one full sample report. Every grade below follows `rules.md`, which holds the bands for Build and Purpose, the rule for Overall, and the "Worth having?" verdicts.

## Contents

1. [Report format](#report-format)
2. [Sample report: Review Only, Build C](#sample-report-review-only-build-c)

## Report format

```markdown
# Skill review: <skill-name>

| Field | Value |
|-------|-------|
| Target | <the skill folder's path> |
| Mode | <Review Only, Review + Auto-Fix, or Auto-Fix>, plus "quick", "regression", or "max <n>" when given |
| Graded for | <the platform target: claude-code (Claude Code and Cowork), portable (single-skill uploads to claude.ai and the API), or local (Claude Code only)> |
| quick_validate | <ran, exit N (meaning)> or <not run (reason)> |
| security_scan | <ran with --no-marker, exit N (RESULT secrets=<n> leads=<n>)> or <secret scan not run (reason)> |
| Purpose runs | <the row format in mode-regression.md, or not run (reason)> |
| Not verified | <core commands, API calls, or facts with no proof either way (M14)>, or "none" |

## Overall: <letter>, or "not graded, purpose not tested"

| Grade | Result | Why |
|-------|--------|-----|
| Build | <letter> | <n> Major (<IDs>), <n> definitive Minor (<IDs>), <n> heuristic Minor (<IDs>). Band: <the band row that matched> |
| Purpose | <letter>, "not tested", or "not tested, at risk" | <the band row that matched, its numbers, and the path of grading.md, or why it was not tested, or what puts it at risk> |

| Purpose outcome | Promised at | With the skill | Without it |
|-----------------|-------------|----------------|------------|
| <outcome> (core or minor) | <file:line> | <met on n of m cases, or not tested> | <the same> |

To reach an overall A: <the IDs to fix, and each promise still to test or re-run, smallest work first>, or "already there".

Worth having? <keep, improve, merge, remove, or open>: <one line on gain, cost, and need; a recommendation, never an action>.

## Major findings

### <ID> <rule title>
- Where: <file:line>, <file:line>
- Evidence: "<quoted text>"
- Confidence: <definitive (validator)> or <heuristic, confirmed>
- Fix: <the exact edit or command>

## Minor findings

<same shape, or "None.">

## Style notes (not graded)

<same shape, or "None.">

## Advisory notes

- Discarded checks: <[ID] file:line, and the reason>
- Trigger review: should trigger <3 prompts>; near-misses <3 prompts>; overlaps <skills>
- Other: <observations that map to no rule, fork nesting notes>
```

Rules for filling it in:

- One heading per rule ID, with every location under it. Never one heading per location.
- Quote the evidence exactly, with its line number. A heuristic finding without a quote is not a finding.
- Write each fix as an edit or a command the reader can apply without guessing.
- Never write one letter for an untested skill: give Build its letter, and Overall "not graded, purpose not tested".
- Never leave out the outcome table, even when nothing ran: its empty cells say what was not shown.
- Write "None." in an empty section instead of dropping it, so the reader can see the check ran.
- With `quick`, Purpose reads "not tested (quick)", Overall reads "not graded", "Worth having?" reads "not checked (quick)", and the result columns of the outcome table read "not tested".
- The Purpose runs row and the M12 finding follow the format in `mode-regression.md`.

## Sample report: Review Only, Build C

quick_validate printed two definitive m9 lines, three Style lines (S2, and S5 once for each missing evals file), and one `check` line (M7). security_scan --verbose printed one `[M10] major check` line and ended with `RESULT secrets=0 leads=1`. The reviewer confirmed one heuristic Major and one heuristic Minor by reading, and discarded both leads.

```markdown
# Skill review: invoice-extract

| Field | Value |
|-------|-------|
| Target | ./skills/invoice-extract |
| Mode | Review Only |
| Graded for | claude-code (Claude Code and Cowork) |
| quick_validate | ran, exit 4 (definitive Minor only) |
| security_scan | ran with --no-marker, exit 0 (RESULT secrets=0 leads=1) |
| Purpose runs | not run (not confirmed as yours) |
| Not verified | none |

## Overall: not graded, purpose not tested

| Grade | Result | Why |
|-------|--------|-----|
| Build | C | 1 Major (M4), 1 definitive Minor (m9), 1 heuristic Minor (m2). Band: C, "1 Major" |
| Purpose | not tested | The skill is an unpacked download, so its instructions were never run |

| Purpose outcome | Promised at | With the skill | Without it |
|-----------------|-------------|----------------|------------|
| Every line item in the invoice is in the workbook (core) | SKILL.md:3 | not tested | not tested |
| The totals match the line items (core) | SKILL.md:3 | not tested | not tested |
| Other currencies are converted at the day's rate (minor) | SKILL.md:12 | not tested | not tested |

To reach an overall A: fix M4, m9, and m2, then have the owner confirm the skill as theirs so that the Purpose runs can test all three outcomes.

Worth having? Open: need could not be judged. The project holds no invoices, and no installed skill or built-in covers the job. How often do you extract invoices? Gain not measured; the description costs about 60 tokens a session.

## Major findings

### M4 No check around destructive, outward, or batch work
- Where: SKILL.md:58
- Evidence: "Write the converted totals back into the input workbook and save it."
- Confidence: heuristic, confirmed. The step overwrites the user's file and nothing checks the totals first.
- Fix: replace line 58 with "Write the totals to `<input>-totals.xlsx`. Run `python scripts/check_totals.py <input>-totals.xlsx`; it exits 0 when every invoice total matches its line items. Fix and re-run until it passes. Copy the input to `<input>.bak`, replace it, and run the check once more on the result."

## Minor findings

### m2 Three or more options with no default
- Where: SKILL.md:31
- Evidence: "Use pdfplumber, camelot, or tabula-py to read the tables."
- Confidence: heuristic, confirmed.
- Fix: "Default to pdfplumber. Use camelot for ruled tables when pdfplumber merges cells."

### m9 Long reference file without a table of contents
- Where: references/field-map.md:1 (142 lines), references/vendors.md:1 (118 lines)
- Evidence: neither file has a Contents heading in its first 30 lines.
- Confidence: definitive (validator).
- Fix: add a "## Contents" link list under the title of each file.

## Style notes (not graded)

### S2 Fewer than 3 or more than 5 example blocks
- Where: SKILL.md (1 example block)
- Fix: add two short example blocks: a multi-page invoice and a credit note.

### S5 No evals
- Where: evals/evals.json and evals/trigger_queries.json (evals/ is missing)
- Fix: add evals/evals.json with 3 cases and evals/trigger_queries.json.

## Advisory notes

- Discarded checks:
  - [M7] SKILL.md:47 "Retry as needed (default 3 attempts, 2 seconds apart)." The directive gives a default, so it is actionable.
  - [M10] scripts/fx.py:12 (security_scan) `urllib.request.urlopen(` call. SKILL.md:12 discloses it: "Fetches daily exchange rates from the ECB (network)."
- Trigger review: should trigger "pull the line items out of these supplier invoices", "turn invoice PDFs into a spreadsheet of totals", "extract VAT amounts from this invoice". Near-misses: "create an invoice for my client", "summarize this PDF contract", "extract text from a scanned letter". Overlaps an installed pdf skill; naming invoices and totals in the first clause of the description keeps them apart.
- Other: no gotchas section. The vendor-specific date formats in vendors.md are the likeliest failure point and deserve a short list near the top of SKILL.md.
```

Why Build C: the bands are checked from the top. F needs 4+ Major; D needs 2-3 Major, 1 Major with 4+ Minor, or M13 or M14. C matches on "1 Major". m9 has two locations but counts once.
