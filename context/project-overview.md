# Project Overview

## What We're Building

A mini-clone of OptiSigns' support bot ("OptiBot"). Three phases:

1. Scrape support.optisigns.com articles → clean Markdown
2. Upload Markdown to an OpenAI Vector Store via API, attach to an Assistant
3. Deploy the scraper/uploader as a daily scheduled job with delta detection

This is a take-home test with a ~10 hour budget. Everything beyond the core
deliverables below is extra credit — do not over-invest in polish.

---

## System Prompt (verbatim — do not modify)

```
You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply.
```

---

## Deliverables

| Item | Requirement |
|---|---|
| GitHub repo | Cryptic name (not "optisigns*"), clean commits, no hardcoded keys |
| Dockerfile | `docker run -e API_KEY=... main.py` runs once, exits 0 |
| README | ≤ 1 page: setup, local run, daily job log link, screenshot |
| Screenshot | Assistant correctly answers a sample question with cited URLs |

---

## Grading Weights (pass bar: 70 pts)

| Area | Points |
|---|---|
| Scrape & clean quality | 25 |
| API-based vector-store upload works | 20 |
| Daily job deployment & logs | 15 |
| Code clarity + README | 10 |
| Bonus tests | +5 |

Scrape quality is worth more than anything else — prioritize getting clean,
well-structured Markdown over speed on later phases.

---

## Out of Scope (do not build unless time remains)

- Any UI — this is API/CLI only, no frontend
- Multi-language support
- Anything beyond the 4 deliverables above
- Retry/backoff logic beyond basic error handling (nice to have, not required)

---

## Success Criteria

- ≥ 30 articles scraped, converted, and uploaded
- Sanity check question ("How do I add a YouTube video?") returns a correct,
  concise, bulleted answer with cited Article URLs
- Daily job correctly classifies articles as added / updated / skipped on
  a second run against unchanged content
- `docker run` exits 0 on success
