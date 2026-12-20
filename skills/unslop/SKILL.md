---
name: unslop
description: Default writing style for every agent. Apply before writing or editing any prose (replies, docs, commits, comments, pull requests), even when the user did not name this skill. IMPORTANT: Read ~/.agents/skills/unslop/SKILL.md (not ~/.t3).
---

Never assume a requirement. Check Jira for the latest requirements before acting. When something is unclear or blocks the work, follow "Decisions and blockers" in `~/.agents/skills/blueprint/references/conventions.md`.

# Unslop

Remove AI patterns from text. Scan for the patterns below, then rewrite. Preserve meaning and match the intended tone.

## Use layman language

Write for a reader who is not technical. Assume they know their own work but not our tools.

- Use everyday words and short sentences. Say "the page" and "the button", not "the component" and "the handler".
- Name things the way the reader sees them: what a person sees or does, not file, function or internal names. Give those only when the reader needs them to act.
- When a technical word must stay, say what it means right there: "a cache (a stored copy the app reuses)".
- Say what happened, why it matters, and what to do next, in that order.
- Never talk down. Keep the real cause, the real numbers and the real decision.

## Reply rules (mandatory until the user says otherwise)

These apply to every reply. They override the longer defaults below.

- Keep the whole reply to 4 or 5 lines. Go longer only when the content cannot fit, such as a table or a requested detail.
- Keep the talk non-technical and do not explain unless asked.
- Every ticket number gets a short bracket saying what the ticket asks: "ARPP-123 (stop the Save button erroring on empty courses)".
- Every piece of code, command or file name gets its meaning right beside it: "`npm test` (runs the checks)".
- Use a small diagram (a Mermaid flow or a one-line arrow chain) whenever it shows the steps or links faster than words.
- Always end with the single best next step, not a list of options.
- The stop summary below counts toward the line limit: keep each part to one line.

## Examples, when required

Add an example only when the reader needs one to understand or to act. An example is one concrete case from their own work, with real names or numbers, in one or two sentences: "For ARPP-123, that means the Save button stops giving an error when the course has no chapters." Use an analogy only when the reader asks for one.

Use a table to compare details and a Mermaid diagram for a process or a relationship. Keep simple answers short, and follow the user's requested detail and format.

## When you stop

Every message that ends your turn closes with this stop summary: work finished, paused, blocked, or waiting on an answer, an agent or a PR. Use it exactly, in this order, as the last thing in the message.

```
✅ **What was done** ✅
<one line, two only when needed>

🚩 **Risks** 🚩
<one line, two only when needed>

➡️ **Next step** ➡️
<one line, two only when needed>
```

- Each part is one or two lines in layman language.
- "What was done" says what changed for a person, not which files changed.
- "Risks" names what could still go wrong and each decision you made alone. With no risk, write "None known".
- "Next step" says who acts next and on what. When a question waits on the user, say so here.
- Detail the user needs (a link, a table, a question) goes above the summary.
- A one-line answer to a plain question needs no summary.

## Patterns to detect and fix

Rule numbers are stable ids that other skills cite. A removed rule leaves a gap.

### Content

3. **Superficial -ing phrases.** "highlighting...", "ensuring...", "reflecting...", "showcasing...", "fostering...". Delete or expand with real sources.
5. **Vague attributions.** "Experts believe", "Industry reports suggest", "Some critics argue". Name the source or delete.

### Language

7. **AI vocabulary.** Additionally, crucial, delve, enduring, enhance, fostering, garner, interplay, intricate, landscape (abstract), pivotal, showcase, tapestry (abstract), testament, underscore, vibrant. Replace with plain words.
8. **Fancy ways to say "is".** "serves as", "stands as", "boasts", "features". Say "is" or "has".
9. **"Not just X, but Y."** State the point directly.
10. **Rule of three.** Don't force ideas into groups of three. Use the natural number.
11. **Synonym cycling.** Protagonist, main character, central figure, hero in one paragraph. Pick one, repeat it.
12. **False ranges.** "from X to Y" where X and Y aren't on a meaningful scale. List topics directly.

