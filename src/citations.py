from pathlib import Path
import re
import logging

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ARTICLES_DIR = PROJECT_ROOT / "data" / "articles"


def extract_article_url(markdown_file: Path):
    """
    Extract the original Article URL from a Markdown file.
    """

    if not markdown_file.is_file():
        logger.warning(
            "Citation file not found: %s",
            markdown_file,
        )
        return None

    content = markdown_file.read_text(encoding="utf-8")

    match = re.search(
        r"^Article URL:\s*(https?://\S+)",
        content,
        flags=re.MULTILINE,
    )

    if match:
        return match.group(1)

    logger.warning(
        "Article URL not found in: %s",
        markdown_file,
    )

    return None


def get_citation_urls(response, limit=3):
    """
    Resolve retrieved Gemini documents to original article URLs.
    """

    candidates = getattr(response, "candidates", None)

    if not candidates:
        return []

    grounding = getattr(
        candidates[0],
        "grounding_metadata",
        None,
    )

    if not grounding:
        return []

    chunks = getattr(grounding, "grounding_chunks", None)

    if not chunks:
        return []

    citations = []
    seen_urls = set()

    for chunk in chunks:
        context = getattr(chunk, "retrieved_context", None)

        if not context:
            continue

        title = getattr(context, "title", None)

        if not title:
            continue

        filename = Path(title).name
        markdown_file = ARTICLES_DIR / filename

        logger.info(
            "Resolving citation: %s",
            markdown_file,
        )

        article_url = extract_article_url(markdown_file)

        if not article_url:
            continue

        if article_url in seen_urls:
            continue

        seen_urls.add(article_url)
        citations.append(article_url)

        if len(citations) >= limit:
            break

    return citations