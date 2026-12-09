---
name: expand-contract-migrations
description: "Use when a change renames, drops, retypes or restructures a database column or table, or adds an index to a large table. Splits the change into deploys that stay compatible with both the running and the incoming app version."
---

# Expand/contract migrations

Migrations run against production before the new app version is live, and
during a rolling deploy **the old and new versions run at the same time**
against the same database. Every migration must leave the schema valid for both.

## The rule

Never rename or drop a column or table in the same change that switches the
code to the new shape. The moment the migration runs, the still-running old
version queries something that no longer exists and live requests fail.

## The three steps

| Step | Ships | Safe because |
|---|---|---|
| **1. Expand** | Add the new column or table next to the old one. Backfill if needed | Purely additive: the old version ignores what it does not know |
| **2. Migrate the code** | Release the version that reads and writes only the new shape | Both shapes exist during the rollout. Once it completes, the old shape is orphaned |
| **3. Contract** | A later change drops the orphaned column or table | No running code references it |

A rename is therefore at least two pull requests: expand plus the code switch
first, the drop second. The drop has no rush and must not block the feature.

## Writes during the overlap

If the old version still writes to the old column while the new one writes to
the new column, data diverges. Pick one before step 2 ships:

- the new version **writes both** until the contract step, or
- a trigger or a final backfill copies late writes from old to new.

Say which one the change uses in the pull request description.

## Retyping a column

Same pattern: add a column with the new type, dual-write or backfill, switch
reads, then drop the old one. An in-place `ALTER COLUMN ... TYPE` can rewrite
the whole table under a lock and can break the old version's queries.

## Indexes on large, busy tables

In Postgres, build them with `CREATE INDEX CONCURRENTLY IF NOT EXISTS`,
**outside** any transaction (`CONCURRENTLY` is not allowed inside one). Keep
column and foreign key additions in the transactional migration and create the
index in a separate, non-transactional step.

## Checklist for a migration pull request

- [ ] Does the old app version still work after this migration runs? Read its queries, not just the new code.
- [ ] Is anything renamed or dropped in place? If so, split it.
- [ ] During the overlap, does every write reach the shape the new version reads?
- [ ] Is the contract step tracked somewhere, so the orphaned column does not stay forever?
- [ ] Will any index build lock a hot table?