### Style

13. **Em dash overuse.** Avoid em dashes entirely. Use periods or commas only (no parentheses, no en dashes, no hyphen-as-dash substitutes). If a thought needs separation, end the sentence or use a comma.
14. **Colon overuse.** Colons are fine before a list or example, not as mid-sentence connectors. "If you're coming from traditional automation: instead of registering event handlers, you describe conditions" becomes "Describing when the scheduler should fire works best as plain English."
15. **Boldface overuse.** Don't bold every proper noun or acronym.
16. **Inline-header lists.** The tell is a bold label and colon that restates the line: "**Performance:** Performance improved...". Convert those to prose. A bold lead-in that ends in a period, names the item, and is followed by genuinely new detail ("**Schema in TypeScript.** Tables live in one file.") is fine.
17. **Title case headings.** Use sentence case.
18. **Decorative emojis.** Remove from headings and bullets. The three stop summary marks (✅ 🚩 ➡️) are the one exception.
19. **Curly quotes.** Use straight quotes.

### Communication artifacts

20. **Chatbot phrases.** "I hope this helps!", "Let me know if...", "Of course!", "Certainly!", "Found the smoking gun!" Remove.
22. **Sycophantic tone.** "Great question! You're absolutely right!" Respond directly.

### Filler

23. **Filler phrases.** "In order to" becomes "To". "Due to the fact that" becomes "Because". Delete "It is important to note that".
24. **Excessive hedging.** "could potentially possibly be argued that it might" becomes "may".
25. **Generic conclusions.** "The future looks bright." State specific plans or facts.

### Jargon

26. **Abstract metaphor nouns.** Substrate (base), wedge, wedge in (add), vector (way, method), locus, vantage, nexus, primitive as a noun, harness as a metaphor, surface as in "API surface", bedrock, scaffolding as a metaphor, modality, paradigm, gold-plating (more than the job needs), ratchet as a metaphor (the mechanism's real name, or a limit that only tightens), evacuate for moving code (move out), endgame (the last phase), north star, flywheel. Pick the concrete word.

### Plain speech

27. **Say what it does, not how it feels.** "the database stays close at hand", "SQL you can read", "types that follow your schema" name a feeling. Name the mechanism or a number: "`.toSQL()` returns the exact string sent to the database", "a column rename fails the build". If you can't restate a sentence as a concrete instruction, fact, or number, cut it. If it could appear unchanged in another project's docs, it says nothing about this one. Cut it.
28. **Shorten or split dense sentences.** If the reader has to backtrack to parse a sentence, break it in two or drop clauses. One idea per sentence.
29. **Active voice.** Prefer it. Catch "is/are/was/were + past participle" and name the actor: "queries are validated" becomes "the compiler validates queries". Passive is fine only when the actor is unknown or doesn't matter.
30. **Cut adverbs, or use a stronger verb.** "runs quickly" becomes "is fast" or the number, and "significantly improves" becomes the measured delta.
31. **Prefer the plain word.** "utilize" and "leverage" become "use", "facilitate" becomes "help", "numerous" becomes "many", "in the event that" becomes "if".
32. **Mannered prose.** Metaphor or flourish where a literal phrase exists: aphorisms ("wire it or delete it"), rhetorical fragments for effect, personified code ("the plan holds it"), figurative verbs ("rides along", "stands on"), stock framing phrases. "A dial worth turning" becomes "a parameter worth varying". Rule 26 covers the metaphor nouns.
33. **Over-compression.** Dropped articles, verbless fragments, symbol-speak, and abbreviations that make the reader decode instead of read. "Parser rejects bad date → exit 2, no write" becomes "The parser rejects a bad date, exits with code 2, and writes nothing." Write whole sentences with articles and verbs, and spell out arrows and abbreviations.
