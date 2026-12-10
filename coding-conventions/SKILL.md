---
name: coding-conventions
description: "Use when writing or modifying source code in any repo. Sets how the work is delivered (review slices, uncommitted, or shipped to a green pull request), how to think before coding, and the code and test style to follow."
---

# Coding conventions

How I want an agent to write code: agree on how the work is delivered, think
before typing, change as little as possible, and prove it works.

Repository instructions (README, CONTRIBUTING, agent files) still control setup,
commands and local style. These rules fill the gaps and set the quality bar.

## Choose a delivery mode before starting

For any non-trivial change, ask which delivery mode to use **before the first
edit**. Ask one multiple-choice question with these three options, in this order.
Put a short plan of the change in the question, one line per step, so the
choice is made with context. Recommend the mode that fits, mark it
"(Recommended)" and put it first; keep the other two in a, b, c order.

- **a) Slices:** a review gate after each slice. Details below.
- **b) No slices, uncommitted:** do the whole change, leave it uncommitted, and
  share the worktree path for a local review.
- **c) No slices, ship it:** do the whole change, commit, push, open a pull
  request, watch CI until it is green, and share the link.

Skip the question only when the user already named a mode for this change. The
choice applies to this change only; ask again for the next one.

Rules for all modes:

- **Judgment calls become questions**, one multiple-choice question each, with
  the recommended option first (see [batch-decisions](../batch-decisions/SKILL.md)).
  Never resolve them silently and mention them later in a report.
- If the work shows the plan was wrong, say so and re-plan. Do not silently
  widen the change.
- Run the checks the repo allows (type check, lint, scoped tests) before you
  report. Report the real result. If something cannot be checked, say so.

### a) Slices

Do not write the whole change and then present it. Split the work into slices
and stop after each one, so the user can steer before more code exists.

- **Announce the slice plan first**, before any edit: a numbered list, one line
  per slice, plus what each slice makes verifiable. Then begin slice 1.
- **A slice is the smallest set of edits that is coherent to review on its
  own.** Good cuts: a getter alone; then one call site; then the tests. Bad
  cuts: half a function, or a slice that breaks the build with no explanation.
- **Stop after each slice** and report what changed (file and what it now
  does), what is still missing, and any judgment call the slice forced. Then
  wait. A slice boundary is a review gate, not a progress note.
- **Stage each accepted slice** (`git add -A`) before starting the next, so the
  next slice is the only unstaged change and a plain `git diff` shows exactly
  it. Staging is not committing.
- **Do not commit, push or open a pull request** until the user says so. The
  whole change lands as one commit at the end.

### b) No slices, uncommitted

- Do the whole change in one go. Stop only for judgment calls.
- Do not stage, commit or push, so `git diff` shows all of it.
- Report the absolute worktree path, each changed file with one line, and the
  check results.

### c) No slices, ship it

Choosing this mode is a go to commit, push and open the pull request. It is not
a go to mark it ready for review.

- Make one commit, with a message in the repo's title format.
- Push the branch. Run any rebase as a separate step before the push.
- Open the pull request as a **draft**. If the project squashes on merge, set
  that on the pull request explicitly and verify it; defaults set in a web UI
  often do not apply to pull requests created from the CLI or the API.
- Watch CI until it ends, with one background loop rather than foreground
  polling.
- If a job fails, read its log, fix the cause in a **new commit** (never amend a
  pushed commit, so each fix can be reviewed), push and watch again. If the
  failure is not caused by the change (a flaky test, a runner problem), retry
  once and say so. If it cannot be made green, stop and report in full.
- When CI is green, share the link and the result. Do not mark it ready.

Pull request hygiene:

- Never mark a draft ready for review without asking first; in many teams that
  notifies everyone.
- Do not add unrelated content to the pull request template, such as tool
  attribution lines.
- Before any history rewrite the user authorized, back up each affected branch.
  Push with `--force-with-lease` tied to the expected remote commit.

## Think before coding

Don't assume. Don't hide confusion. Surface tradeoffs.

- State your assumptions. If uncertain, ask.
- If several interpretations exist, present them. Don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop, name what is confusing, and ask.

Habits that prevent wrong answers:

- Verify a behavior through the caller's real entry point. If you checked a
  different path, say which one and what remains uncertain.
