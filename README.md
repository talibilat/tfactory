# tfactory

tfactory is a software factory. A Jira ticket goes in, and a merged pull request
with before and after proof comes out. Every step is checked by a tool, not by
the agent's word, and only the user can waive a gate. It is a set of agent
skills and tools that take a ticket from To Do to a merged pull request. They work in Claude Code, Codex, Cursor and Gemini (Antigravity). Some use [T3 Code](https://github.com/pingdotgg/t3code) features when
they are available and fall back to native tools when they are not.

tfactory was called tstack before. The idea and the layout of this repo come from
[t3dotgg/tstack](https://github.com/t3dotgg/tstack). The skills are my own.

## Skills

| Skill | Say | What it does |
|---|---|---|
| `full-send` | "full send PROJ-123" | Picks the track and does everything below in one go with nobody watching, and stays on the PR until it is merged. Add `as bug`, `as feature` or `as qa-return` to choose the track. |
| `fix-bug` | "fix-bug PROJ-123" | The bug track. Reproduces the bug live, writes a failing test, finds the root cause, plans, builds and proves the fix. |
| `build-feature` | "build-feature PROJ-123" | The feature track. Turns the ticket's acceptance criteria into a checklist, captures the current screen, plans parallel slices, and proves every criterion with its own test and after picture. |
| `qa-return` | "qa-return PROJ-123" | The QA return track. QA reopened a merged ticket: replays QA's exact steps on dev, decides why it failed, fixes it on a new PR from the same branch, and moves the ticket back to Code Review. |
| `blueprint` | "blueprint" | The shared planning steps the three tracks use: picks or takes a ticket, researches with many sub-agents, and writes a checked plan. Typed alone, it picks the track. |
| `reproduce` | (automatic) | Replays a bug step by step, saves the before screenshots and logs, writes a failing test and names the cause. No plan is made until the bug reproduces. If it will not, it says briefly why and how to get unblocked. |
| `proof` | "proof" | Builds one annotated before and after picture per step: before on the left, after on the right, every change circled and numbered, what was asked written on it. Says NOT COMPLETE when the fix does not match the requirements. |
| `ship` | "ship" | Builds the plan with parallel sub-agents, each in its own slice worktree, loops with `inspect` (the crapper and mutator quality gates run only when you ask for them) until it passes, opens the PR and updates Jira. |
| `inspect` | "inspect" | Four code reviewers, a live run and a senior QA check of every acceptance criterion. Scores out of 100. Reviewers also list edge cases, and any case Jira does not cover comes to you with a recommendation. |
| `lane` | "lane" | A private running copy of the app per agent, for screenshots, API calls and logs. `lane compose` works for any Docker Compose project. Aruva has its own profile. |
| `hardening` | "harden the tests" | Runs mutation testing on the change and adds tests for every change the suite misses. `ship` uses it for Gate 2, which runs only when asked. |
| `babysit` | "babysit" | Watches a PR through CI and review, fixes real findings, resolves every comment, stays until merged. |
| `ticket-intake` | Runs first on any Jira ticket | Reads the ticket, searches Jira, code and PRs for duplicates, similar work, work in flight and people who know the area. Says GO, GATHER, DUPLICATE, OVERLAP, HAND OVER or WAIT. A clean GO gets a short note and the work carries on. Anything else stops and asks you. Never changes Jira. |
| `deep-spec` | "deep-spec PROJ-123" | Investigates before anyone builds, and writes no code itself. Checks the ticket's claims against the code, finds work already built or about to merge, reviews security and likely bugs, grills you and runs a council, then rewrites the spec. Posts to Jira only with your yes on the exact text. Then carries on into the build track, unless you add "spec only". |
| `council` | "council" | Gets a review from Grok, Claude Opus and GPT at medium effort, and loops until they agree. |
| `modernize` | "modernize" | Rebases an old PR and decides if it should still exist. |
| `explain-jira` | "explain-jira" + Jira link | Explains the ticket, what each person is asking, and what to do next. |
| `explain-pr` | "explain-pr" + PR link | Explains the PR, what each reviewer is asking, and what to do next. |
| `code-review-sync` | "sync" or a PR link | Standalone, not part of the pipeline. Reviews other people's open uok-* PRs and posts a short emoji-graded GitHub review on each. Never changes code. |
| `guide` | "guide" | Says how each skill works and, mid-chat, where the work stands and what to type next. |
| `plain-talk` | "plain-talk" | Explains any ticket, bug or result in everyday words with real-life examples, no analogy unless asked. |
| `awesome-design-md` | Required before design direction | Chooses a relevant reference from the 84 original design documents. |
| `design-taste-frontend` | Required for website design | Plans and builds the page using the original Taste skill. |
| `img2threejs` | Required for requested image-to-3D work | Builds and checks procedural Three.js assets. |
| `impeccable-design-polish` | Required before completing a design build | Audits and polishes the existing result. |
| `playwright-cli` | Required for web design verification | Checks the running result through the host's permitted browser tools. |
| `unslop` | (automatic) | The writing style for every reply, plan, commit, PR and Jira comment. |
| `agents-first` | (automatic, Claude only) | Runs at the start of every task. When the work splits, asks before spinning up several agents and picks the approach and the model for each. |
| `agents-subagents` | "use subagents" | Helper Claudes inside one session: built-in types, agent files, models, limits. |
| `agents-view` | "claude agents" | Background sessions you hand off and check on later. |
| `agents-teams` | "spawn a team" | A lead and teammates who share a task list and message each other. |
| `agents-messaging` | "tell the other session" | Passing findings and status between your sessions. |
| `agents-workflows` | "use a workflow" | A script that runs dozens of subagents, with saving, resuming and cost limits. |
| `agents-worktrees` | "use a worktree" | A separate copy of the repo per session or agent so edits don't collide. |
| `agents-models` | "which model" | Which model and effort level fits each task and each agent. |
| `postwork` | (automatic) | Reviewer: checks finished work against its ticket. |
| `ticket-prework-review` | (automatic) | Reviewer: checks a ticket and plan before building starts. |

## Mandatory design stack

The [design skills](skills/README.md) contains the original img2threejs, Playwright CLI, Taste, and Impeccable design polish skills, plus the awesome-design-md reference library. The previous design collection has been removed.

These sources are mandatory for design work under [the design policy](DESIGN-STACK.md). All five entries live directly under `skills/`, including a local entry for the reference library. The installer discovers them with the other tfactory skills and links them for Claude Code, Codex, Cursor and Gemini. It also adds the mandatory rule to their global instructions. Blueprint, ship, and inspect apply the stack during planning, building, and review. No combined skill replaces the originals.

The policy keeps the user's minimal design and plain-copy preference. It requires relevant use of every source and evidence for any pending or inapplicable stage. img2threejs is used for requested 3D work; the library is consulted before visual direction; Impeccable polishes the result; Playwright verifies web behaviour through the host's permitted browser tools.

The local checkout is named `tfactory`. Use `make install` on a new machine, or `python3 scripts/install.py --links-only` to repair links after moving it. `make check` includes original-file hash checks, skill links, and Playwright CLI availability.

## The whole flow, for any stack

The flow does not depend on a language. The gates run on Python, TypeScript, JavaScript, Java, Go, Rust and Clojure, and the rest only needs git, a test command and a running copy of the app.

```mermaid
flowchart TD
  J[(Jira ticket)] --> BP[blueprint<br>claim, worktree, research, plan]
  BP --> TR{track}
  TR -- bug --> FB[fix-bug<br>reproduce live, failing test, root cause]
  TR -- feature --> BF[build-feature<br>acceptance checklist, before picture]
  TR -- QA reopened --> QR[qa-return<br>replay QA steps]
  FB --> PB[proof<br>before half]
  BF --> PB
  QR --> PB
  PB --> B[ship: build<br>parallel builders, one slice worktree each]
  B --> BL[re-check start point<br>baseline no worse, scope clean]
  BL --> G1{{Gate 1: crapper<br>only when asked<br>complexity x missing coverage}}
  G1 -- over 6 --> CL[cleaner agent<br>fresh context, max 3 rounds]
  CL --> G1
  G1 -- pass --> G2{{Gate 2: mutator<br>only when asked<br>flip operators, rerun tests}}
  G2 -- survivor or untested line --> HD[hardener agent<br>fresh context, max 3 rounds]
  HD --> G2
  G2 -- all killed --> FC{{flow check<br>flow.py next exits 0}}
  FC -- block --> W[you decide<br>fix it, or sign a waiver]
  W -- fix it --> FIX
  W -- waiver signed --> FC
  FC -- pass --> IN[inspect<br>4 reviewers + live run + QA]
  IN -- findings or live run fails --> FIX[fix round<br>max 5, then ask you]
  FIX --> BL
  IN -- weak test only --> HD
  IN -- edge case not in Jira --> ED[you decide<br>table + recommendation]
  ED -- handle it --> FIX
  ED -- note on same ticket / ignore --> IN
  IN -- needs a big decision --> ASK[search first, then ask you<br>issue in 2 lines + impact score]
  IN -- score 100, live run PASS, edge cases answered --> AP[proof<br>after half, lane]
  AP -- NOT COMPLETE --> FIX
  AP --> PR[PR + Jira comment<br>before and after pictures]
  PR --> BB[babysit<br>CI, review comments]
  BB --> M[merged]
```

| Stage | Who does it | What stops it |
|---|---|---|
| Plan | `blueprint` | A requirement that is not in Jira. It asks you. |
| Build | `ship` builders, one worktree each | A plan that is wrong. The builder stops and says so. |
| Gate 1 | `crapper`, then a cleaner | 3 rounds without a pass, then a card to you |
| Gate 2 | `mutator`, then a hardener | 3 rounds without a pass, then a card to you |
| Flow check | `flow.py next <KEY> --root <root>`, before inspection | Any exit other than 0. Only you can approve a waiver |
| Check | `inspect` | Score under 100, live run FAIL, or an unanswered edge case |
| Close | `ship`, `babysit` | A proof that is NOT COMPLETE |

## Quality gates: crapper and mutator

These gates are off by default. `ship` runs them only when your prompt asks, for example "ship ARPP-123 with the crapper and mutator". Without that, the flow check requires only the baseline tests, and the progress board shows both gate rows as skipped. When you ask, `ship` records it with `flow.py enable` and `progress.py enable`.

Two tools that give a pass or a fail, so no agent has to judge code quality by feel. They are forks of Uncle Bob Martin's [crapper](https://github.com/unclebob/crapper) and [mutator](https://github.com/unclebob/mutator), described in [this interview](https://www.youtube.com/watch?v=zcLPGC-tvgk). Models drift on long rule documents, but a tool that exits non-zero does not.

| Tool | Question it answers | Pass | Fail |
|---|---|---|---|
| `crapper` | Which changed functions are too complex and too little tested? CRAP = CC² x (1 - coverage)³ + CC | exit 0 | exit 2 when the worst score is above the limit (6) |
| `mutator` | Do the tests notice when a line changes? It flips `==` to `!=`, `+` to `-`, and so on, and reruns the tests | exit 0, every mutant killed and no untested (uncovered) line | exit 3, a mutant survived. Exit 0 with uncovered lines also needs tests or your waiver. Exit 2 means the baseline tests fail |

The limit is 6, not the human-sized 4, because agents handle more branches per function than people do. Lower it for a repo with a written reason in the plan.

A failing gate starts a short-lived agent with a fresh context and one job. A cleaner lowers the score. A hardener adds a test that kills the survivor. Each gate allows 3 rounds, then asks you. Full rules are in [skills/ship/references/quality-gates.md](skills/ship/references/quality-gates.md).

Each gate has its own row on the progress board, `crap` and `mutation`, and the inspect rows cannot advance until each gate that was asked for is done. A gate that was not asked for is skipped. The board only shows progress. After each baseline run, crapper run and mutator run, the agent saves the real counts with `flow.py record`. Before inspection starts, `python3 -I ~/.agents/tools/flow.py next <KEY> --root <root>` must exit 0. It reads those results for each changed repo's current commit, never the board. A block goes to you, and only you can approve a waiver. The agent asks you in chat. Only after you say yes does it run `python3 -I ~/.agents/tools/flow.py waive`, which saves a waiver for that repo, check and commit. A new commit needs a new waiver. See [tools/flow-gate.md](tools/flow-gate.md). "full send" is never a waiver.

### Edge cases

Each of the four `inspect` reviewers also lists edge cases that could fail the PR, QA or the Jira acceptance criteria. A case Jira already covers becomes a normal finding. A case Jira does not cover comes to you:

| # | Edge case | How it fails | In Jira? | Recommendation |
|---|---|---|---|---|
| 1 | ARPP-123: a teacher saves a course with no chapters | The page shows a blank error | Not found | Handle it in this PR, a 3-line check |
| 2 | ARPP-123: two admins save at the same moment | The second save overwrites the first | Not found | Note on the same ticket, ship without it |

You answer "Handle it in this PR", "Note on the same ticket" or "Ignore". The answer goes in the decision log in your words, and `inspect` does not pass while a case waits. No new ticket is ever created.

## Examples

Run a whole ticket with nobody watching:

```text
full send ARPP-123
```

Start with a plan only, then build later:

```text
blueprint ARPP-123, plan only
ship ARPP-123
```

Check work somebody else built:

```text
inspect ARPP-123
```

Run the gates by hand on the files you changed. What you see for crapper, on the mutator repo itself without coverage:

```text
$ crapper --changed --base origin/main --threshold 6
CRAP Report
===========
Languages: python

Function       Namespace      CC   Cov%   CRAP
------------------------------------------------
parse_args     mutator.cli    30   N/A    N/A
_select        mutator.engine  9   N/A    N/A
```

With coverage on, a function with CC 9 and 50% coverage scores 9 x 9 x 0.125 + 9 = 19.1, over the limit, so Gate 1 starts a cleaner. Without a coverage report the score is `N/A` and the limit cannot fail, so the gate tells you to rerun with coverage.

What you see for mutator, listing the changes it would try without running tests:

```text
$ mutator --scan src/mutator/model.py
Scan: 5 mutation sites in src/mutator/model.py
  src/mutator/model.py:52 + -> -  [defn/score]
  src/mutator/model.py:53 == -> !=  [defn/score]
  src/mutator/model.py:55 / -> *  [defn/score]
```

A real run executes the tests once per site. If the tests still pass after `+ -> -`, that mutant survived, and the hardener writes a test that fails on it.

Run a private copy of any Docker Compose project, one per agent:

```text
$ lane compose up agent-one
$ lane compose port agent-one web 80
127.0.0.1:55006
$ lane compose up agent-two
$ lane compose port agent-two web 80
127.0.0.1:55007
$ lane compose down agent-one
$ lane compose down agent-two
```

Each lane gets its own containers, network, volumes and port. Rules for the Compose file are in [skills/lane/references/compose.md](skills/lane/references/compose.md).

Harden the tests for a branch by hand:

```text
$ harden origin/main --test-command "npm test"
```

## How they fit together

The pipeline, in order. `full-send` runs the whole chain. Each track has its own start and its own definition of done, then they share the same build, check and close-out.

```mermaid
flowchart LR
  T{track} -- bug --> FB[fix-bug<br>reproduce, failing test, cause]
  T -- feature --> BF[build-feature<br>acceptance checklist, before pictures]
  T -- QA reopened --> QR[qa-return<br>replay QA's steps, verdict]
  FB --> P[blueprint<br>research and plan]
  BF --> P
  QR --> P
  FB --> F1[proof<br>before half]
  QR --> F1
  BF --> F1
  P --> S[ship<br>build, one slice worktree per builder]
  S --> G1[Gate 1 crapper<br>max CRAP 6]
  G1 -- fail --> CL[cleaner agent]
  CL --> G1
  G1 --> G2[Gate 2 mutator<br>--changed]
  G2 -- survivors --> HD[hardener agent]
  HD --> G2
  G2 --> Q[inspect<br>4 reviewers + live QA]
  Q -- findings --> S
  Q -- edge case not in Jira --> U[you decide]
  U --> S
  Q -- score 100 --> L[lane<br>after proof]
  L --> F2[proof<br>after half + check]
  F2 -- NOT COMPLETE --> S
  F2 --> C[ship close-out<br>PR + Jira]
  C --> B[babysit<br>until merged]
```

- `fix-bug`, `build-feature` and `qa-return` use `blueprint` and `agents-first`. `fix-bug` and `qa-return` use `reproduce`.
- `blueprint` uses `ticket-prework-review` and `lane`.
- `reproduce` and `ship` use `proof`. `proof` uses `lane`.
- `inspect` uses `postwork` and `lane`.
- Everything uses `unslop`.

## What each skill can touch

A solid arrow means the skill changes that system. A dotted arrow means it only reads.

```mermaid
flowchart LR
  subgraph Skills
    blueprint
    br[reproduce]
    proof
    ship
    inspect
    lane
    bp[babysit]
    mod[modernize]
    cou[council]
    ds[deep-spec]
    explain-jira
    explain-pr
    guide
  end
  subgraph Systems
    J[(Jira)]
    G[(GitHub)]
    C[(Code worktree)]
    A[(Running app and browser)]
    M[(Other AI models)]
  end
  blueprint -->|claim, status, comment| J
  blueprint -.->|search PRs| G
  blueprint -->|make worktree, failing test| C
  br -.->|read history, add link| J
  br -.-> G
  br -->|failing test, local only| C
  br -->|run, screenshot| A
  proof -->|capture, circle changes, judge| A
  proof -.->|read plan and requirements| C
  ship -->|comment, screenshots, status, worklog| J
  ship -->|push branch, open PR| G
  ship -->|build and commit| C
  inspect -.->|read requirements| J
  inspect -.->|read only| C
  inspect -->|live run| A
  lane -->|start, test, delete a private copy| A
  bp -->|push fixes, reply, resolve| G
  bp -->|fix code| C
  bp -->|update comment| J
  mod -->|rebase and update the PR branch| G
  mod -.-> J
  cou -.->|read only| C
  cou -->|ask three models| M
  ds -.->|read; post only with your yes| J
  ds -.->|read PRs| G
  ds -.->|read only| C
  explain-jira -.->|read only| J
  explain-pr -.->|read only| G
  guide -.->|read only| C
```

| Skill | Jira | GitHub | Code | Running app | Never does |
|---|---|---|---|---|---|
| `blueprint` | Assigns the ticket to you, moves it to In Progress, posts the plan comment | Reads PRs | Makes the worktree, commits one failing test locally | Through `reproduce` and `lane` | Push, or change product code |
| `reproduce` | Reads tickets, links a repeat bug to the old one | Reads PRs and history | Commits a failing test locally | Runs it, takes before screenshots and logs | Push |
| `proof` | Nothing | Nothing | Reads the plan and the diff | Drives a visible Chrome, takes the before and after pictures | Edit code, mark a step as matching without evidence |
| `ship` | Comments, uploads screenshots, moves to Code Review, logs time | Pushes the branch and the proof, opens the PR | Builds and commits inside the worktree | Through `inspect` and `lane` | Merge, force-push, touch production |
| `inspect` | Reads. Drafts bugs, files them only with your yes | Reads the diff | Reads only | Runs every scenario live | Edit code |
| `lane` | Nothing | Nothing | Reads the worktree to build from | Starts and deletes its own private copy | Touch another agent's copy or the shared stack |
| `babysit` | Posts the review-fix and merge updates | Pushes fixes, replies, resolves threads | Fixes what CI and reviewers found | Reruns the live steps a fix touches | Merge, unless you asked in clear words |
| `modernize` | Reads the ticket | Updates the PR's own branch after a rebase | Rebases | Reruns checks | Merge, close, widen the scope |
| `council` | Nothing | Nothing | Reads only | Nothing | Edit anything |
| `ticket-intake` | Reads only | Reads PRs and branches | Nothing | Nothing | Write to Jira, claim, comment or contact anyone |
| `deep-spec` | Reads. Edits the description and posts comments only with your yes on the exact text | Reads PRs | Makes the task worktree, reads only | Nothing | Change code, claim or post without your yes |
| `explain-jira` | Reads only | Nothing | Nothing | Nothing | Post without your yes |
| `explain-pr` | Reads the ticket summary | Reads only | Nothing | Nothing | Post, resolve or push without your yes |
| `guide` | Nothing | Nothing | Reads the task files | Nothing | Change anything |

Every skill stops and asks before these: a force-push or history rewrite, a database migration, anything on shared, staging or production systems, secrets, dependency upgrades, CI changes, and deleting tests.

## What the pipeline promises

- Requirements come from what is written in Jira. Every decision is logged with its source, and a sub-agent that may answer only from Jira grills the plan. A script fails any decision that is not grounded.
- When something is unclear, an agent searches the code and Jira first. A small decision is made without asking and logged. A big one comes to you as one question: the issue in two lines, an impact score out of 10, then the options. QA, the BA and the lead developer are asked only when you cannot answer or the answer changes the work.
- The agent count is always the full plan. Nobody asks you how many agents to run.
- Every message that ends a turn closes with three short parts: what was done, the risks and the next step.
- Nothing passes without a live run. UI changes are proven with UI screenshots.
- A bug is reproduced first, in Docker or a lane, in a visible Chrome window. If it will not reproduce, the agent works on the blocker for up to 3 rounds, then reports it and stops. No plan is made.
- The before and after proof is mandatory. A script checks it at each stage, builds one annotated before and after picture per step (changes circled and numbered, what was asked written on it), and checks the images are on the Jira ticket and in every PR. Only you can skip it, by saying "skip proof".
- Every delivery skill joins the same run for a ticket. Type `inspect`, `ship` or any other one mid-way and it checks what is already verified, does its part and carries on to the end you asked for. "plan only", "spec only", "build only", "hardening only" and "just inspect" stop early as a finished request, not a waiver.
- You get updates in simple words after every step: a progress table, what was just fixed and why, and what is being fixed now. During a long step, also every 10 minutes by day, every hour in the evening, none overnight.
- Every agent the pipeline starts gets the same opening brief: a senior role, quality first, read before editing, test your own work, say what you could not verify. It is in [skills/blueprint/references/agent-brief.md](skills/blueprint/references/agent-brief.md).
- One folder per task, `worktrees/ARPP-1234/fe`, `be` and `ai`, all made by `blueprint`, used by every later skill, and moved to `archived-worktrees/` by `babysit` once the PRs are merged.
- Every skill keeps a temporary to-do list, ticks items with evidence, shows the table, what is left and the blockers in each update, and the list deletes itself when everything is ticked.
- The system is strict. Skills follow their steps in order, and the progress board refuses to skip a stage.
- The chat title is the stage and the ticket, such as `Planning PROJ-123`, `Building PROJ-123` or `Watching PROJ-123`, and changes only when the stage does. `Needs you PROJ-123` means a decision waits on you, `Blocked PROJ-123` means infrastructure trouble. The full table is in "Chat titles" in [skills/blueprint/references/conventions.md](skills/blueprint/references/conventions.md). `explain-jira` uses `JC PROJ-123` and `explain-pr` uses `GC PROJ-123 #45`.

## Install

On a new laptop, one command installs every skill for Claude Code, Codex, Cursor and Gemini, plus the tools the skills run:

```bash
git clone https://github.com/talibilat/tfactory ~/Documents/Projects/tfactory
cd ~/Documents/Projects/tfactory
make install
make check
```

```mermaid
flowchart LR
  M[make install] --> V[.venv in the checkout<br>crapper, mutator, Pillow, tree-sitter]
  M --> N[npm ci<br>lane browser scripts]
  M --> S["~/.agents/skills/&lt;skill&gt;<br>link to the checkout"]
  S --> C["~/.claude/skills"]
  S --> X["~/.codex/skills"]
  S --> R["~/.cursor/skills"]
  S --> G["~/.gemini/config/skills"]
  M --> T["~/.agents/tools<br>link to tools/ in the checkout"]
  M --> B["~/.local/bin<br>crapper, mutator, harden, lane"]
```

| What it installs | Where |
|---|---|
| Every skill, as a link to this checkout | `~/.agents/skills/`, then linked into `~/.claude/skills/`, `~/.codex/skills/`, `~/.cursor/skills/` and `~/.gemini/config/skills/` |
| Every CLI tool the skills run (see [tools/README.md](tools/README.md)) | `~/.agents/tools/`, a link to `tools/` in this checkout |
| crapper and mutator (source in `tools/`) | `.venv/` inside the checkout |
| The lane browser scripts | `tools/lane/node_modules/` |
| Short commands `crapper`, `mutator`, `harden`, `lane` | `~/.local/bin/` (add it to PATH) |

The skills are links, so a `git pull` updates every agent at once. Run `make install` again after a pull that changes `requirements.txt` or the bundled tools. An existing skill folder that is not a link to this checkout is left alone and reported.

`make check` runs each tool once and fails if one is missing.

## Setup

There is nothing to fill in before the first run. The skills ask for what they need, once:

- **Jira and repos.** On first run, `blueprint` writes `skills/blueprint/references/setup.md` from your Jira and git tools and asks for the rest. Add the names of your BA, QA and lead developer there.
- **Jira API token.** Needed only to upload screenshots to tickets. The skill asks for it once and saves it in `~/.config/tstack/jira.env`, outside the repo.

## Requirements

- An Atlassian Jira connector in your agent.
- An authenticated [GitHub CLI](https://cli.github.com) (`gh`), and git.
- `python3` for the progress board, the PR status script and the Jira upload.
- Python 3.11 or newer, Node.js with npm, and `make`.
- Docker with Compose v2, for `lane`.
- A test command for each repo, with coverage turned on. Gate 1 needs a coverage report to score anything.
- `council` needs sub-agents on other providers' models. T3 Code does this with `delegate_task`.
- `lane compose` works with any project that has a Docker Compose file. The Aruva profile of `lane` also needs `skills/lane/references/setup.md`.

`postwork` also reads Matt Pocock's `code-review` skill. That file is not in this repo. Copy it to `skills/postwork/references/matt-code-review.md`.

Optional reviewers, used when installed: `interrogate` and `blast-radius` (pstack), `ponytail-review`, `thermo-nuclear-code-quality-review`, `grilling`, `diagnosing-bugs`, `tdd`. A missing reviewer shows as NOT RUN.

## Run agents first (Claude Code)

The `agents-*` skills come from the Claude Code docs pages on
[subagents](https://code.claude.com/docs/en/sub-agents),
[agent view](https://code.claude.com/docs/en/agent-view),
[agent teams](https://code.claude.com/docs/en/agent-teams),
[cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging),
[workflows](https://code.claude.com/docs/en/workflows),
[worktrees](https://code.claude.com/docs/en/worktrees) and
[model configuration](https://code.claude.com/docs/en/model-config).
`agents-first` reads the others when it picks an approach.

To run `agents-first` on every task, add this line to `~/.claude/CLAUDE.md`:

```text
When Claude is the main model, start every task with the agents-first skill: read and apply `~/.agents/skills/agents-first/SKILL.md`. When the task splits across agents, always ask before spinning them up.
```

## Make them yours

These are starting points. Edit them. Whatever you type after a skill name outranks the skill's own rules, so "blueprint PROJ-123, plan only" or "updates every 30 minutes" just works.

## License

[MIT](LICENSE)
