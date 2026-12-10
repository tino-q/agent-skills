# agent-skills

Skills I use every day with coding agents, whichever one is on the task. Each one encodes a habit that keeps an agent's work reviewable: agree on the design before writing code, keep only tests that earn their place, change schemas without downtime, and leave every real decision to a human.

Agents aren't deterministic. The process around them can be.

## Skills

| Skill | What it does |
|---|---|
| [coding-conventions](coding-conventions/SKILL.md) | How I want an agent to code: delivery modes, thinking before coding, surgical changes, code and test style |
| [design-first](design-first/SKILL.md) | Picks the right amount of design for a change and gets it approved before any code |
| [test-audit](test-audit/SKILL.md) | Rejects tests without regression value; flags brittle and duplicated ones |
| [self-review-before-merge](self-review-before-merge/SKILL.md) | The author reviews their own diff as if it were someone else's |
| [expand-contract-migrations](expand-contract-migrations/SKILL.md) | Schema changes across separate deploys, never breaking the running version |
| [code-review](code-review/SKILL.md) | Structured review with comments anchored to diff lines |
| [delegate-and-review](delegate-and-review/SKILL.md) | Hands implementation to subagents and reviews their output blind |
| [batch-decisions](batch-decisions/SKILL.md) | Collects every pending decision into one multiple-choice question |
| [checkpoint-before-compaction](checkpoint-before-compaction/SKILL.md) | Moves working state into a doc so it survives context compaction |

## Use

Each folder is a standard `SKILL.md` skill. Copy it into the skills directory of the agent you use.

## License

MIT
