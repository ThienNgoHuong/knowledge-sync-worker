from pathlib import Path
import re

ARTICLES_DIR = Path("data/articles")

def extract_article_url(markdown_file: Path):
    """
    Extract the original Article URL from a Markdown file.
    """

    if not markdown_file.is_file():
        return None

    content = markdown_file.read_text(encoding="utf-8")

    match = re.search(
        r"^Article URL:\s*(https?://\S+)",
        content,
        flags=re.MULTILINE,
    )
    if match:
        return match.group(1)

    return None

def get_citation_urls(response, limit=3):
    """
    Resolve retrieved Gemini documents to original article URLs.
    """

    if not response.candidates:
        return []
    grounding = response.candidates[0].grounding_metadata

    if not grounding or not grounding.grounding_chunks:
        return []

    citations = []
    seen_urls = set()

    for chunk in grounding.grounding_chunks:
        context = chunk.retrieved_context

        if not context or not context.title:
            continue

        filename = Path(context.title).name

        markdown_file = ARTICLES_DIR / filename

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