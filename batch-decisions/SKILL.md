---
name: batch-decisions
description: "Use when two or more items need the user to choose, approve, confirm, reject or prioritize. Collects them into one multiple-choice question set instead of asking one at a time or in prose."
---

# Batch decisions

When two or more things wait on the user, ask them together, as multiple
choice, in one round.

Prose questions at the end of a long answer get skimmed or missed. One at a
time costs a round trip each. A batch of clear options lets the user decide in
seconds and lets the work continue.

## Rules

- **Only real decisions.** Resolve facts by reading the code, the docs or the tickets. Never ask the user something you can verify.
- **Everything that blocks progress goes in**: approvals, scope, priority, choices between approaches, confirmations, missing direction.
- **Up to four questions per round.** Group related decisions into one question when that makes the choice clearer. If more remain, ask the next batch only after the first is answered.
- **Recommended option first**, marked as recommended.
- **Each option carries its own context**: one line on what happens if it is picked, enough to decide without a follow-up question.
- **Single or multiple selection**, whichever matches the decision.
- One short sentence before the questions only when it is needed to explain why they block.

After the answers come back, apply every one of them and continue. Do not ask
again unless new information makes an answer invalid.

## Approving a text

When the decision is approval of a text (a message, an announcement, a
description), the user must be able to read the whole text while choosing.
Put it **in the question itself**, never in an option label or a hidden
preview, and add one to three lines on what changed. If the text changes,
ask again with the new text in full.

The options for sending something say who sends it: "the agent sends it",
"I'll send it myself", or a free-text answer.

## Without a multiple-choice tool

If the agent has no structured question tool, number the decisions, letter the
options, and ask for answers like `1A 2C`.