- Before choosing storage, define each field: who sets its initial value, who
  can override it, and what gets saved.
- Before adding or removing compatibility code, check the clients and stored
  data the change can affect.
- Surface an error when the caller could otherwise get a plausible but wrong
  result.
- Repair recurring data drift in the process that owns the data, when it can
  find bad records reliably and repeat the repair safely.
- Pin changed external dependencies to the exact versions you reviewed.
- Keep server-side pagination for lists that can grow, also when you combine
  several sources.
- Describe public behavior in API docs. Put one-off deployment steps in the
  pull request description.
- Keep ticket keys, pull request numbers and branch names out of source code,
  tests and comments. They belong in the commit message or pull request.

## Simplicity first

The minimum code that solves the problem. Nothing speculative.

- No features beyond what was asked.
- No abstractions for single-use code.
- No flexibility or configuration that was not requested.
- No error handling for impossible cases.
- If you wrote 200 lines and it could be 50, rewrite it.
- **Drop checks that something else already guarantees** (the database, a
  library, a schema, the caller), and drop dead code.
- **No useless aliases.** Do not copy a value under a new name unless it can
  really change on its own.
- **Small named functions with doc comments** instead of long methods, long
  `a || b || c` guards, nested closures or inline regexes. Name constants and
  patterns.
- **No swallowed errors.** No empty `catch`. A failed lookup throws the same
  kind of error the rest of the code path throws.
- **When a behavior is dropped, its tests are dropped. Never invert them.**
  Tests describe what the code does, not what it does not do.

Ask: would a senior engineer call this overcomplicated? If yes, simplify.

## Surgical changes

Touch only what you must. Clean up only your own mess.

Stay inside the acceptance criteria. If something outside them looks worth
doing, mention it. Do not do it.

When editing existing code:

- Don't "improve" adjacent code, comments or formatting.
- Don't refactor what isn't broken.
- Match the existing style, even if you would do it differently.
- Mention unrelated dead code; don't delete it.

When your change creates orphans, remove the imports, variables and functions
that *your* change made unused. Leave pre-existing dead code alone.

The test: every changed line traces directly to the request.

## Goal-driven execution

Define success criteria, then loop until they are verified.

- "Add validation" → write tests for invalid inputs, then make them pass.
- "Fix the bug" → write a test that reproduces it, then make it pass.
- "Refactor X" → make sure the tests pass before and after.

For multi-step tasks, state a short plan:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong criteria let the agent loop on its own. Weak ones ("make it work") need
constant clarification.

## Code style

Clean, DRY, SOLID, KISS and YAGNI are requirements, not nice-to-haves.

- **Always brace control statements.** `if (x) return;` → `if (x) { return; }`.
- **`async`/`await` with `try`/`catch`**, never `.then()`/`.catch()` chains. To
  keep a promise without awaiting it (for example, to share one in-flight call),
  move the awaited work into a named `async` function and store its promise.
- **Declarative over imperative.** `map`/`filter`/`reduce`, grouping helpers,
  pure functions. Avoid mutable accumulators and step-by-step loops.
- **Pure functions, no mutation.** Same input, same output, no side effects.
  Return new values instead of mutating arguments. Prefer `const` over `let`.
- **No loop jumps.** No `continue` or `break` to skip or stop iterations, no
  labeled jumps. Use `find`, `some`, `every` or a filter instead. `break` in a
  `switch` is fine.
- **Iterative over recursive.**

### Tests

Before writing, changing or reviewing tests, read
[test-audit](../test-audit/SKILL.md) and apply its authoring gate.

- **No `if` branches (or ternaries that pick setup or assertions) in a test
  body.** A branch means two tests. Write one plain test per behavior and share
  setup through a helper or `beforeEach`.
- **Almost never a `for` loop in a test body.** That is a parameterized test:
  `it.each([...])` in Jest/Vitest; in Mocha, map the cases around `it()`. Put
  the case in the title. Parameterize only cases with the same setup and the
  same assertions.

These style rules apply to code you write or change. Do not refactor existing
code to follow them; in a shared codebase that is scope creep.

## Database changes

Every migration must work with both the running and the incoming app version.
Never rename or drop a column or table in the same change that switches the
code. Follow [expand-contract-migrations](../expand-contract-migrations/SKILL.md).
