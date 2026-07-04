import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent
load_dotenv(REPO_ROOT / ".env")

from scraper import state, to_markdown, zendesk_client  # noqa: E402
from vectorstore import uploader  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

ARTICLES_DIR = REPO_ROOT / "data" / "articles"
STATE_PATH = REPO_ROOT / "data" / "state.json"
TRACKED_IDS_PATH = REPO_ROOT / "data" / "tracked_ids.json"


def main() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY not set")
    vector_store_name = os.environ.get("VECTOR_STORE_NAME", "optisigns-docs")

    vector_store_id = uploader.create_or_get_vector_store(vector_store_name)

    current_state = state.load_state(STATE_PATH)
    # Fixed, separate from state.json's keys on purpose: state.json only
    # records ids we've successfully synced, so deriving the tracked set
    # from it makes "added" unreachable (a removed/never-synced id would
    # simply drop out of scope instead of being re-added).
    tracked_ids = set(json.loads(TRACKED_IDS_PATH.read_text(encoding="utf-8")))

    all_articles = zendesk_client.fetch_all_articles()
    in_scope = [a for a in all_articles if str(a["id"]) in tracked_ids]
    logger.info(
        f"Fetched {len(all_articles)} live articles, {len(in_scope)} in tracked scope"
    )

    converted = []
    for article in in_scope:
        try:
            slug, content = to_markdown.convert(article)
            converted.append({"id": str(article["id"]), "slug": slug, "content": content})
        except Exception as e:
            logger.error(f"[main] Failed converting article {article.get('id')}: {e}")

    diff_result = state.diff(converted, current_state)

    new_state = dict(current_state)
    added_count = 0
    updated_count = 0

    for article in diff_result["added"]:
        try:
            filepath = ARTICLES_DIR / f"{article['slug']}.md"
            filepath.write_text(article["content"], encoding="utf-8")
            file_id = uploader.upload_file(vector_store_id, filepath)
            new_state[article["id"]] = {
                "hash": article["hash"],
                "file_id": file_id,
                "slug": article["slug"],
            }
            added_count += 1
            logger.info(f"Added {article['slug']} -> file_id={file_id}")
        except Exception as e:
            logger.error(f"[main] Failed adding article {article['id']}: {e}")

    for article in diff_result["updated"]:
        try:
            uploader.delete_file(vector_store_id, article["old_file_id"])
            filepath = ARTICLES_DIR / f"{article['slug']}.md"
            filepath.write_text(article["content"], encoding="utf-8")
            file_id = uploader.upload_file(vector_store_id, filepath)
            new_state[article["id"]] = {
                "hash": article["hash"],
                "file_id": file_id,
                "slug": article["slug"],
            }
            updated_count += 1
            logger.info(f"Updated {article['slug']} -> file_id={file_id}")
        except Exception as e:
            logger.error(f"[main] Failed updating article {article['id']}: {e}")

    state.save_state(new_state, STATE_PATH)

    skipped_count = len(diff_result["skipped"])
    logger.info(
        f"Sync complete: added={added_count} updated={updated_count} skipped={skipped_count}"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"[main] Unhandled failure: {e}")
        sys.exit(1)
