---
name: babysit
description: Watches a pull request through CI and review until it is merged. Fixes failed checks, answers and resolves every review comment, and keeps the branch up to date. Use when the user says "babysit", asks to watch, monitor or check a PR, or when ship close-out reaches the PR watch.
---

Never assume a requirement. Check Jira for the latest requirements before acting. When something is unclear or blocks the work, follow "Decisions and blockers" in `~/.agents/skills/blueprint/references/conventions.md`: search the code and Jira first, decide small things yourself, and bring only big decisions to the user, as a two-line issue with an impact score.

Be strict and vigilant. Do only what this skill says, in its order, and never step outside the system (see System rules in the conventions file).

# babysit

Stay with a PR until it is merged, with no failed checks and no warnings left. Bots and people both leave useful comments and both can be wrong, so check each against the code before you change anything.

Input: a PR link or number. Read `~/.agents/skills/blueprint/references/conventions.md` for the git identity, the Jira rules and the evidence rules.

This skill joins the ticket's run, as "One run per ticket" in the conventions file says. After every step, update the `ship-merge` row and post the board. Rename the chat only when the stage changes, as "Chat titles" says: `Watching <KEY>` while the PR is open, `Done <KEY>` after the archive. Keep the task folder until every required PR is merged.

## To-do list

Before the first step, make a temporary to-do list from this skill's steps:

```
python3 -I ~/.agents/tools/todo.py new babysit --key <KEY> --from ~/.agents/skills/babysit/SKILL.md
```

Leave out `--key` when the task has no key. Tick each item when its Done condition is met, with evidence: `todo.py tick babysit --key <KEY> N --note "<proof>"`. Mark a stuck item with `todo.py block`. Add a step you find later with `todo.py add`. Show the list with every update. The list deletes itself when the last item is ticked. See "To-do lists" in the conventions file.

## 1. Look at the PR now

```
python3 -I ~/.agents/tools/pr-status.py <org>/<repo> <number> --state .scratch/<KEY>-pr-<repo>.json
```

It makes one call and prints about 1 KB of JSON: PR state, CI result, review decision, open threads, new comments since the last check, what to do next and when to check again. Act on `next`. With several PRs, run it once per PR.

## 2. Wait without wasting tokens

One watcher per PR. Never write a `sleep` loop, a polling loop or `gh --watch`.

- In T3, handle what is already there, then call `watch_pull_request` and end the turn. It wakes the chat on a failed check, green checks, a review, a comment or a conflict. Only the chat that owns the PR watches it, never a sub-agent.
- In another agent with a scheduler, schedule the status script at `check_again_in_minutes`: 10 while CI runs or anything is open, 60 once CI is green and nothing is open. With no scheduler, tell the user to say "check the PR".
- A wake where `next` starts with "wait" needs no chat message. End the turn.
- Open PR pages, full logs or comment threads only when `next` points to them.

## 3. Fix failed checks

Read only the failing job: `gh run view <id> --log-failed | tail -80`. Tell a real failure from a flaky runner. Fix real ones with the `fix-ci` skill, or by hand without it. Work in the task folder `<root>/worktrees/<KEY>/<short>`. If it was archived, move it back with the command in its `archive.md`.

## 4. Clear the warnings

Green checks can still carry warnings, and they are part of the job. Look for them after every push, even when every check passed.

1. **Collect them.** For each check run on the head commit, read its annotations: `gh api repos/<org>/<repo>/check-runs/<id>/annotations --jq '.[] | select(.annotation_level!="notice") | [.path,.start_line,.annotation_level,.message]'`. Then read the warning lines of each job log: `gh run view <id> --log | grep -i -E "warn|deprecat" | sort -u | head -60`. Include lint, type check, build, test and security scan output, and bot warning comments. Write each one to `.scratch/<KEY>-warnings.md` as a row: where, what it says, source (check or log), verdict.
2. **Judge each one against the code**, as for a comment. Take the first verdict that fits:

   | Verdict | What it means | What you do |
   |---|---|---|
   | `fix` | A real problem, or a warning this PR added or touches | Fix it in the cause, not by hiding it |
   | `old` | It was there before this PR (compare with the baseline in the plan or with the default branch) and sits outside the files this PR changes | List it. Fix it only when the user says so |
   | `noise` | The tool is wrong, or the warning comes from a package we do not control | Write the reason in the PR. Silence it only with a narrow rule that has a comment saying why |

