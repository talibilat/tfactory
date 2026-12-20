---
name: proof
description: Builds the annotated before and after picture for a bug fix or change, and checks it against the requirements. Says "NOT COMPLETE" when it does not match. Called by reproduce (before half) and ship or inspect (after half). Use when the user says "proof", or when a before or after picture is needed. IMPORTANT: Read ~/.agents/skills/proof/SKILL.md (not ~/.t3).
---

Never assume a requirement. Check Jira for the latest requirements before acting. When something is unclear or blocks the work, follow "Decisions and blockers" in `~/.agents/skills/blueprint/references/conventions.md`.

Follow "System rules (strict)" in that file. Do only what this skill says, in its order.

# proof

One picture per step that a reviewer can read in ten seconds: the bug on the left, the fix on the right, every change circled and numbered, a line saying what is being looked at and what was asked, and a verdict. It is built in two halves at different times.

Read `~/.agents/skills/blueprint/references/conventions.md` first ("Proof is mandatory", "Live environment", "Evidence"). This skill joins the ticket's run ("One run per ticket"). After every step, record it with `progress.py now` and post the board. The caller sets its own row: `repro` for `reproduce` and `build-feature`, `inspect-qa` for `inspect`, `lane-after` for `ship` step 5. Rename the chat only when the stage changes ("Chat titles"). The tool is `~/.agents/tools/pair.py`, called `pair.py` below, always run as `python3 -I`. Evidence lives in `.scratch/<KEY>-evidence/` (`before/`, `after/`, `compare/`) and the step list in `.scratch/<KEY>-proof.json`. `compare/` keeps the changed pictures in `compare/changed/` and the unchanged ones in `compare/unchanged/` (see "Changed and unchanged steps").

## To-do list

Before the first step, make a to-do list for the mode you are in (first line for `before`, second for `after`):

```
python3 -I ~/.agents/tools/todo.py new proof --key <KEY> "Run pair.py init" "Write looking-at and asked for each step" "Capture the before pictures" "Render the left half" "Check the before half is COMPLETE"
python3 -I ~/.agents/tools/todo.py new proof --key <KEY> "Sync with dev" "Capture the after pictures" "Find every change with diff" "Circle and number every change" "Judge each step against what was asked" "Render and look at every picture" "Check the proof is COMPLETE"
```

Tick each item with evidence (`todo.py tick proof --key <KEY> N --note "<proof>"`) and show the list with every update ("To-do lists" in the conventions file).

## The two modes

| Mode | Called by | When | What it does |
|---|---|---|---|
| `before` | `reproduce` | The bug has just happened | Captures the before pictures, writes the steps and what was asked, and builds the picture with only the left half filled |
| `after` | `ship` (after proof) and `inspect` (live run) | The fix is ready | Captures the same steps, fills the right half, circles every change, checks each step against the requirements, and returns COMPLETE or NOT COMPLETE |

Caller prompts (fill in the brackets):

- Before: `proof before <KEY>. Steps are in .scratch/<KEY>-repro.md. Live environment: <lane or URL>. Method: visible Chrome. Capture the UI first, and terminal output only for a step with no UI. Fill the left half only.`
- After: `proof after <KEY>. Same steps, same place, same account and data. Requirements: .scratch/<KEY>-plan.md checklist and .scratch/<KEY>-decisions.md. Fill the right half, circle and number every change, judge each step against what was asked, and reply COMPLETE or NOT COMPLETE with the items.`

## Capture the UI first, the terminal second

For every step, take the picture where a person would look.

1. **UI.** Real Google Chrome with a visible window on the live environment (a `lane` for Aruva), as `reproduce` sets out. Wait for the page to settle, show the part that matters (scroll or zoom), and save `before/NN-<what>.png` or `after/NN-<what>.png`. Use the same window size for before and after.
2. **Terminal, only when the step has no UI** (an API, worker, CLI or data step). Run the real command, save its full output as `before/NN-<what>.txt` (or `after/`), then make a picture:

   ```
   python3 -I ~/.agents/tools/pair.py textshot <KEY> <N> before|after --title "<the command>"
   ```

   This writes `NN-<what>.png` beside the text file. A step with a UI and a terminal side gets two steps.

## Changed and unchanged steps

Every step says what it expects, and the picture says what happened. Some steps must change (the fix shows up). Some must stay the same (a page the fix must not touch). These two kinds are kept apart so a reviewer can check each group on its own.

**Say what the step expects.** The default is `change`. When the screen must stay the same, say so and give the reason:

