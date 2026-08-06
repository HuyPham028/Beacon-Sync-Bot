# Code Standards

## Engineering Mindset

- Scope is sacred — this is a 10-hour take-home, not a production system.
  Build exactly what's needed for the 4 deliverables, nothing more.
- Clean over clever — a reviewer will read this code, keep it simple.
- Every external call (Zendesk, OpenAI) wrapped in try/except with a clear
  log message. Never let one failed article crash the whole run.

---

## Python Conventions

- Type hints on all function signatures
- `pathlib.Path` over raw string paths
- No bare `except:` — always catch specific exceptions or `Exception` with
  logging
- `requests` for HTTP, not `urllib`
- Environment variables read once at startup via `os.environ`, never scattered
  `os.getenv()` calls mid-function

---

## Logging

Use Python's `logging` module, not `print()`. Format:

```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)
```

End-of-run summary line is mandatory and must match this exact shape (the
grading rubric checks for this):

```python
logger.info(f"Sync complete: added={added_count} updated={updated_count} skipped={skipped_count}")
```

---

## Error Handling

```python
def process_article(article: dict) -> ArticleResult:
    try:
        markdown = to_markdown.convert(article)
        return ArticleResult(success=True, content=markdown)
    except Exception as e:
        logger.error(f"[process_article] Failed on article {article['id']}: {e}")
        return ArticleResult(success=False, error=str(e))
```

- Never let a single article's failure stop the batch
- Log the article ID with every error — needed to debug which article broke
- `main.py`'s top-level entry point catches any unhandled exception, logs it,
  and exits with a non-zero code

---

## Environment Variables

Defined in `.env`, documented in `.env.sample` with placeholder values —
never real keys committed.

| Variable | Used in |
|---|---|
| `OPENAI_API_KEY` | vectorstore/uploader.py |
| `VECTOR_STORE_NAME` | vectorstore/uploader.py (optional, has default) |

---

## Comments

- No comments explaining *what* the code does — code should be readable
- Comments only for *why* — e.g. why hash comparison instead of timestamp,
  why vector store files are delete+reupload instead of edit
