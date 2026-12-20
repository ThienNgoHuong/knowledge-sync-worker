from types import SimpleNamespace
from src.citations import extract_article_url

from src import citations

def test_extract_article_url(tmp_path):

    markdown_file = tmp_path / "article.md"

    markdown_file.write_text(
        "# Test Article\n\n"
        "Article URL: https://support.optisigns.com/test\n",
        encoding="utf-8"
    )

    result = citations.extract_article_url(markdown_file)

    assert result == "https://support.optisigns.com/test"

def test_missing_article_url(tmp_path):
    markdown_file = tmp_path / "article.md"

    markdown_file.write_text(
        "# Test Article\n\nNo URL here.",
        encoding="utf-8"
    )

    result = citations.extract_article_url(markdown_file)

    assert result is None

def test_duplicate_citations(tmp_path, monkeypatch):
    monkeypatch.setattr(citations, "ARTICLES_DIR", tmp_path)

    filename = "test-article.md"

    (tmp_path / filename).write_text(
        "# Test\n\n"
        "Article URL: https://support.optisigns.com/test\n",
        encoding="utf-8"
    )

    context = SimpleNamespace(title=filename)

    chunks = [
        SimpleNamespace(retrieved_context=context),
        SimpleNamespace(retrieved_context=context)
    ]

    grounding = SimpleNamespace(
        grounding_chunks=chunks
    )

    response = SimpleNamespace(
        candidates=[
            SimpleNamespace(grounding_metadata=grounding)
        ]
    )

    result = citations.get_citation_urls(response)

    assert result == [
        "https://support.optisigns.com/test"
    ]

    def test_extract_article_url_from_markdown(tmp_path):
        markdown_file = tmp_path / "youtube.md"

        markdown_file.write_text(
            "# How to Use YouTube with OptiSigns\n\n"
            "Article URL: "
            "https://support.optisigns.com/hc/en-us/articles/360051014713\n",
            encoding="utf-8",
        )

        result = extract_article_url(markdown_file)

        assert result == (
            "https://support.optisigns.com/hc/en-us/articles/360051014713"
        )

