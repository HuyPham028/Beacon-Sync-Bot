---
name: session-review
description: After building a feature, verify it matches what was planned, respects the project's stated invariants and standards, and is ready to grade or ship. Reports issues clearly so the developer decides what to fix.
---

Building is not done when the code runs. It is done when the code is correct. This skill reports what it finds — it does not fix anything unless asked.

## Step 1 — Understand What Should Have Been Built

Read, in order: any `architect` implementation plan for this feature, the feature description or task given, and relevant context files (project-overview.md, architecture.md, code-standards.md). If this project has a grading rubric or scoring breakdown, weight the review toward whatever categories carry the most points — don't treat all issues as equally important if the stated priorities say otherwise.

## Step 2 — Review in Three Layers

**Layer 1 — Does it match the plan?** Compare against the feature description and any prior implementation plan. Flag anything planned but missing, or built but not planned (scope creep).

**Layer 2 — Does it respect the system?** Check architecture boundaries (right logic in the right files), stated invariants (e.g. required output formats, naming conventions, non-negotiable behaviors documented in context files), and code standards (naming, error handling, patterns already established elsewhere in the project).

**Layer 3 — Is it production/submission ready?** Error handling — does failure crash everything or degrade gracefully? Edge cases — empty states, first-run conditions, boundary values? Obvious bugs a real run would hit?

## Step 3 — Report

```
## Review — [Feature Name]

### Layer 1 — Plan alignment
[PASS / ISSUES FOUND]

### Layer 2 — System integrity
[PASS / ISSUES FOUND]

### Layer 3 — Readiness
[PASS / ISSUES FOUND]

### Summary
[X] issues found across [Y] layers.
```

## Step 4 — Let the Developer Decide

Stop after the report. Don't start fixing. Wait for the developer to ask for a specific fix, mark something as intentional, or confirm it's ready.

## Severity Guide

**Critical** — architecture violations, missing required functionality, silent failures.
**Important** — standards drift, edge cases a real usage pattern would hit.
**Minor** — naming, missed optimizations, cosmetic inconsistency.

The question is not "does it work?" — it's "is it correct?"
