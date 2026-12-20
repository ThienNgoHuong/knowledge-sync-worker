from unittest.mock import patch

from main import main, run_pipeline


def test_pipeline_success():

    fake_articles = [
        {"id": index, "title": f"Article {index}"}
        for index in range(30)
    ]

    fake_sync_result = {
        "total": 30,
        "added": 0,
        "updated": 0,
        "skipped": 30,
        "failed": 0,
    }

    with (
        patch(
            "main.fetch_articles",
            return_value=fake_articles
        ) as mock_fetch,

        patch(
            "main.save_articles",
            return_value=30
        ) as mock_save,

        patch(
            "main.sync_articles",
            return_value=fake_sync_result
        ) as mock_sync,
    ):

        result = run_pipeline()

        mock_fetch.assert_called_once_with(limit=30)

        mock_save.assert_called_once_with(fake_articles)

        mock_sync.assert_called_once()

        assert result == fake_sync_result


def test_pipeline_failure():

    with patch(
        "main.fetch_articles",
        side_effect=RuntimeError("Zendesk API unavailable")
    ):

        exit_code = main()

        assert exit_code == 1