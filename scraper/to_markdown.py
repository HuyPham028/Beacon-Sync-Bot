import re
from urllib.parse import urlparse

from markdownify import markdownify


def convert(article: dict) -> tuple[str, str]:
    slug = _slugify(article["html_url"])
    body_markdown = markdownify(
        article["body"] or "",
        heading_style="ATX",
        bullets="-",
        escape_asterisks=False,
        escape_underscores=False,
        escape_misc=False,
    ).strip()
    body_markdown = re.sub(r"\n{3,}", "\n\n", body_markdown)
    content = (
        f"Article URL: {article['html_url']}\n\n"
        f"# {article['title']}\n\n"
        f"{body_markdown}\n"
    )
    return slug, content


def _slugify(html_url: str) -> str:
    last_segment = urlparse(html_url).path.rstrip("/").rsplit("/", 1)[-1]
    return re.sub(r"[^a-z0-9-]+", "-", last_segment.lower()).strip("-")
