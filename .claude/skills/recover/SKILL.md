---
name: recover
description: When something goes wrong during a build, diagnose what type of failure it is before deciding how to respond. Targeted fix, hard reset, or full rethink — the right response depends on the right diagnosis.
---

Not every problem is a bug. Not every bug needs debugging. Diagnose the failure first, then prescribe the response.

## Step 1 — Describe What Went Wrong

Ask: What did you expect? What happened instead? How many fix attempts so far? The attempt count matters — it tells you whether this is fresh or already gone wrong.

## Step 2 — Identify the Failure Mode

**Mode 1 — A specific thing is broken.** Isolated, first/second attempt, clear error. → Targeted fix.

**Mode 2 — The session has gone wrong.** Multiple fix attempts made things worse, code is tangled, context is polluted. → Hard reset.

**Mode 3 — The foundation is wrong.** Runs but is fundamentally wrong — misunderstood requirement, library API, or architecture. Patching individual pieces won't help. → Rethink.

State which mode this is and why, before proceeding.

## Mode 1 — Targeted Fix

Read only the relevant code. Find the root cause — the actual reason, not a symptom. State it clearly, then propose a fix that addresses the root cause, not a workaround. Wait for confirmation before changing anything.

If the fix doesn't work, don't immediately suggest another — re-diagnose the root cause. Two wrong diagnoses in a row likely means this is actually Mode 2 or 3.

## Mode 2 — Hard Reset

Acknowledge honestly that patching further won't help. Extract what's worth keeping before ending the session:

```
## Reset Note — [Feature Name]

### What we were building
### What went wrong
### What to avoid next time
### Starting point for next session
```

Instruct: save this note, end the session, start fresh, use the `remember` skill to restore if memory exists, begin again with the reset note as context.

## Mode 3 — Rethink

Name the wrong assumption explicitly:

```
Assumed: [what was assumed]
Reality: [what is actually true]
```

Propose the correct approach and what can/can't be salvaged from the current implementation. Wait for the developer to confirm the diagnosis before any rebuilding begins.

## The Principle

The worst thing to do when something is broken is keep doing the same thing faster. Diagnose first. Different failures need different responses.
