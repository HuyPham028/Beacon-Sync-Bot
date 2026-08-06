---
name: remember
description: Save what matters at the end of a session so the next session picks up exactly where you left off. Or restore context at the start of a new session so nothing is lost between them.
---

AI has no memory between sessions. Every new session starts blank. This skill fixes that.

Run it at the end of a session to save. Run it at the start of a new session to restore.

## Security Boundary

Never persist secrets. If any sensitive value appears in the conversation (API keys, tokens, passwords, cookies, connection strings), do not copy it to `memory.md`. Store a redacted placeholder instead (`[REDACTED_API_KEY]`). If unsure whether something is sensitive, treat it as sensitive and omit it.

## Save Mode

Capture only what a developer would genuinely need to continue this work in a completely fresh context:

- **What was built** — specific files created or modified, features completed
- **Decisions made** — choices that would be hard to reverse or that future work depends on
- **Problems solved** — any issue that took time to figure out
- **Current state** — exactly where things stand: what works, what's partial, what's broken
- **What comes next** — the very next thing that needs to happen
- **Open questions** — anything unresolved

Do not capture implementation details visible in the code, or anything already documented in context files.

Run a safety check before writing — scan for sensitive values and redact before saving.

Write to `memory.md` in the project root. If it already exists, show a one-line summary of current contents and ask for confirmation before overwriting.

### Format

```markdown
# Memory — [Feature or Session Name]

Last updated: [date and time]

## What was built
[Specific files, components, features completed this session]

## Decisions made
[Architectural and implementation decisions that future work depends on]

## Problems solved
[Issues resolved this session]

## Current state
[What works, what is partial, what is broken]

## Next session starts with
[The very first thing to do next]

## Open questions
[Anything unresolved]
```

## Restore Mode

Look for `memory.md` in the project root. Read it, then check for `AGENTS.md`, `CLAUDE.md`, or other context files if they exist and read those too.

Never repeat or surface raw secrets from any source when restoring — summarize sensitive content in redacted form only.

Summarize what was restored and wait for confirmation before continuing:

```
Memory restored. Here is where we are:

**Last session:** [what was built]
**Current state:** [what works right now]
**Decisions in place:** [key decisions that are locked]
**Next up:** [what the next session should start with]

Is this correct?
```

If `memory.md` is missing or unclear, say so honestly rather than guessing.
