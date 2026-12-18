# Sources

The guidance behind `rules.md`. Cite these in reports.

## Contents

1. [Anthropic and Claude Code](#anthropic-and-claude-code)
2. [Agent Skills specification](#agent-skills-specification)
3. [Security](#security)
4. [How to cite](#how-to-cite)

## Anthropic and Claude Code

| Resource | URL | Used for |
|----------|-----|----------|
| Skill authoring best practices | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices | Most M and m rules: description, conciseness, degrees of freedom, feedback loops, scripts, evaluations (M12, Purpose), anti-patterns |
| Agent Skills overview | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview | Progressive disclosure, where skills run, security |
| Claude Code skills | https://code.claude.com/docs/en/skills | Frontmatter fields, `context: fork`, substitutions, and compaction (M2, M9, m12, m16); `disable-model-invocation` and `allowed-tools` (M8, M13); the with and without comparison (Purpose); dynamic context injection and `${CLAUDE_SKILL_DIR}` (M11) |
| Claude Code subagents | https://code.claude.com/docs/en/sub-agents | What a forked skill's subagent can and cannot do (M2); the fresh subagents of the Purpose runs (M12) |
| Plugin skill paths in cloud sessions | https://github.com/anthropics/claude-code/issues/98790 | A base directory that does not exist after a chat moves to a cloud session (the skill-folder advisory under M11) |
| Claude Code plugins | https://code.claude.com/docs/en/plugins | How plugins ship skills to Claude Code and Cowork, the default `claude-code` platform target (M11) |
| Prompting best practices | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | XML tags and examples (S1, S2), emphasis (m15), asking before hard-to-reverse or visible actions (M13), reasoning extraction (M10) |
| Model configuration | https://code.claude.com/docs/en/model-config | Model aliases and what they resolve to (m3) |
| Cowork overview | https://claude.com/docs/cowork/overview | Claude's browser tools in Cowork (M11) |
| Equipping agents for the real world with Agent Skills | https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills | Design rationale for skills and progressive disclosure |

## Agent Skills specification

| Resource | URL | Used for |
|----------|-----|----------|
| Specification | https://agentskills.io/specification | Name and description limits, portable keys, 500 lines and 5,000 tokens (M9, m12, m16) |
| Using scripts in skills | https://agentskills.io/skill-creation/using-scripts | No interactive prompts (M6), pinned versions (m3), dry runs (M4) |
| Evaluating skill output quality | https://agentskills.io/skill-creation/evaluating-skills | Runs with and without the skill (M12, Purpose) |
| Optimizing skill descriptions | https://agentskills.io/skill-creation/optimizing-descriptions | Trigger queries run 3 times (M8) |

## Security

| Resource | URL |
|----------|-----|
| OWASP Top 10 for LLM applications (2025) | https://genai.owasp.org/llm-top-10/ |
| OWASP LLM prompt injection prevention cheat sheet | https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html |

## How to cite

Link the page:

```markdown
**Source:** [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
```
