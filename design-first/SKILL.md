---
name: design-first
description: "Use before building a feature, adding functionality, or changing behavior. Picks the right amount of design for the change, agrees on it before any code, and writes a short spec when the change is architectural."
---

# Design first

No code is written or changed until the design is approved.

## Pick a path

State the path before asking anything. If the scope is unclear, take the heavier
path. If hidden complexity shows up, stop and upgrade.

| Path | When | What happens |
|---|---|---|
| **Spike** | A feasibility question | State the question and a short probe plan. Get approval, investigate cheaply, report a recommendation. Spike code is thrown away |
| **Bounded** | A small change to an existing flow | Read the relevant code. Ask only the questions that matter, one at a time. Present a short design: approach, files, verification. Stop for approval |
| **Architectural** | A new subsystem, a new interface, or wide impact | Read the current context. Ask one question at a time. Propose two or three approaches with trade-offs and a recommendation. Present the design in sections, get approval, then write the spec |

## Design rules

- Follow the patterns that already exist in the code.
- Keep the scope focused. No unrelated refactoring.
- Prefer small units with clear responsibilities and interfaces.
- Cover architecture, components, data flow, failure handling and verification where they apply.

## The spec (architectural path only)

Save it where the project keeps design docs, or ask where it should go.
Name it `YYYY-MM-DD-<topic>-design.md`. Write only the sections that apply:

1. **Goal:** the problem, who has it, and what success looks like.
2. **Scope:** what is included and what is explicitly out.
3. **Design:** architecture, components, interfaces, data flow.
4. **Failure handling:** validation, errors, retries, edge cases.
5. **Verification:** tests and manual checks.
6. **Decisions:** the chosen approach and the trade-offs behind it.

Keep it short and unambiguous. A spec is not an implementation plan or a task list.

Before handing it over, check it for placeholders, contradictions, vague
requirements and scope that is too large. Implementation starts only after the
spec is approved.
