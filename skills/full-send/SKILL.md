---
name: full-send
description: Takes a ticket, a bug or a request all the way to a merged PR in one go, with nobody watching. Picks the track (fix-bug, build-feature or qa-return), then runs it through ship, inspect, lane and babysit, and stays on the PR until it is merged. Use when the user says "full send".
---

Never assume a requirement. Check Jira for the latest requirements before acting. When something is unclear or blocks the work, follow "Decisions and blockers" in `~/.agents/skills/blueprint/references/conventions.md`: search the code and Jira first, decide small things yourself, and bring only big decisions to the user, as a two-line issue with an impact score.

Do only what this skill says, in its order, and never step outside the system (see System rules in the conventions file).

# full-send

The user said "full send" because they are not watching this chat. You own the work from now until the PR is merged and Jira is up to date. Use it only when the user asked for it in clear words.

Read `~/.agents/skills/blueprint/references/conventions.md` first. Everything there applies.

## To-do list

Before the first step, make a temporary to-do list from this skill's steps:

```
python3 -I ~/.agents/tools/todo.py new full-send --key <KEY> --from ~/.agents/skills/full-send/SKILL.md
```

Leave out `--key` when the task has no key. Tick each item when its Done condition is met, with evidence: `todo.py tick full-send --key <KEY> N --note "<proof>"`. Mark a stuck item with `todo.py block`, and add a step you find later with `todo.py add`. Show the list with every update. The list deletes itself when the last item is ticked. See "To-do lists" in the conventions file.

## What "full send" allows

- Every hand-off between skills, with no card and no question.
- Every test method the proof needs: the browser, the user's computer and terminal, lanes, screenshots. This request replaces any "ask before testing" rule, for this task only. The memory rules still apply: wait in the `lane up` queue, run heavy jobs through `lane heavy`, and close every lane when testing ends.
- Every item on the "Never ask" list in the conventions file.

It does not allow the items on the "Ask first" list, a merge, a waiver of any check (the flow check before inspection included), or anything touching production. Only the user can approve a waiver, as "Flow check before inspection" in the conventions file says.

`full-send` joins the ticket's run, as "One run per ticket" in the conventions file says. On a ticket that already has a run, it resumes from what is already verified. The chat title follows "Chat titles" in the same file.

## Steps

1. **Pick the track and plan.** Pick the track as `blueprint` step 1 says: `as bug`, `as feature` or `as qa-return` in the call wins, then a merged PR with a newer QA comment means `qa-return`, issue type Bug means `fix-bug`, and Story or Task means `build-feature`. Run that track's skill with everything the user wrote, up to its plan. It runs its full agent plan without asking. It claims the task, renames the chat, takes the before proof, researches and writes the plan.
   Done when `blueprint` step 9 has posted the plan and the simple explanation, and `gate before` printed PASS. A bug that will not reproduce is worked on for 3 rounds first (`reproduce` step 4). If it still will not, or a QA return's verdict stops the work, the run ends here, with the report and a question.
2. **Build and check.** Run `ship`. It builds with one builder per slice worktree, calls `inspect`, fixes what `inspect` finds, and repeats until the gate passes.
   Done when the track's definition of done holds, the score is 100, the live run passed and the QA verdict is Done or Done with notes, all on one commit.
3. **Prove.** `ship` step 5 takes the after proof with `lane` and calls `proof after`, which fills the right half of each picture, circles every change and checks it against what was asked. `Proof: NOT COMPLETE` means the work is not finished, and `ship` fixes it and tries again.
   Done when `gate after` printed PASS and the comparison images exist.
4. **Open the PR and update Jira.** `ship` close-out.
   Done when `proof.py verify` printed PASS: the comparison images are on the Jira ticket and in every PR description.
5. **Babysit.** Run `babysit` on every PR. Fix CI, clear every warning (fix it, or write why it cannot be fixed), answer and resolve every comment, keep the branch up to date. After each push, run the live steps the fix touches and add the fresh proof.
   Done when CI is green, nothing is unresolved, and the ticket is in Code Review with a worklog.
6. **Stay until merged.** Keep the watch running. Come back for every new comment, failed check or conflict. Never merge the PR yourself, unless the user wrote "full send and merge" and the repo's rules allow it.
   Done when GitHub reports the PR as merged.
7. **Finish.** `babysit` archives the whole task folder to `archived-worktrees/<KEY>/`. Post the last Jira update, stop the watch, and report in chat: the PR link, the merge commit, the before and after proof, the score, the hours logged, and each decision you made for the user.

## Staying alive

Ending the turn without a watcher or a running sub-agent stops the work, because nobody will prompt you again. While sub-agents run, end the turn and let their completion wake you. While the PR is open, wait with `watch_pull_request`, as `babysit` says. The chat stays open until step 7 is done.

Updates follow the Progress board section of the conventions file: the table, what you just fixed and why, and what you are fixing now, in simple words. Jira follows the Jira updates section.

## When to ask

A question in a normal message goes unseen. Use `AskUserQuestion`, so the chat shows it is waiting, and put all the context in the question. Ask only when you cannot continue alone:

- the bug will not reproduce or is already fixed (no plan is written, so `full-send` stops there with the short report of why and how to get unblocked), or the change cannot be proven
- a requirement is missing or sources conflict, the search in "Decisions and blockers" in the conventions file found no answer, and the answer changes what gets built
- the next step is on the "Ask first" list
- the review loop is stuck, or the PR cannot pass and you cannot fix why
- the flow check before inspection blocks
- another PR makes this one obsolete

Decide everything else yourself and list those decisions in the report. If the question tool gives no answer, leave the PR open and start your final message with the question.
