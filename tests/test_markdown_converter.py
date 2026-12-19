from src.markdown_converter import (clean_html,html_to_markdown,generate_slug)


def test_remove_script():

    html = """
    <h1>Hello</h1>
    <script>alert("test")</script>
    """

    result = clean_html(html)

    assert "<script>" not in result
    assert "Hello" in result


def test_convert_heading():

    html = "<h2>Installation</h2>"

    result = html_to_markdown(html)

    assert "## Installation" in result


def test_preserve_relative_links():

    html = '<a href="/docs/setup">Setup</a>'

    result = html_to_markdown(html)

    assert "[Setup](/docs/setup)" in result


def test_generate_slug():

    result = generate_slug("How to Add YouTube Videos!")

    assert result == "how-to-add-youtube-videos"