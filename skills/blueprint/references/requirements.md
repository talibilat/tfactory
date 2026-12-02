# Requirements and project knowledge

Every plan, build and review starts from the original requirement documents, not the ticket text alone. Tickets are summaries.

## The single authority

What the product must do is decided by what is written in Jira: an epic, a ticket, a comment, a linked page or an attachment. Treat those words as the single authority.

- The requirement authors are the BAs listed in `setup.md`. Search for everything each one wrote on the ticket, its parents, the epic and the related tickets, and read all of it. When the list is empty, the authors of the epic and of the requirement tickets are the requirement authors. Say so in the decision log.
- Check the Jira text again at every stage: before planning, before each fix round, and in QA. A new comment can change the answer.
- A requirement that Jira does not settle is a blocker. Take it down the ladder in "Decisions and blockers" in `conventions.md`: search, then decide a small one yourself, then ask the user about a big one. It reaches the BA only on the last rung.
- Text by developers, testers or agents is context. When it conflicts with a requirement author's words, the requirement author's words win.
- Related and future tickets count. Words on a later ticket in the same epic tell you what this change must not break or do early.

## The decision log

Keep `.scratch/<KEY>-decisions.md`. Every decision made while planning, building or fixing gets one row.

```
| # | Decision | Kind | Backed by | Quote or evidence |
|---|---|---|---|---|
| 1 | <what was decided> | requirement | <KEY>, <author>, <date> | "<the exact words in Jira>" |
| 2 | <what was decided> | build choice | <file:line, research file, or test output> | <what it shows> |
| 3 | <what was decided> | judgement | searched: <where the search looked> | <why this call, and why it is small> |
| 4 | <what was decided> | user decision | user, <date> | "<the user's exact words>" |
```

Kind is one of four:

| Kind | When | Needs |
|---|---|---|
| `requirement` | Jira says what the product must do | The Jira source and the exact quote |
| `build choice` | How the code is done | A `file:line` or a research file |
| `judgement` | The search found nothing and the decision is small, so you made it | Where the search looked, and the reason |
| `user decision` | The search found nothing and the decision is big, so the user made it | The user's exact words |

Builders, reviewers and `inspect` all get this file's path.

`~/.agents/tools/grounded.py check` reads this table and the Jira grilling table (`.scratch/<KEY>-reviews/grill.md`) and fails on a requirement with no source or quote, a build choice with no `file:line`, a judgement with no search list or reason, a user decision with no words from the user, a grill answer with no quote, and a requirement that the grilling could not find in Jira.

## Find the requirement documents

Follow the links from the ticket until you reach the source. Stop at 3 hops from the ticket for each branch.

1. The ticket: description, attachments, comments, remote links (`getJiraIssueRemoteIssueLinks`), linked issues.
2. The parent chain: sub-task, task, story, epic, initiative. Read each one's description and links.
3. Confluence pages linked from any of them. Fetch the page, its child pages and its version history titles. Search Confluence for the epic key and the feature name (`searchConfluenceUsingCql`).
4. Attached files (PDF, Word, spreadsheets, designs, API specs). Read what you can. Name what you cannot open.
5. Sibling tickets in the epic that touch the same feature, for decisions that were made later.

## Make sense of versions

- Order the versions by date and version number. The newest approved one wins. Say which one you used and its date.
- A later ticket, comment or change request can override a document. Record the override and where it came from.
- When two sources disagree and nothing says which is newer, that is a conflict. Take it down the ladder in "Decisions and blockers". A small conflict is settled by your judgement and flagged in the PR and the Jira comment. A conflict that changes what gets built is big: it goes under Blockers in the plan and to the user, and in QA it is the verdict "Needs a decision".
- Never invent a requirement. Every requirement in a plan, build or review must trace to Jira (ticket, parent chain, Confluence page or attachment) with the source named. A gap is a blocker for the ladder, and what you decide is logged as a `judgement`, never written as a requirement.

## Keep project knowledge

Keep one notes file per epic (or per project when there is no epic) at `~/.agents/ticket-knowledge/<EPIC-or-PROJECT-KEY>.md`. Create the folder when missing. It is private and outside every repo.

Layout, kept under 150 lines:

```
# <EPIC-KEY> knowledge
Updated: <date> by <ticket key>

## Requirement sources
| Document | Version / date | Status (current, superseded, unclear) | Link |

## What the requirements say
<Short bullets, each with its source. The rules, limits, roles and flows that matter.>

## Decisions and overrides
<What changed later, who said it, where.>

## Known gaps and conflicts
<Open questions.>
```

Rules:

- Read the file first. If it is recent and no source changed (check each source's version list), use it and skip re-reading every document.
- Update it whenever a search finds something new or something changed: a new version, an override, a gap closed. Edit the existing line, do not append duplicates.
- Put a one-line "Requirements used" entry in the plan, listing the document, version and date. Give reviewers and `inspect` the knowledge file path and the decision log path as well as the ticket and plan paths.
- A change you learn about mid-build (a comment, a new version) goes into the knowledge file and the plan before the next batch starts. If it changes the acceptance criteria, treat it as a failed round and replan.
