import requests

BASE_URL = "https://support.optisigns.com"

API_ENDPOINT = "/api/v2/help_center/en-us/articles.json"

def fetch_articles():
    """Fetch articles using Zendesk Help Center API."""

    url = BASE_URL + API_ENDPOINT
    headers = {
        "Accept": "application/json"
    }

    params = {
        "per_page": 30
    }

    try:
        print(f"Requesting: {url}")
        response = requests.get(url, headers=headers, params=params, timeout=20)

        print(f"HTTP Status: {response.status_code}")

        response.raise_for_status()
        data = response.json()
        articles = data.get("articles", [])

        print(f"Fetched {len(articles)} articles")
        return articles

    except requests.exceptions.RequestException as error:
        print(f"Request failed: {error}")
        return []

    except ValueError as error:
        print(f"Invalid JSON response: {error}")
        return [];

if __name__ == "__main__":
    articles = fetch_articles()

    for article in articles[:5]:
        print("-" * 50)
        print(f"ID: {article.get('id')}")
        print(f"Title: {article.get('title')}")
        print(f"URL: {article.get('url')}")

