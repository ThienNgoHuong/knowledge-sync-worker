import re
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from markdownify import markdownify

from src.scrapper import fetch_articles

OUTPUT_DIR = Path("data/articles")

def clean_html(html: str) -> str:
    """
    Remove unwanted elements from HTML.
    """

    soup = BeautifulSoup(html, "html.parser")

    unwanted_tags = ["script", "style", "nav", "footer", "aside", "iframe"]

    for tag in soup.find_all(unwanted_tags):
        tag.decompose()

    return str(soup)

def html_to_markdown(html: str) -> str:
    """
    Convert HTML content to clean Markdown.
    """

    cleaned_html = clean_html(html)

    markdown = markdownify(cleaned_html, heading_style="ATX", bullets="-")

    markdown = re.sub(r"\n{3,}", "\n\n", markdown)

    return markdown.strip()

def generate_slug(title: str) -> str:
    """
    Convert article to a filename slug.
    """

    slug = title.lower().strip()

    slug = re.sub(r"[^a-z0-9]+", "-", slug)

    return slug.strip("-") or "untitled"

def article_to_markdown(article: dict) -> str:
    """
    Convert a Zendesk article into a Markdown article.
    """

    title = article.get("title", "Untitled")
    url = get_article_url(article)
    updated_at = article.get("updated_at", "")
    html_body = article.get("body") or ""
    content = html_to_markdown(html_body)

    markdown = (
        f"# {title}\n\n"
        f"Article URL: {url}\n\n"
        f"Last Updated: {updated_at}\n\n"
        f"---\n\n"
        f"{content}\n"
    )

    return markdown

def save_articles(articles: list) -> int:
    """
    Save articles as individual Markdown files.
    """

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    saved_count = 0;

    for article in articles:
        article_id = article.get("id")
        title = article.get("title", "Untitled")

        if article_id is None or not article.get("body"):
            continue

        slug = generate_slug(title)
        filename = f"{article_id}-{slug}.md"
        filepath = OUTPUT_DIR / filename
        markdown_content = article_to_markdown(article)

        filepath.write_text(markdown_content, encoding="utf-8")

        print(f"Saved: {filename}")

        saved_count += 1

    return saved_count


def get_article_url(article: dict) -> str:
    """
    Return a public Help Center URL, not API URL
    """

    html_url = article.get("url") or ""

    if html_url:
        parsed = urlparse(html_url)

        if (
            parsed.scheme == "https"
            and parsed.netloc == "support.optisigns.com"
            and parsed.path.startswith("/hc/")
        ):
            return html_url

    article_id = article.get("id")
    locale = article.get("locale") or "en-us"

    if not article_id:
        raise ValueError("Article ID is missing")

    return (
        f"https://support.optisigns.com/"
        f"hc/{locale}/articles/{article_id}/"
    )

def main():

    print("=" * 50)
    print("OptiSigns Article to Markdown Converter")
    print("=" * 50)

    articles = fetch_articles(limit=30)

    print(f"\nFetched articles: {len(articles)}")

    saved_count = save_articles(articles)

    print("\n" + "=" * 50)
    print("CONVERSION SUMMARY")
    print("=" * 50)

    print(f"Articles fetched: {len(articles)}")
    print(f"Markdown files saved: {saved_count}")

    if saved_count < 30:
        raise RuntimeError(
            "Conversion failed: fewer than 30 articles saved."
        )

    print("\nConversion completed successfully!")


if __name__ == "__main__":
    main()