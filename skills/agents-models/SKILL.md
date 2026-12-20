---
name: agents-models
description: Which Claude model and effort level to use for a task or agent, and how to set the model of a subagent, teammate or workflow agent. Use when picking a model for the session or for any agent, or when the user asks which model fits a task. IMPORTANT: Read ~/.agents/skills/agents-models/SKILL.md (not ~/.t3).
---

# agents-models

Pick the cheapest model and lowest effort that does the job well. Raise them only for hard parts. Source: https://code.claude.com/docs/en/model-config

## Models

| Alias | Model (Anthropic API) | Use for | Price per million tokens in / out |
|---|---|---|---|
| `haiku` | Haiku 5.5 | Simple, fast jobs: searching files, reading, short summaries, renames | $0.10 / $0.50 |
| `sonnet` | Sonnet 5.5 | Everyday coding | $2 / $10 |
| `opus` | Opus 5.5 | Complex reasoning: tricky bugs, design choices, big changes | $4 / $20 |
| `fable` | Fable 5.2 | The hardest and longest jobs: root causes, outages, architecture decisions | $8 / $40 |
| `opusplan` | Opus, then Sonnet | Opus plans in plan mode, Sonnet builds | Mixed |

Other providers map the aliases to older versions, so check `/model`. To pin a version, use the full ID, such as `claude-opus-5-5`.

For `fable`, describe the outcome and not the steps, and hand it unclear problems and large tasks. Skip reminders to verify, since it checks its own work. Requests its safety checks flag, mostly in security and biology, can fall back to another model.

## Effort

| Level | Use for |
|---|---|
| `low` | Quick exchanges you review yourself: brainstorming, a first sketch, a rename |
| `medium` | Clear, scoped work such as a new feature. The default on Opus 5.5, Sonnet 5.5 and Haiku 5.5 |
| `high` | Work where edge cases matter, such as fixing a bug in existing code |
| `xhigh` | Deeper reasoning at higher token spend |
| `max` | Hard problems Claude works through alone, such as hunting security holes. Can overthink; test before using widely |

Set it with `/effort`, `--effort`, `CLAUDE_CODE_EFFORT_LEVEL`, or `effortLevel` in settings.

## Defaults for agents

These are house defaults, not rules from the docs. Agents run on Sonnet. Only read-only collection goes lower, and a bigger model needs the user's approval on a card.

| Agent's job | Model and effort |
|---|---|
| Searching, reading, collecting files or logs | `haiku`, medium |
| Everything else: building, reviewing, writing tests, planning, judging trade-offs, merging findings, root causes | `sonnet`, medium. Raise to high for planning, trade-offs and unclear root causes |

## Setting an agent's model

This section owns the model order for subagents and teammates.

- A subagent uses the model named on the call, then the agent file's `model`, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the main model.
- A teammate uses the model named in the spawn prompt, then the agent file's `model`, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the lead's model.
- `CLAUDE_CODE_SUBAGENT_MODEL` sets a model for all subagents. Add `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` to force it on every subagent, overriding agent files too.
- Switching `/model` also moves subagents that inherit it.
- Set `model` and `effort` in the agent file's frontmatter to keep one agent on a cheaper model.
- Name the model in the request: "Spawn 4 teammates, use Sonnet for each".
- In a workflow script, pass the model on each `agent()` call for the stages that need less.
