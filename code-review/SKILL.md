---
name: code-review
description: "Use when asked to review a pull request or merge request. Builds the diff from local git, reviews it against a fixed checklist, reports a short list of findings ranked by severity with line-anchored links, and saves the review."
---

# Code review

Review a pull request (GitHub) or merge request (GitLab) and return a short,
actionable list of findings. Do the full review internally; surface only what
needs action. "Pull request" below means either.

## 1. Gather context

Fetch title, description, source and target branch, CI status and open review
threads. The description is the author's claim, not the fact: use it for intent
only.

```bash
gh pr view <number> --json title,body,headRefName,baseRefName,statusCheckRollup
glab mr view <number> --output json
```

## 2. Get the diff from local git

Do not use `gh pr diff` or `glab mr diff` as the source of truth. When the pull
request targets another feature branch, or the source was force-pushed, they can
include commits that are not part of the change. Local git gives exactly what the
branch adds on top of the merge base:

```bash
git fetch origin
git diff origin/<target>...origin/<source>
```

For diffs over about 3000 lines, review file by file or ask which files matter
most.

## 3. Review

Read changed files in full when the diff alone is not enough, and look at
neighbouring code for the project's conventions. Stay inside the scope of the
change.

| Area | Ask |
|---|---|
| Security | Are auth checks in place? Is external input validated? Are queries parameterized and output escaped? Any secrets in code? |
| Correctness | Does it do what the description says? Edge cases, error paths, async handling, resource cleanup? |
| Tests | Do new behaviors have tests that would fail if the behavior broke? Are edge cases covered? Are mocks hiding the thing under test? |
| Performance | N+1 queries, missing indexes, work inside loops, unbounded memory, missing caching where it matters |
| Architecture | Does it fit existing patterns? Is each new dependency necessary? Breaking changes, backward compatibility, API shape |
| Complexity | Unneeded branches, defensive checks for states that cannot happen, duplication, dead code, magic numbers |
| Docs | Comments on non-obvious logic, public API docs, README or migration notes for breaking changes |

Check the pipeline: say whether a failure relates to the change.

### Quick greps over added lines

```bash
diff=$(git diff origin/<target>...origin/<source>)
echo "$diff" | grep -E '^\+.*(console\.(log|debug)|print\(|debugger)'
echo "$diff" | grep -E '^\+.*(TODO|FIXME|XXX|HACK)'
echo "$diff" | grep -E '^\+.*\b(describe|it|test)\.(only|skip)\b'
echo "$diff" | grep -iE '^\+.*(password|secret|api[_-]?key|token).*=.*["'\'']'
```

Hits are leads, not findings. Read the surrounding code before reporting one.

### Running tests

Run only the tests related to the change, using the project's filter flag. Do
not run a slow full suite unless the user asks.

## 4. Write the findings

### Format

```
PR #<number>: <title>

Verdict: <Approve | Request Changes | Block>, <one-line reason>

**What it does**

<Three or four lines: the mechanism, then the blast radius.>

**Major**

**1. [<Label that stands on its own.>](<anchor URL>)**
<What is wrong and what to do. Two or three sentences.>
*What could go wrong:* <Who does what, what they see, how bad, how likely.>

**Minor**

**2. [<Label.>](<anchor URL>)**
<Detail.>
*What could go wrong:* <Story.>
```

### Rules

- Severities are `Critical` (data loss, security hole, broken main path), `Major`
  (a real bug or a missing test for risky behavior) and `Minor` (maintainability,
  naming, small cleanups). Include only the severities that have items.
- Number findings continuously across severities. Leave a blank line between
  entries.
- **What it does** is rebuilt from the code, not from the description. Mechanism
  first (new argument, new call, new dependency, changed default), then blast
  radius (existing callers unaffected? behind a flag? breaking?). Fragments are
  fine. No file paths, no findings.
- The label must be readable alone: "Sampling rate is 1000x too high." is a
  label, "Sampling rate concern." is not.
- Every finding ends with **What could go wrong**: a concrete actor, trigger and
  consequence, plus who is affected today. If the honest answer is "nothing
  breaks, it only costs maintenance", say that. If the story is weak, lower the
  severity or drop the finding.
- Name functions, constants or config keys in the prose. Locations live in the
  link, not in visible text. A finding with no code location (CI state, a missing
  test) gets a plain bold label with no link.
- Include a suggested fix in the detail line when one is clear. Frame it as a
  suggestion and explain why.
- No per-category checklists, no praise section, no list of questions. If nothing
  material turns up, write **What it does** and say so in one line.

Be proportional: do not nitpick style while larger problems stand, and do not
request work outside the scope of the change.

## 5. Line-anchored links

Resolve each finding to a `path:line` on the head branch (an added line), then
generate all links in one call. Never write an anchor by hand: a guessed hash or
line pair produces a link that silently resolves to nothing.

```bash
python3 scripts/diff_anchor.py --platform github \
  "$(git rev-parse --show-toplevel)" origin/<target> origin/<source> \
  https://github.com/<owner>/<repo>/pull/<number> \
  src/foo.js:453 pkg/bar/config.json:70
```

Use `--platform gitlab` for merge requests. Each target prints `path:line -> url`.

- Only added lines have anchors. A context line prints `NOT AN ADDED LINE` plus
  nearby added lines: retarget to the one that best represents the finding.
- Line numbers are head-branch numbers, the ones on the `+` side of the diff.
- GitLab anchors need both the old and new position, which the script derives by
  walking the hunks. GitHub anchors hash the path and take the new line.
- A link that opens the right file but does not scroll is the platform lazy-loading
  the diff (collapsed file, one-file-at-a-time view). The anchor is still correct.

## 6. Persist the review

The chat output is ephemeral, so save every review. Keep one file per pull
request in a `reviews/` folder in your notes (any folder works, set it once):

```
reviews/<owner>/<repo>/<number>.md
```

```markdown
# <owner>/<repo> #<number>: <title>

<pull request URL>

## Review <date> (<short head sha>)

<the review exactly as presented, links included>

## Review <older date> (<older sha>)

<earlier review, untouched>
```

- New file: write the two header lines, then the first review section.
- Existing file (a re-review): insert the new section directly under the header
  and never edit older sections.
- The sha is `git rev-parse --short origin/<source>`, so a re-review of the same
  commit is visible as such.
- End the chat message with `Saved: <path>`. Keep that path local: do not paste
  it into pull request comments or commits.

## After the review

Offer to implement fixes, open follow-up issues for non-blocking items, or post
the review as a comment. Post nothing without the user's approval of the exact
text.
