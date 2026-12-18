# Clarifying Questions

<!-- What to ask before searching, how to ask it, the period, the brief, and the start gate -->

## Contents

1. [Which questions to ask](#which-questions-to-ask)
2. [How to ask](#how-to-ask)
3. [The period](#the-period)
4. [The brief](#the-brief)
5. [When no one can answer](#when-no-one-can-answer)

## Which questions to ask

Ask only when the answer would change where or how to search, and skip what the request, the conversation or the user's own instructions already settle. A vague request needs more questions. A precise one may need only the period.

In order of impact:

| Question | Ask when | Example options |
|----------|----------|-----------------|
| Meaning | A word points to different things | "Agents": AI agents / human staff |
| Purpose | The request does not say what the answer is for | Choosing one / Understanding it / Keeping up to date |
| Angle | The request is only a name or a broad noun | What it offers / How users rate it / What is new |
| Scope | The answer differs by country, size, age group, industry or role | One country / Europe / Worldwide |
| Current setup | The advice depends on what the user already has | What the topic suggests, plus "None yet" |
| Named options | There are competing products or methods | Include these / Leave some out |
| Period | Always (see [The period](#the-period)) | Last 30 days / Last 12 months / Any date |
| Must-have | The answer must contain something specific | Prices / Risks / Real examples |

Never ask about the output format, the search tool, the models or anything the request already says. When no option is clearly likeliest, put a broad one first, such as "All of these, evenly".

## How to ask

- **Click, not type:** use AskUserQuestion, up to 4 questions per call and at most 10 in total. Put a question in a later call only when its options depend on an earlier answer.
- **One decision per question:** one short line in plain words, with 2-4 options from the user's own topic that do not overlap.
- **Recommended first:** put the option you would pick first and end its label with "(Recommended)". Say in each description what it changes in the search.
- **No AskUserQuestion tool:** send the questions as one numbered message with lettered options, and wait.
- **Nothing runs first:** no search, ToolSearch or agent before the user picks Start, except loading AskUserQuestion or a notes lookup the user's own instructions ask for.

## The period

Too short a period drops useful older material, and too long a one buries what is new. Use the period the request names. Otherwise ask, with options that fit:

| Option | Fits |
|--------|------|
| Last 30 days | Launches, incidents, breaking news |
| Last 60 days | What's new, current mood |
| Last 12 months | Choosing products, prices, adoption |
| Any date | Methods, science, law, history |

A topic tied to an event can start there, such as "Since the law took effect". Laws, standards and key studies still count when they are older than the period.

## The brief

Write it in the chat:

```
Research brief
- Question: {the topic in the user's terms}
- Purpose: {what the answer is for}
- Scope: {market, group or role, or "no limit"}
- Include / exclude: {or "nothing specific"}
- Period: {label}, {start date, or "any date"} to today
- Effort: {quick, normal or deep}, {about how many agents, or "no agents"}
- Assumed: {each answer you chose yourself, or "none"}
```

Exclude only what the user ruled out. Then ask "Start the research with this brief?" with the options "Start the research (Recommended)" and "Change something". After a change, show the brief again and ask again. Search nothing until the user picks Start.

## When no one can answer

In a `claude -p` run, a subagent or a scheduled task, do not ask. Take the recommended answer to each question you would have asked, list each with its answer under Assumed, show the brief and continue. For the period, take what the request implies: last 60 days for "what's new" or "lately", any date for methods, science, law and history, otherwise the last 12 months.
