# Output Format

<!-- The report's shape by type, its footer, the closing offer, and saving it as a file -->

## Contents

1. [Every report](#every-report)
2. [Body by type](#body-by-type)
3. [Footer](#footer)
4. [Closing offer](#closing-offer)
5. [Saving the report](#saving-the-report)

## Every report

```
## {Topic}

**Answer:** {two to four sentences that answer the brief's purpose, with the
main caveat, and a link beside every figure, caveats included}

{Body by type}

**Still open:** {conflicts not settled, gaps, and claims that rest on a search
excerpt only. Leave this out when there are none}

{Footer}
```

- **Link each claim where it stands,** in the opening answer too: `Choose A if you print daily: it costs 2p a page ([maker's price list](https://example.org/a-prices), 3 May 2026) against 5p for B ([lab test](https://example.com/b-test), 9 June 2026). It is slower, at 20 pages a minute ([lab test](https://example.com/a-test), 9 June 2026).` One link never covers a figure from another page, and "same page" is not a link. Link the page that says it, never a home page or a search page. Write "undated" when the page has no date.
- **Say what kind of source it is** when that changes how far to trust it: "the maker says", "an independent test of 12 models found", "three owners reported".
- **Keep it short:** about 300 words for a narrow question, 500 for a comparison, a recommendation or a company, and at most 900 for a broad one or `--deep`, not counting the brief, the links and the footer. Cut a finding that does not help the user's purpose, and never pad a section to fill the shape.

## Body by type

**RECOMMENDATION:** the pick and why it fits the brief, then two or three alternatives with the case in which each one wins, then what people who use them complain about. How often each came up is support, not the ranking.

**COMPARISON:** one table with the same criteria for every option, each finding linked, and "not found" where there is none. Then who should choose which.

| | {Option A} | {Option B} |
|---|---|---|
| {criterion from the brief} | {finding, linked} | {finding, linked} |

**COMPANY:** only the fields the brief needs, each with a date and a link: what it does and for whom, size and ownership, latest results, leadership, recent changes, the plans and risks it states itself, what customers and staff say. Give the year of every figure. Check that every source is about the right organisation, because names repeat.

**NEWS:** what changed, newest first, with dates. Keep announced, adopted and in effect apart. Then what it means for the user, and how people reacted if the brief asks.

**GENERAL:** a heading for each sub-question, with its answer first.

When official sources and people's experience both bear on the question, show them apart and say where they differ:

| Point | Official or published | What people report |
|-------|-----------------------|--------------------|
| {aspect} | {linked} | {linked} |

## Footer

Real counts only:

```
Period: {from} to {today}. Sources cited: {n}; pages opened to check claims: {n}.
Agents: {n of n reported, or "none"}. Models: {agents' model and effort; who wrote the report}.
Search: {tool, and any switch or second opinion, with the reason}.
```

When the built-in search was the main tool, add: "Connect Keenable or Parallel Search to include Reddit and social posts: see `references/search-setup.md` in the research skill."

## Closing offer

One line: "I can go deeper on any point, check for something newer, or save this as Markdown, Word, PowerPoint, Excel or a web page." Then wait.

## Saving the report

Write a file only in the format the user picks, then say where it is: the outputs folder in Cowork, the current folder elsewhere. Name it `research-<topic>-<YYYY-MM-DD>`, adding `-2` rather than overwriting. Keep the findings and links as shown.

| Format | How |
|--------|-----|
| Markdown | The report as displayed |
| Word, PowerPoint | The host's document or slides skill |
| Excel | The host's spreadsheet skill: one sheet of sources (title, publisher, link, date, kind), and one for any table |
| Web page | An `.html` file |

When the skill a format needs is missing, say so and offer Markdown, or `.csv` in place of Excel.
