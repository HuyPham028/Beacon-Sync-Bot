import hashlib
import json
from pathlib import Path


def hash_content(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def save_state(state: dict, path: Path) -> None:
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def load_state(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def diff(articles: list[dict], state: dict) -> dict:
    added: list[dict] = []
    updated: list[dict] = []
    skipped: list[str] = []

    for article in articles:
        article_id = article["id"]
        new_hash = hash_content(article["content"])
        existing = state.get(article_id)

        if existing is None:
            added.append({**article, "hash": new_hash})
        elif existing["hash"] != new_hash:
            updated.append({**article, "hash": new_hash, "old_file_id": existing["file_id"]})
        else:
            skipped.append(article_id)

    return {"added": added, "updated": updated, "skipped": skipped}
