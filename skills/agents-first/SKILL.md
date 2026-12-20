---
name: agents-first
description: Default start for every task when Claude is the main model. Decides whether the work splits across agents, picks the approach and model, and starts the max plan without asking how many. Use at the start of every task, and when the user asks how to run work in parallel. IMPORTANT: Read ~/.agents/skills/agents-first/SKILL.md (not ~/.t3).
---

# agents-first

Run this at the start of every task while Claude is the main model. When the work splits, run the plan in step 3. Never ask the user how many agents to start.

## 1. Does the task split?

The task **splits** when any of these is true:

- It has two or more parts that don't depend on each other.
- Answering means reading across many files, logs or web pages.
- It deserves review from several angles, such as security, speed and tests.
- The cause is unclear and several theories can be tested at once.
- The same change repeats across many files.

A quick single step (one answer, a one-line edit), a chain where each step needs the last, or a back-and-forth with the user stays in this chat.

Done when you can name each part, or know there is only one.

## 2. Pick the approach

| The work | Approach | Read |
|---|---|---|
| A side job that would fill the chat with search results, logs or file contents | Subagents | `agents-subagents` |
| Separate jobs the user hands off and checks on later | Agent view | `agents-view` |
| Workers who must discuss and challenge each other's findings | Agent team (experimental) | `agents-teams` |
| Too big for a few subagents: a codebase audit, a many-file migration, research checked across sources | Workflow | `agents-workflows` |
| Several agents editing the same repo | Add a worktree per agent | `agents-worktrees` |
| Sessions the user runs that need to pass findings to each other | Cross-session messaging | `agents-messaging` |

Pick the model and effort for each agent with `agents-models`.

Done when every part has an approach, an agent count and a model.

## 3. Start the max plan

Start one agent for each independent part that is big enough to repay its start-up reading: every research track, every reviewer, one builder per subpart. Do the small parts in this chat. Say the plan in one line (the approach, how many agents, the model each runs) and start.

Three things change this:

- **The user's words.** "3 agents", "no agents" or "do it in this chat" in their message sets the plan until they say otherwise.
- **Machine limits.** The memory rules in "Live environment" in `~/.agents/skills/blueprint/references/conventions.md` cap how many heavy agents run at once. The rest queue.
- **Bigger spends.** A workflow, or a bigger model than `agents-models` gives, still takes one card first. Either can cost many times more than the plan above.

Done when the plan is stated in one line and the agents are starting.

## 4. Run it

Read the skill for the approach you picked and follow it. Start every brief with the preamble in `~/.agents/skills/blueprint/references/agent-brief.md`, with the role filled in. Then brief each agent as a peer: the goal, the files to read, what is already ruled out, and what done looks like. Give each agent that edits the repo its own worktree. Wait for the results and use them. Do not redo work you handed to an agent.

The host's tool rules come first. When the host (for example T3 Code) names the tool for a background agent or an agent on another provider, use that tool.

Done when every agent has reported, their results are merged into one answer, and the user has seen it.
