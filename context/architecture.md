# Architecture

## Stack

| Layer | Tool | Purpose |
|---|---|---|
| Language | Python 3.11 | Throughout |
| Source data | Zendesk Help Center API | Public, no auth — `support.optisigns.com/api/v2/help_center` |
| HTML → Markdown | `markdownify` | Converts article body HTML to clean Markdown |
| AI platform | OpenAI SDK | Assistants API + Vector Store (`file_search` tool) |
| Containerization | Docker | Single-shot job, not a server |
| Scheduling | Render Cron Job (or equivalent) | Daily run |

Do not introduce new major libraries without a clear reason.

---

## Folder Structure

```
beacon-sync/
├── AGENTS.md
├── .venv/
├── context/
│   ├── project-overview.md
│   ├── architecture.md
│   ├── code-standards.md
│   └── progress-tracker.md
├── .claude/
|   └── skills/
|       ├── architect/
|       │   └── SKILL.md
|       ├── remember/
|       │   └── SKILL.md
|       ├── recover/
|       │   └── SKILL.md
|       └── session-review/
|           └── SKILL.md
├── scraper/
│   ├── zendesk_client.py      → fetch articles from Zendesk API
│   ├── to_markdown.py          → HTML → Markdown, adds "Article URL:" line
│   └── state.py                → hash comparison against data/state.json
├── vectorstore/
│   └── uploader.py             → create/update OpenAI vector store + assistant
├── data/
│   ├── articles/                → <slug>.md output files
│   ├── state.json               → {article_id: {hash, file_id, slug}}
│   └── tracked_ids.json         → fixed list of the 50 tracked article ids
├── main.py                      → orchestrates scrape → diff → upload → log
├── Dockerfile
├── requirements.txt
├── .env.sample
├── memory.md                    → session state (see .agents/remember.md)
└── README.md
```

**`data/tracked_ids.json`** is the fixed, authoritative set of article ids
`main.py` syncs — separate from `state.json` on purpose. `state.json` only
records ids that have been successfully synced at least once; deriving the
tracked set from its keys directly makes "added" unreachable (removing an id
from `state.json` would just drop it from consideration instead of causing
it to be re-added — found via direct testing in Phase 3). `tracked_ids.json`
was seeded once from `state.json`'s keys after the Phase 2 bootstrap and
should not be re-derived from a fresh Zendesk fetch on a schedule — that
reintroduces the drift risk this file exists to avoid.

Note: no live daily-job deployment for this take-home (cost decision, see
`progress-tracker.md`). `Dockerfile` builds a plain single-run image —
whatever host eventually runs it daily is responsible for persisting
`data/` between runs itself.
---

## System Boundaries

| Folder | Owns |
|---|---|
| `scraper/` | Fetching + converting articles. Never touches OpenAI SDK. |
| `vectorstore/` | All OpenAI API calls. Never touches Zendesk. |
| `main.py` | Orchestration and logging only. No business logic. |

---

## Data Flow

```
main.py
  ├─ zendesk_client.fetch_all_articles()
  │     → list of {id, title, body, html_url, updated_at}
  │
  ├─ filter to data/tracked_ids.json's fixed 50 ids
  │     (not a fresh selection — see Folder Structure note on this file)
  │
  ├─ for each in-scope article:
  │     to_markdown.convert(article)
  │       → prepends "Article URL: {html_url}"
  │       → markdownify(body)
  │       → returns (slug, markdown_content)
  │
  ├─ state.diff(articles, data/state.json)
  │     → hash each article's markdown content
  │     → compare against stored hash per article id
  │     → returns {added: [...], updated: [...], skipped: [...]}
  │
  ├─ for "updated" articles:
  │     → vectorstore.delete_file(old_file_id)
  │     → vectorstore.upload_file(new_content)
  │
  ├─ for "added" articles:
  │     → vectorstore.upload_file(content)
  │
  ├─ state.save(updated state.json with new hashes + file_ids)
  │
  └─ log: "added=X updated=Y skipped=Z"
```

---

## Zendesk API Pattern

```python
# scraper/zendesk_client.py
import requests

BASE = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"

def fetch_all_articles() -> list[dict]:
    articles = []
    url = f"{BASE}?per_page=100"
    while url:
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            logger.error(f"[fetch_all_articles] Failed fetching {url}: {e}")
            raise
        articles.extend(data["articles"])
        url = data.get("next_page")  # Zendesk paginates via full next_page URL
    return articles
```

No auth needed — this is a public Help Center endpoint. Note: the API's actual
article field is `body` (HTML string) — not `body_html`.

---

## OpenAI Vector Store Pattern

Requires `openai>=1.66` — `client.vector_stores` is top-level in that range;
older versions only expose it under `client.beta.vector_stores`. Verified
against the actually-installed SDK before writing this, per the rule above —
re-verify if the pinned version in `requirements.txt` ever changes.

```python
# vectorstore/uploader.py
from openai import OpenAI
client = OpenAI()

def create_or_get_vector_store(name: str = "optisigns-docs") -> str:
    stores = client.vector_stores.list()
    existing = next((s for s in stores.data if s.name == name), None)
    if existing:
        return existing.id
    return client.vector_stores.create(name=name).id

def upload_file(vector_store_id: str, filepath: str) -> str:
    # NOT file_batches.upload_and_poll(files=[f]) — its VectorStoreFileBatch
    # return value has no usable file_ids on openai==1.109.1. The singular
    # files.upload_and_poll() returns a VectorStoreFile with a real .id.
    with open(filepath, "rb") as f:
        vector_store_file = client.vector_stores.files.upload_and_poll(
            vector_store_id=vector_store_id, file=f
        )
    return vector_store_file.id

def delete_file(vector_store_id: str, file_id: str) -> None:
    client.vector_stores.files.delete(vector_store_id=vector_store_id, file_id=file_id)
```

**Chunking strategy:** default OpenAI chunking (800 tokens, 400 overlap).
State this explicitly in the README — don't leave it unexplained.

**Critical: `file_search` must be forced on every run.** The Assistants API
treats `file_search` as a tool the model *may* call, not one it must call. In
testing, the model skipped it entirely and answered from its own pretrained
knowledge of OptiSigns' public site — producing wrong facts (e.g. "1 screen"
instead of the real "3 screens") and citing URLs that don't exist in the
uploaded docs. Since the system prompt is verbatim/frozen and can't be used to
force this, every call that starts a run against the Assistant MUST pass
`tool_choice={"type": "file_search"}`:

```python
run = client.beta.threads.runs.create_and_poll(
    thread_id=thread.id,
    assistant_id=assistant_id,
    tool_choice={"type": "file_search"},
)
```

Confirmed via direct API test (bypassing the Playground) that without this,
zero `tool_calls` steps occur and citations come back empty; with it, the
run's `tool_calls` step invokes `file_search` and the response's annotations
carry a real `file_citation` matching an uploaded file's id.

---

## Invariants

- Every `.md` file's first line is `Article URL: {html_url}` — required for
  citation matching per the system prompt.
- `state.json` is the single source of truth for delta detection — never
  re-derive "what changed" by comparing file timestamps alone; Zendesk's
  `updated_at` can be unreliable, content hash is the ground truth.
- Vector store files are append/delete only — no in-place edit exists in the
  API, don't try to find one.
- `main.py` always exits 0 on success, non-zero on any unhandled failure.
