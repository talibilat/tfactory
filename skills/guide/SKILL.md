---
name: guide
description: The guide to the tfactory skills (ticket-intake, full-send, fix-bug, build-feature, qa-return, blueprint, reproduce, proof, ship, inspect, lane, babysit, council, deep-spec, hardening, postwork, ticket-prework-review, modernize, explain-jira, explain-pr, code-review-sync, unslop, agents-first). Says when and how to use each one, where the work stands from the middle of any chat, and what to do next. Also lists every skill installed on this machine. Use when the user types guide, asks what to do next, which skill fits, how a skill works, or which skills exist. IMPORTANT: Read ~/.agents/skills/guide/SKILL.md (not ~/.t3).
---

Never assume a requirement. Check Jira for the latest requirements before acting. When something is unclear or blocks the work, follow "Decisions and blockers" in `~/.agents/skills/blueprint/references/conventions.md`: search the code and Jira first, decide small things yourself, and bring only big decisions to the user, as a two-line issue with an impact score.

# guide

Give directions and keep the answer short. Answer from the chat, the files on disk and the skill files, never from memory. Change nothing: this skill only reads and explains.

Pick the branch that fits what the user asked. A bare `guide` in a chat with work in it means "Where am I". A bare `guide` in an empty chat means "How the pipeline works".

## To-do list

Make a short temporary to-do list and tick each item as you finish it:

```
python3 -I ~/.agents/tools/todo.py new guide "Read the chat" "Read the board and the task files" "Say where the work stands and what blocks it" "Give the one thing to type next"
```

See "To-do lists" in the conventions file.

## Where am I, and what next

