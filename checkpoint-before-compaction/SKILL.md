---
name: checkpoint-before-compaction
description: "Use before compacting or ending a long session, or when the user says they are about to compact. Moves everything the next context needs into the work's tracking doc, checked against live state."
---

# Checkpoint before compaction

A compaction keeps only a summary. Whatever is not written down is gone. Before
it happens, the work's tracking doc must hold everything a fresh context needs
to resume without asking.

## Steps

1. **Find the tracking doc** for the work in this session. If there is none, ask whether to create one.
2. **Read live state; do not copy it from memory.** For each repository touched:
   - head commit, uncommitted changes, unpushed commits;
   - the remote branch head;
   - the pull request state, latest CI result and any new review threads.
3. **Update the doc**, keeping it short:

   | Section | Holds |
   |---|---|
   | Status | One paragraph that is true now: heads, CI, deployed or not, who is waiting on whom |
   | Branches | Remote heads, the checkout to use, backup branches |
   | Next | Done items marked done, superseded notes folded into one line, each open item with who acts next |
   | Decisions | What the user decided this session and why, and any rule they stated |

   Delete lines that are no longer true, like "in progress" or "waiting for review".
4. **Save artifacts worth keeping.** Reports, drafts and texts already sent move from temporary folders into the work folder, and every reference to them is updated. Temporary folders do not survive the session.
5. **Background work.** List running jobs and subagents. Finish or stop them, or record them in the doc with what to check on resume.
6. **Report** in two to four lines: what was updated, what is still open, and where the doc is. Then say it is safe to compact.

Do not commit, push, post or deploy as part of this checkpoint.