```
pair.py item <KEY> N --expect no-change --why-no-change "Adding to the cart must not touch the course list"
```

The reason needs at least three words. `--asked` also counts as the reason. Set this in the before half, when you write the step, not after the pictures come back. A step with `--expect no-change` needs no `--allow-identical` and no `--allow-duplicate`, and nothing is circled on it. Old proof files with no `expect` field mean `change`.

**Every step gets one of three plain results.** Each step's picture, the `check` output and `compare/index.md` all use these words:

| Result | Meaning | Passes? |
|---|---|---|
| CHANGED (as expected) | The after shot differs from the before shot, and a change was asked | Yes |
| NO CHANGE (expected: the reason) | The shots match, and the step said the screen must stay the same | Yes |
| NO CHANGE but a change was asked | The shots match, but the step expected a change. The fix may not be running | No, `check` prints NOT COMPLETE |
| CHANGED but no change was expected | The shots differ, but the step said the screen must stay the same | No, `check` prints NOT COMPLETE |

**Two folders.** `pair.py render` puts each picture where its real result puts it: `compare/changed/` when the shots differ, `compare/unchanged/` when they match. While the after shot is missing, the left half sits in `compare/pending/`. Rendering again moves a picture when its result changes. `compare/index.md` lists "Changed" first, then "Unchanged, as expected", then any step that matched when a change was asked, then steps not captured yet. Each row has the step, purpose, what was asked, the result, the verdict and the picture path.

`pair.py check` and `pair.py shots` print the same two groups, changed first, after the shot table.

**Posting the proof.** The Jira comment and the PR description show the Changed group first, then the Unchanged group under its own heading, so a reviewer looks at what changed before what stayed the same. Take the order and the picture paths from `compare/index.md`.

## Every shot must prove something

Each shot has a one-line purpose: what it shows and why it is here. That line is the step's "looking at" (`pair.py item --looking-at`).

- Each step shows what changed since the previous shot of the same flow: a new page, a state change, an error appearing, a value changing. No shots "just in case", and no second shot of an unchanged screen. The one exception is a step that says `--expect no-change` with a reason: it exists to show that a screen did not change.
- When the change is a small region, crop or zoom to it and say so in the purpose, for example "Cart badge in the header after adding a course, cropped to the badge". Crop the before and the after the same way. The gates fail a picture under 600x300 pixels or 5,000 bytes. Let a crop through with `pair.py item <KEY> N --allow-small "<why>"`. The reason counts only when the step's purpose says crop or zoom.
- Each before and after pair must differ in the area the ticket is about, unless the step says `--expect no-change`. Then the pair must match.
- Name each shot `NN-<what-happens>.png`, where `NN` is the step number, for example `03-save-button-after-empty-course.png`.

`pair.py check` and both `proof.py` gates enforce this. They fail a step whose purpose is generic ("screenshot", "step 1", "page") or repeats another step's, a file name that is not `NN-<words>.png` with the step's own number, a shot that matches another step's shot in the same set (`before/` or `after/`) byte for byte or with no change `pair.py diff` can see (a step with `--expect no-change` is exempt), a picture in `before/` or `after/` that belongs to no step, and a picture that cannot be opened (that one is left out of the comparisons and the table). They also print a table per set: step, file, purpose, and what changed since the previous shot (the share of changed pixels, the changed grid cells and the box they sit in). Read it. A row that says SAME, or a tiny change away from the ticket's area, is a shot that proves nothing. `pair.py shots <KEY> --stage before|after` prints the same table while you capture. Without `--stage`, `shots` and `check` both look at the after set. A picture wider than 1800 pixels is compared at a larger size, so a changed digit in small text on a 4K screenshot still counts.

Only a recorded reason lets a shot through: `pair.py item <KEY> N --allow-duplicate "<why>"` (for example when "nothing happens" is the bug), `--allow-generic "<why>"`, `--allow-name "<why>"`, `--allow-small "<why>"` for a crop, or `--allow-identical "<why>"` when the before and after of a step may look the same. For a step that is meant to stay the same, use `--expect no-change` instead, because it also names the step as unchanged in the picture and the index. The reason needs at least three words, and the table lists every one for the reviewer.

## Mode: before

