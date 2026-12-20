import requests

BASE_URL = "https://support.optisigns.com"

API_URL = f"{BASE_URL}/api/v2/help_center/en-us/articles.json"

def fetch_articles(limit=30):
    """
    Fetch articles using Zendesk Help Center API.

    Args:
        limit: Minium number of valid articles to fetch.

    Returns:
        List of article dictionaries
    """

    articles = []
    seen_ids = set()

    next_url = API_URL

    headers = {
        "Accept": "application/json"
    }

    params = {
        "per_page": 30
    }

    page_number = 1

    while next_url and len(articles) < limit:
        print(f"\nFetching page {page_number}...")

        response = requests.get(next_url, headers=headers, params=params, timeout=20)

        response.raise_for_status()

        data = response.json()
        page_articles = data.get("articles", [])

        for article in page_articles:
            article_id = article.get("id")
            article_body = article.get("body")
            if not article_id or not article_body:
                continue

            if article_id in seen_ids:
                continue

            seen_ids.add(article_id)
            articles.append(article)

            if (len(articles) >= limit):
                break

        print(f"Total valid articles: {len(articles)}")

        next_url = data.get("next_page")

        params = None

        page_number += 1

    if len(articles) < limit:
        raise RuntimeError(f"only fetched {len(articles)} articles. "
                            f"Required: {limit}")

    return articles

if __name__ == "__main__":
    try:
        articles = fetch_articles(limit=30)
        print("\n" + "=" * 50)
        print("SCRAPING SUMARY")
        print("=" * 50)

        print(f"Total articles: {len(articles)}")

        for index, article in enumerate(articles, start=1):
            print("-" * 50)

            print(f"Article #{index}")
            print(f"ID: {article.get('id')}")
            print(f"Title: {article.get('title')}")
            print(f"URL: {article.get('url')}")
            print(f"Updated: {article.get('updated_at')}")

        print("\nScraping Completed successfully!")

    except (requests.RequestException, ValueError, RuntimeError) as error:
        print(f"\nScraping failed: {error}")
        raise

def fetch_article_by_id(article_id: int):
    """Fetch one specific article from the Zendesk Help Center API."""
    import requests

    url = (
        "https://support.optisigns.com"
        f"/api/v2/help_center/en-us/articles/{article_id}.json"
    )

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    article = response.json()["article"]

    if not article.get("body"):
        raise ValueError(f"Article {article_id} has no content")

    return article
