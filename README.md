# Beacon Sync Bot

A support-bot clone for OptiSigns: scrapes their Zendesk help center, loads
the content into an OpenAI Vector Store attached to an Assistant, and
re-syncs daily via a scheduled Docker job with hash-based delta detection.

## How it works

1. **Scrape** — `scraper/zendesk_client.py` pulls articles from OptiSigns'
   public Zendesk API; `scraper/to_markdown.py` converts each to Markdown,
   always prefixed with `Article URL: <url>` (required for citations).
2. **Vector store + Assistant** — `vectorstore/uploader.py` uploads Markdown
   files to an OpenAI Vector Store (`file_search`, default chunking: 800
   tokens / 400 overlap) and creates an Assistant (`gpt-4o`, temperature
   `0.2`) with the OptiBot system prompt attached to it.
3. **Daily sync** — `main.py` re-fetches the tracked articles, hashes each,
   diffs against `data/state.json`, and only uploads what actually changed
   (added / updated / skipped). Scope is capped at 50 of OptiSigns' ~400 live
   articles to control embedding cost; the exact 50 are fixed in
   `data/tracked_ids.json`, not re-selected on each run.

## Setup

```bash
python -m venv .venv
source .venv/Scripts/activate   # or .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
cp .env.sample .env             # fill in your real OPENAI_API_KEY
```

## Running locally

```bash
python main.py
```

First run against the committed `data/state.json` should log
`Sync complete: added=0 updated=0 skipped=50` — the 50 tracked articles were
already uploaded during initial setup; a second run should log the exact
same line, confirming idempotency.

## Running with Docker

```bash
docker build -t optibot .
docker run --rm --env-file .env optibot
```

Exits `0` on success, non-zero only on an unhandled failure — a single
article's fetch/convert/upload error is logged and skipped without failing
the run (it's retried automatically on the next sync).

## Daily job deployment (unimplemented)

Not deployed to a live scheduler for this take-home. `main.py` /
the Docker image are built to run as a daily job: whatever host runs it just
needs to invoke `docker run --env-file .env <image>` once a day and persist
`data/` between runs (so `state.json` reflects the previous day's sync
instead of resetting each time).

## Sanity check

Assistant correctly answers "How do I add a YouTube video?", citing the real
source article:

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/e1ba7ba0-b570-48d0-b69b-679e8031a226" />

## Notes

- Vector store name defaults to `optisigns-docs` (override via
  `VECTOR_STORE_NAME`); chunking uses OpenAI's default strategy (800 tokens,
  400 overlap) — not customized.
- `file_search` is optional for the Assistant to invoke by default; `gpt-4o`
  at low temperature was found to invoke it reliably in testing, but nothing
  forces it. Any code that queries the Assistant beyond this daily sync job
  should pass `tool_choice={"type": "file_search"}` to guarantee grounding.
