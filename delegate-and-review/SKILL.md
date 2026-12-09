---
name: delegate-and-review
description: "Use when implementation work from an approved plan should be done by subagents while the main agent reviews and commits. Covers isolation per worktree, the rules every subagent prompt carries, waiting, reviewing the diff before the report, and acceptance."
---

# Delegate and review

Subagents implement. The main agent reviews, accepts and commits. Subagents
never talk to the user and never publish anything.

The point is separation: whoever wrote the code is not the one who decides it
is good.

## 1. Before starting

- **A written plan exists**, with numbered items per repository. If not, write it and get the user's approval first.
- **Delivery is decided.** Ask the user once how accepted work ships, unless they already said so for this work:
  - *open draft pull requests* after acceptance, without asking again; or
  - *commit locally and wait* for an explicit go.
  Record the answer where the next session will find it. Neither mode covers merging, marking ready or deploying: those always need the user.

## 2. One worktree per subagent

Each subagent gets its own fresh worktree on a new branch, created from the branch
the work belongs to:

```bash
git -C "$repo" fetch -q origin
git -C "$repo" worktree add -q "../$repo-worktrees/$slug" --no-track -b "feat/$slug" "origin/$base"
```

Never point a subagent at a checkout that holds the user's uncommitted work.

## 3. The prompt

One prompt file per subagent: the task, its worktree, its plan items, notes
about the repository, and these rules, verbatim:

- Never ask interactive questions. If blocked, skip that item, continue with the rest, and list the question in your report.
- Work only inside your worktree.
- Do not commit, push, rebase, stash or switch branches. Leave changes uncommitted.
- No outward actions: no calls to issue trackers, chat, cloud consoles or deploy tools.
- Implement only your plan items. No extra refactors.
- Follow the repository's coding conventions and its agent instructions.
- When done, write a report: items and files changed, items skipped and why, checks run with results, open questions. Reply with only the report's path.

## 4. Waiting

Wait in the background, one wait per subagent, and tell the user in one line
what is running. A finish without a report file means the subagent did not
finish. On a transient failure, send it back with: "continue from where you
stopped, same rules, update your report".

## 5. Review

For each finished subagent:

1. **Read the diff first, the report second.** The full `git diff` and `git status` in its worktree, checked against the plan item by item. Reading the report first anchors the review to the subagent's own account of what it did.
2. Look for what reports rarely mention: deleted or weakened tests, behavior changes outside the item, renamed infrastructure resources that would be replaced instead of moved.
3. **Run the checks yourself**: tests, lint, type check. A report that says they passed is a claim, not evidence.
4. Send feedback to the same subagent and restate the rules in one line.
5. Answer its open questions yourself when the plan or the code decides them. Bring only real product or risk decisions to the user.

## 6. Accept

- Commit on the branch, with the pull request title as the message.
- Follow the delivery mode. For draft pull requests: remove any agent scratch files, push, open the draft, and re-read its state after any force push.
- Clean up: stop the subagent, record branches and commits where the next session will find them, and remove worktrees that are no longer needed.
