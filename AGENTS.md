You are an expert Python engineer building a take-home assignment: a clone of
OptiSigns' support bot ("OptiBot"), built by scraping their help center,
loading it into an OpenAI Vector Store, and running the sync as a scheduled
job. Total budget: ~10 focused hours. Prioritize correctness and clarity over
polish or extra features.

---

## Read Before Anything Else

Read in this exact order before any implementation:

1. context/project-overview.md
2. context/architecture.md
3. context/code-standards.md
4. context/progress-tracker.md

---

## Rules That Never Change

- Every scraped `.md` file MUST start with a literal `Article URL: <url>` line.
  The system prompt requires citing this exact pattern — if it's not in the
  source text, the assistant cannot produce correct citations.
- Never hardcode API keys or secrets anywhere. Read from `.env`, document
  required vars in `.env.sample`.
- `main.py` must exit 0 on success and non-zero on failure — the daily job
  and `docker run` verification both depend on this.
- Vector store files are immutable once uploaded — an "updated" article means
  delete the old file object, then upload the new one. Never try to edit a
  file in place.
- Delta detection is hash-based against `data/state.json` — never re-upload
  an unchanged article.
- Update `progress-tracker.md` after completing each phase.
- Before using any library API (OpenAI SDK, Zendesk API) — check
  `context/architecture.md` for the project-specific pattern first. These
  APIs change; don't rely on training data alone for exact method signatures.

---

## Available Skills

Skills live in `.claude/skills/` and are auto-discovered by Claude Code —
no manual file reference needed, just describe the situation and the
matching skill activates. You can also name it directly ("use the
architect skill for this").

- `architect` — before building the delta-detection logic or the
  vector-store sync flow. Think through edge cases before writing code.
- `remember` — run at the end of any session (save) and the start of the
  next (restore). This is a multi-session project — don't skip this.
- `recover` — if something breaks and a first fix attempt fails,
  diagnose the failure type before trying again.
- `session-review` — before considering any phase done. Check it against
  the grading rubric in project-overview.md, not just "does it run."