1. Read the chat above: the task, the last skill that ran, the last thing that finished or failed.
2. Run `python3 -I ~/.agents/tools/progress.py list` from the chat's project folder, then `progress.py show <KEY>` for the task in this chat. With no board, look at which `.scratch/<KEY>-*` files exist and place the work in the table below.
3. Answer in this order: the task in one line, the board table, the stage the work is in (the chat title's first word, see "Chat titles" in the conventions file) and what is blocking it, and the exact thing to type next. Typing any delivery skill again joins the same run and resumes from what is verified (see "One run per ticket").

| What exists | The work is at | Type next |
|---|---|---|
| Nothing, empty chat | The start | `full send PROJ-123` to do everything in one go. Or the track: `fix-bug PROJ-123`, `build-feature PROJ-123`, `qa-return PROJ-123`. `blueprint PROJ-123` picks the track for you |
| A problem or error in the chat, no files | The start, with the task already described | `fix-bug` for a bug, `build-feature` for new behavior (each takes the problem above as the task) |
| QA reopened a merged ticket | The QA return track | `qa-return PROJ-123`, or `qa-return PROJ-123 <comment link>` |
| `-ticket.md`, no `-repro.md` | The track's before step | The track skill on the ticket file's first line, with the key, to resume |
| `-repro.md` says `Reproduced: no` or `already fixed` | Stopped at the reproduce gate, no plan on purpose | Read the could-not-reproduce report, give the missing detail, then the track skill with the key |
| `-qa-return.md` verdict is `not deployed`, `new scope` or `not reproduced` | A QA return stopped on purpose, with a draft for you | Read the draft, say yes to post or create it, or give the missing detail |
| `-repro.md` says `Reproduced: yes` or `not a bug` and `before/` proof, no `-plan.md` | Research and planning | The track skill with the key, to resume |
| `-plan.md`, no build commits in the worktree | Planned, ready to build | `ship <KEY>` |
| Build commits, the `crap` or `mutation` row skipped on the board | Built, gates off by default | `ship <KEY>` goes to `inspect`. Add "with the crapper" or "with the mutator" to the call to run them |
| `flow.py next <KEY> --root <root>` does not exit 0 | Blocked before inspection on purpose | Fix what it says is missing, or tell the agent in chat to waive it. The agent then runs `flow.py waive`, as "Waivers" in `~/.agents/tools/flow-gate.md` says |
| Build commits, no `-reviews.md` | Built, not checked | `ship <KEY>` (it calls `inspect`) |
| `-reviews.md` below 100, or a live run FAIL | In the fix loop | `ship <KEY>` to run the next round |
| Score 100 and QA Done, `after/` incomplete | After proof missing | `ship <KEY>` (step 5, with `lane`) |
| PR open | The PR watch | `babysit <PR link>`, or "check the PR" |
| An old PR that fell behind | Needs a decision | `modernize <PR link>` |
| Comments you do not follow | Needs explaining | `explain-jira <Jira link>` or `explain-pr <PR link>` |
| `pair.py` says NOT COMPLETE | The after picture does not match what was asked, so the work is not finished | `ship KEY` fixes the items it lists and tries again |
| `proof.py` prints FAIL | A proof gate is stopping the work on purpose | Fix the line it names. Never skip it. Only you can, by saying "skip proof" |
| A card or question waiting | Blocked on a big decision only the user can make | Answer the question shown |

Done when the user knows the stage and has one thing to type.

## How the pipeline works

Show this table, then one line on how the stages follow each other. The order and rules are in `~/.agents/skills/blueprint/references/conventions.md`. Read a skill's own `SKILL.md` before explaining it in detail.

| Skill | When to use it | How to use it | What you get |
|---|---|---|---|
| `full-send` | You want the whole job done while you are away | `full send PROJ-123`, or `full send` under a problem in the chat | Every stage below in order, with no questions, and the chat stays on the PR until it is merged |
| `fix-bug` | A bug: something that worked, or should work, and does not | `fix-bug PROJ-123`, or `fix-bug` under an error in the chat. Add `plan only`, `build only`, `agents 3`, `no agents` | Reproduced bug, failing test, root cause, plan, build, before and after proof, PR |
| `build-feature` | A story or task: new or changed behavior | `build-feature PROJ-123`, or `build-feature` with the idea in your own words | Acceptance checklist with Jira quotes, before pictures, parallel slices, a test and an after picture per criterion, PR |
| `qa-return` | QA reopened a ticket after its PR was merged and deployed to dev | `qa-return PROJ-123`, `qa-return PROJ-123 <comment link>`, or `qa-return <PR link>` | QA's steps replayed, a verdict, a fix on a new PR from the same branch, ticket back to Code Review |
| `blueprint` | The shared planning steps the three tracks use. Typed alone, it picks the track | `blueprint` alone in an empty chat asks 1 to 4 short questions (random or specific ticket, then priority, epic, ticket). `blueprint PROJ-123` picks the track and starts it. `just blueprint` stops after the plan | A claimed ticket, a worktree, research from many sub-agents, a decision log backed by Jira quotes, a Jira-only grilling of the plan, a checked plan with a checklist |
| `reproduce` | `blueprint` calls it for every bug. Type it yourself to reproduce a bug or check one that came back | `reproduce PROJ-123` | Step by step repro on the current code, before screenshots and logs, a failing test, the root cause, and the history when it is a repeat. When it will not reproduce, a short report of why and how to get unblocked, and no plan |
| `proof` | A bug needs a before and after picture. `reproduce` calls it for the left half, `ship` and `inspect` for the right half. Type it to check one yourself | `proof before KEY` or `proof after KEY` | One annotated picture per step: before left, after right, changes circled and numbered, what was asked written on it, and COMPLETE or NOT COMPLETE |
| `ship` | After the plan. The track skill starts it by itself | `ship PROJ-123`. With no plan it runs the track first. Adding "build only" builds without QA or a PR | Parallel builders, each in its own slice worktree, the crapper and mutator quality gates (only when the call asks for them), the `inspect` loop until the score is 100, after proof, a PR and a Jira comment with before and after screenshots, then the PR watch until merge |
| `hardening` | The mutator gate was asked for and finds a surviving mutant or an untested changed line, or you want stronger tests | `hardening`, or `hardening only` to stop after it | Mutation testing on the changed code, then tests that fail for each survivor and each uncovered line. Chat named `Testing <KEY>` |
| `inspect` | `ship` calls it after the build. Type it yourself to check any ticket, branch or PR | `inspect PROJ-123` | Four code reviewers, a live run, every acceptance criterion checked, a score out of 100 and a verdict |
| `postwork` | You want finished work checked against its local ticket file. `inspect` uses it as one reviewer | `postwork`, with the ticket file or branch | A score out of 100, a threat model and a hunt for proven problems. It reports only and changes nothing |
| `ticket-prework-review` | A local ticket file must be checked before anyone builds it | `ticket-prework-review`, with the ticket number, path or file | A score out of 100, a plain report with numbered changes, and edits to the ticket only after your yes |
| `lane` | Whenever the app must run for real: before proof, live run, after proof. The other skills call it | `lane`, or let the pipeline call it | A private copy of Aruva per agent, UI screenshots, API transcripts and logs. Queues when memory is short, caps container memory, and closes every lane when testing ends |
| `babysit` | A PR is open and must reach merge. `ship` calls it | `babysit <PR link>` | Failed checks fixed, every comment answered and resolved, the branch kept up to date, until merged |
| `council` | A plan, a change or a decision deserves a second, third and fourth opinion | `council`, with the thing to review | Grok 4.7, Claude Opus 5.5 and GPT Sol at medium effort, scored out of 10, repeated until they agree |
| `ticket-intake` | Runs first, on its own, whenever you give a Jira ticket for any work | `ticket-intake PROJ-123`, or just give the ticket | A verdict (GO, GATHER, DUPLICATE, OVERLAP, HAND OVER or WAIT) with related tickets, PRs and people as proof. A clear GO gets a short note and the work carries on. Anything else stops and asks you. It changes nothing in Jira |
| `deep-spec` | A ticket needs a deep look and a rewritten spec before anyone builds it | `deep-spec PROJ-123`, plus any links with notes. Add `spec only` to stop after the spec | Every ticket claim checked, work in flight found, security and bug review, grilling and a council, a spec where every line has a source. Jira changes only with your yes. Chat named `Spec <KEY>`. Then the run carries on into the build track (`fix-bug`, `build-feature` or `qa-return`) once the open questions are answered, unless you said `spec only` |
| `modernize` | An old PR has fallen behind | `modernize <PR link>` | A verdict (MODERNIZE, REWORK or CLOSE) and a rebased branch when it should live |
| `explain-jira` | Someone commented on a ticket and you want it explained | `explain-jira <Jira link>` | What the ticket is, what each person asks, what to do next. Chat named `JC <KEY>` |
| `explain-pr` | A PR has review comments you want explained | `explain-pr <PR link>` | What the PR is for, what each reviewer asks and whether they are right, what to do next. Chat named `GC <KEY> #<PR>` |
| `code-review-sync` | You review other people's uok-* PRs. Not part of the pipeline, nothing calls it | `sync`, or `code-review-sync <PR link>` | A short emoji-graded GitHub review on each new or changed PR, approved only when no 🔴/🟠 and CI is clean. Never changes code |
| `unslop` | Always on. Every reply, plan, commit, PR and Jira comment goes through it | Nothing to type | Plain, short writing |
| `who-to-ask` | A blocker needs a person, or you want to know who owns something on Aruva. Private to this machine | `who-to-ask`, with the blocker | The right person and role, and a question written for them, posted only on your yes |
| `plain-talk` | When a ticket, a result or a skill needs explaining in everyday words | `plain-talk PROJ-123`, `plain-talk ship` | A short story with a real-life example |
| `agents-first` | Always on at the start of a task when Claude is the main model | Nothing to type | A check of whether the task splits across agents, then the plan, started without asking how many. It points to `agents-subagents`, `agents-view`, `agents-teams`, `agents-workflows`, `agents-worktrees`, `agents-messaging` and `agents-models` |

The flow: the track skill (`fix-bug`, `build-feature` or `qa-return`) sets the full agent plan without asking, takes the before proof its own way, and runs the shared `blueprint` steps to plan. `fix-bug` and `qa-return` call `reproduce` on the way. `ship` builds and calls `inspect`, and the two loop until both are satisfied. `lane` runs the app for every live step. `ship` then opens the PR and updates Jira with the before and after proof, and `babysit` stays with the PR until it is merged. The progress table and a plain update come after every step, as "Updates" in the conventions file says. The chat title shows the stage, such as `Building PROJ-123`.

How the work decides things: when something is unclear, an agent searches the code and Jira first. A small decision is made without asking, and a big one comes to you as one question: the issue in two lines, an impact score out of 10, then the options. QA, the BA and the lead developer are asked only when you cannot answer or the answer changes the work. See "Decisions and blockers" in the conventions file. Every message that ends a turn closes with the stop summary from "When you stop" in `unslop`.

## Which skill for this

For design work, read `~/.agents/design-stack.md`. The five separate entries are `awesome-design-md`, `design-taste-frontend`, `img2threejs`, `impeccable-design-polish`, and `playwright-cli`. Each lives directly in tfactory's `skills/` folder. Follow the policy's applicability rules and name the skills and reference being applied in design progress updates.

For a task the pipeline covers, name the skill from the table above and the exact text to type. For anything else, run the scanner with `--find <word>`, read the `SKILL.md` of the two or three best matches, and recommend one with the exact name to type.

## What does this skill do

Read its `SKILL.md` and explain it in a few plain sentences with an everyday example: when to use it and what to type.

## Which skills do I have

1. Run the scanner:

   ```
   python3 -I ~/.agents/tools/skills.py
   ```

   Add `--project <repo path>` for each repo the user is working in. Add `--agent claude|codex|cursor|gemini` to show one agent, or `--find <word>` to search. `--json` gives the raw records.
2. Add the built-ins. Claude Code ships some skills inside the app (for example `code-review`, `simplify`, `loop`, `schedule`, `init`) with no file on disk. Compare this session's skill list with the scanner output and add each skill the scan missed as a row marked "built-in (from this session)".
3. Show the tables grouped as the scanner groups them, then one line with the totals per agent.

Rules for the listing:

- Count a skill once even when several folders link to the same file. The scanner does this by following symlinks.
- Name collisions are real: `code-review` in `~/.agents/skills` differs from Claude Code's built-in `code-review`, and plugin skills carry a prefix (`pstack:tdd` is not `tdd`). Show the prefix.
- A skill marked "you only" has `disable-model-invocation: true`. Only a person typing its name can start it.
- If the scanner fails or a location is missing, say which one and why.

Where each agent loads skills from is in `references/locations.md`. Read it when a count looks wrong or a new agent is added.