3. **Never hide a warning to make it disappear.** Do not turn off a rule, raise a threshold, add a blanket ignore or lower the log level. A warning that cannot be fixed needs a written reason (`noise`), and the user hears about it.
4. **Fix, check and push** as in step 5 (the comments step): run the baseline commands, run the live steps the fix touches, commit `<KEY>: clear warnings (<short>)` and push.
5. **Look again** after the new run finishes, since a fix can bring new warnings. Repeat until every warning is `fixed`, `noise` with its reason written in the PR, or `old` and listed for the user. At most 5 rounds. A sixth means something is stuck: stop and tell the user what is left and why.

Done when `<KEY>-warnings.md` has a verdict on every warning, no `fix` row is left open, and the latest run shows none that you have not judged.

## 5. Answer every comment

For every item in `unresolved_threads` and `new_activity`, from a bot or a person, and only for comments newer than the last push:

1. Read the comment and the lines around it. Check the claim against the code.
2. Decide. Fix it when it is right. Answer with a reason when it is wrong or outside the ticket. When it asks for something outside the ticket, contradicts the plan or needs a product decision, take it down the ladder in "Decisions and blockers" in the conventions file: Jira's words first, your own call when it is small, the user when it is big.
3. To fix: make the change, run the baseline commands, and run the live steps the change touches. Save fresh proof and add it to the evidence branch. Commit `<KEY>: address review comment (<short>)` and push. If the fix changes more than 50 lines or adds files, run `inspect` again.
4. Reply on the thread with the commit and what changed, or with the reason. Then resolve it:

   ```
   gh api graphql -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -f id=<thread_id>
   ```

   Plain PR comments and review bodies get a reply with `gh pr comment`.
5. Run the status script again.

Keep the PR the size the ticket needs, since review loops grow a PR one small fix at a time. Fix real bugs in the intended case. Decline extra tests, guards for cases that cannot happen and unrelated cleanups with a written reason, and list them as follow-ups.

Done when `unresolved_count` is 0 and nothing new is waiting.

## 6. Keep the branch up to date

When the status shows a conflict or a branch that is behind, rebase onto the fresh default branch, run the checks and push with `--force-with-lease` against the head you saw before the rebase. This is the only force-push allowed. A branch marked `git config branch.<branch>.syncMode merge` (a QA return sets it) is never rebased: merge `origin/<default branch>` into it, run the checks, and push without force. If another PR already solved the same problem, stop, tell the user, and ask before closing anything. For a PR that has sat for weeks, use the `modernize` skill first.

## 7. Stay until merged

The PR is good when CI passed, every warning is judged and fixed (or explained), there are no conflicts, `unresolved_count` is 0 and no new comment is unhandled. Tell the caller (`ship` then moves the ticket to Code Review and logs work) and keep watching.

- A new comment, a failed check, a new warning or a conflict: go back to the matching step.
- Approved but not merged: wait. Never merge the PR yourself, unless the user asked for the merge in clear words and the repo's rules allow it. Right before such a merge, fetch and check that the branch is up to date and green.
- `state` is MERGED: call `unwatch_pull_request`. When every required PR of the task is merged ("Required PRs" in the conventions file says which PRs those are), archive the task folder, then post the last Jira update, rename the chat to `Done <KEY>` and tell the user:

  ```
  ~/.agents/tools/worktree.sh archive <root> <KEY> --merged --scratch .scratch
  ```

  It moves the whole `<root>/worktrees/<KEY>/` folder, every repo worktree inside it, to `<root>/archived-worktrees/<KEY>/`. It copies the task files (ticket, plan, reviews, evidence) into `scratch/` there and writes `archive.md` with each repo, branch, last commit and the command to move it back. It refuses while a worktree has uncommitted changes. Then show the list and ask the user. Give the archive path in the final message.
- `state` is CLOSED without a merge: keep the task folder, report it and ask what to do next.

When you stop for any other reason (blocked or waiting on the user), call `unwatch_pull_request` first, so the chat shows it needs attention.
