import logging

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"


def fetch_all_articles() -> list[dict]:
    articles: list[dict] = []
    url: str | None = f"{BASE_URL}?per_page=100"

    while url:
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            logger.error(f"[fetch_all_articles] Failed fetching {url}: {e}")
            raise

        page_articles = [a for a in data["articles"] if not a.get("draft")]
        articles.extend(page_articles)
        logger.info(f"[fetch_all_articles] Fetched {len(page_articles)} articles from {url}")
        url = data.get("next_page")

    return articles
