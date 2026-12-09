---
name: self-review-before-merge
description: "Use when the author wants a final personal review of their own pull request before it goes to reviewers. Unstages every change on the branch so the author re-reads and approves it file by file, then recommits it as one commit."
---

# Self-review before merge

The last pass on your own pull request, done by you, before anyone else spends time on it.

Reading a diff in a web view invites skimming. Re-approving every change by
hand does not. This skill turns the branch back into unstaged changes; the
author stages what they approve, and only the staged result ships.

**Norm: one pull request, one commit.** Keep several commits only when the
split is required, for example the separate steps of an expand/contract
migration.

## Roles

| Phase | Who | What |
|---|---|---|
| 1. Prep | Agent | Checks preconditions, records a recovery point, unstages the branch |
| 2. Review | Author | Edits freely and stages what they approve |
| 3. Finish | Agent | Runs checks on the staged state, commits once, force pushes |

The agent does not stage or edit anything during phase 2 unless the author asks.

## Phase 1: prep

1. **Preconditions.** Stop and ask if any fails:
   - the working tree is clean;
   - the local head, the remote branch tip and the pull request head are the same commit (fetch first);
   - nobody else is working in that checkout.
2. **Record the recovery point.** State the current tip SHA. `git reset --hard <sha>` undoes the whole prep at any time.
3. **Find the base.** `git merge-base HEAD origin/<target-branch>`. For a stacked pull request the target is the parent branch, not the default branch; otherwise the parent's changes leak into this review.
4. **Unstage.** `git reset --mixed <base>`. Every change is now unstaged and history is back at the base.
5. **Hand off.** Report how many files are unstaged and the recovery SHA, then stop until the author says they are done.

Warn up front: a force push dismisses existing approvals, and child pull requests must be restacked right after the push.

## Phase 2: review

The author edits and stages at their own pace. **Staged means approved.**

If the author delegates an edit mid-review (a rename, a comment rewrite), stage
the affected files in their current state before the first edit. The agent's
change then shows up as the unstaged remainder, and the author reviews exactly
what the agent introduced.

A question like "what do you think about X?" is a request for an opinion, not
for an edit. Answer it and change nothing until the author says so.

## Phase 3: finish

Only on the author's explicit "done":

1. **Leftovers.** If anything is still unstaged or untracked, list it per file and ask once: drop it from the pull request, or keep reviewing. Never commit around leftovers and never discard them silently.
2. **Checks on the staged state.** Lint, type check, build, and a scan of staged tests for focused or skipped tests. Failures go back to the author; do not fix staged content quietly.
3. **Commit message = the pull request title.** Squash-on-merge uses the title anyway; keeping them equal avoids drift. Confirm it before committing.
4. **One commit**, then `git push --force-with-lease` once the author confirms.
5. **Restack children.** For each pull request based on this branch: `git rebase --onto <new-tip> <old-tip>`, check the child's own changes are unchanged (an interdiff should be empty), and push with lease.
6. **Watch CI** for every pushed head and report the results.

## When not to use it

- Pull requests that must keep several commits.
- Someone else's pull request: use `code-review`.