1. Run `pair.py init <KEY>`. It makes one step per numbered row of `<KEY>-repro.md`. The row's Action becomes "looking at" and its Expected column becomes "asked". To rename a shot later, rename it in the repro file and in `before/` and `after/`, then run `pair.py init <KEY>` again. It takes the new file name and keeps the step's purpose, marks, verdict and reasons. `--force` starts over and drops all of them.
2. Decide for each step whether the screen should change. Mark the ones that must stay the same with `--expect no-change --why-no-change "<why>"`. Then rewrite both lines for each step so a reviewer who has not read the ticket understands them. "Looking at" is the shot's purpose. Use `pair.py item <KEY> N --looking-at "<what this shot shows and why it is here, in one line>" --asked "<what the requirement says should happen, with its source>"`. The source is a BA quote or a ticket key, as in the decision log.
3. Capture the before picture for each step.
4. Optionally circle the bug on the before side: `pair.py mark <KEY> N --box x,y,w,h --label "<what is wrong here>" --sides before`. Boxes use the 900 pixel wide view that `pair.py diff` prints, not the raw screenshot size.
5. Run `pair.py render <KEY>`. Each picture now shows the before on the left and a grey "AFTER fills in when the fix is ready" panel on the right.
6. Run `pair.py check <KEY> --stage before`. It must print `COMPLETE`.

Done when `check --stage before` prints COMPLETE and every step has a left half in `compare/`.

## Mode: after

1. Check that the fix is the code that is running. Sync with dev first, as `ship` step 5 says.
2. Capture the after picture for every step the same way as the before: same steps, window size, account, data and file names.
3. Find what changed: `pair.py diff <KEY> N`. It prints every changed region as a `--box`. A step that says `--expect no-change` should print none. If it prints a region, the screen changed when it should not have.
4. Circle and number each change on the steps that expect one, with a short plain label saying what changed and why it matters. Skip circling on a `--expect no-change` step that shows no change:

   ```
   pair.py mark <KEY> N --box x,y,w,h --label "Chemistry now listed at once (was missing)"
   ```

   - Several changes in one picture get several marks, numbered 1, 2, 3 in the order you add them. The legend under the picture lists them.
   - Use `--type look` (blue) for something the reviewer should check even though it did not change, such as a nearby flow that must still work.
   - Every changed region must be marked. A change that is only noise (a clock, a random id) is declared with `pair.py ignore <KEY> N --box ... --reason "..."`.
   - To start a step's marks again, use `pair.py mark <KEY> N --clear`.
5. **Match each step with what was asked.** Start one fresh, read-only sub-agent (Sonnet medium) so the judge is not the builder. Its brief starts with the agent-brief preamble from `~/.agents/skills/blueprint/references/agent-brief.md` (role: senior QA engineer), then gives these paths: `.scratch/<KEY>-proof.json`, the `before/`, `after/` and `compare/` images (it must open them), the plan checklist and the decision log. Ask for one line per step: `match` or `no-match`, and the reason. It must quote the requirement it checked and must not edit anything. Then look at each picture yourself. Record the result: `pair.py verdict <KEY> N match|no-match --note "<one line: why>"`.
6. Run `pair.py render <KEY>`, then open every picture in `compare/` and look at it. The circles must sit on the real change, the labels must be readable, and the left and right must show the same screen. If one is wrong, fix the mark (`--clear` and mark again) or retake the picture, then render again.
7. Run `pair.py check <KEY>`.

Done when `check` prints `Proof: COMPLETE`.

## What the reply says

- **COMPLETE.** Every step is captured on both sides, every change is circled and labelled, and every step matches what was asked. Reply with `Proof: COMPLETE`, the folder `compare/`, and one line per step, the Changed steps first and the Unchanged steps after them, each with its plain result.
- **NOT COMPLETE.** Something does not match, a change is unmarked, or an image is missing. Reply with `Proof: NOT COMPLETE. The work is not finished yet.` and the list that `check` printed, with each failing step's reason. `ship` treats this as a failed round: it makes a phase 2 plan from the list, fixes the code, and calls `proof after` again. Never mark a step `match` to get past this.

## Never

- Never fill the right half before the fix is running, and never reuse a before picture as an after picture.
- Never mark a step `--expect no-change` to get past an identical shot when the ticket asked for a change. Say it only when the requirement says the screen must stay the same, and give that requirement as the reason.
- Never mark a step `match` unless the picture shows what the requirement asks. When a requirement is unclear, say so and set the verdict to `no-match` with that reason, or ask the user.
- Never circle a place that did not change as though it did. `look` marks are blue and say what to check.
- Never keep a shot that proves nothing, and never record an `--allow-*` reason only to get past the check.
- Never skip the proof. Only the user can, by saying "skip proof" in the call.
- Never leave a browser window, tab or lane open. Run `lane down N` once the last picture is saved.
