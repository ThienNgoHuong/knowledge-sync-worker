from unittest.mock import MagicMock, patch
from src.public_logs import publish_latest_run

import main as app

def test_skip_publishing_without_storage(monkeypatch):
    monkeypatch.delenv("AZURE_STORAGE_ACCOUNT", raising=False)

    result = publish_latest_run({"status": "Succeeded"})

    assert result is None


def test_publish_success(monkeypatch):
    monkeypatch.setenv("AZURE_STORAGE_ACCOUNT", "teststorage")
    monkeypatch.setenv(
        "AZURE_STATIC_WEBSITE_URL",
        "https://teststorage.web.core.windows.net/",
    )

    mock_service = MagicMock()
    mock_blob = MagicMock()

    mock_service.get_blob_client.return_value = mock_blob

    with (
        patch("src.public_logs.DefaultAzureCredential"),
        patch(
            "src.public_logs.BlobServiceClient",
            return_value=mock_service,
        ),
    ):
        result = publish_latest_run(
            {
                "status": "Succeeded",
                "added": 0,
                "updated": 0,
                "skipped": 30,
                "failed": 0,
            }
        )

    assert result == (
        "https://teststorage.web.core.windows.net/latest-run.json"
    )

    mock_blob.upload_blob.assert_called_once()

    _, kwargs = mock_blob.upload_blob.call_args

    assert kwargs["overwrite"] is True

    def test_main_success_does_not_publish_failure():
        with (
            patch.object(app, "run_pipeline") as mock_pipeline,
            patch.object(app, "publish_latest_run") as mock_publish,
        ):
            assert app.main() == 0

        mock_pipeline.assert_called_once()
        mock_publish.assert_not_called()

    def test_main_failure_publishes_failure_status():
        with (
            patch.object(
                app,
                "run_pipeline",
                side_effect=RuntimeError("Test failure"),
            ),
            patch.object(app, "publish_latest_run") as mock_publish,
        ):
            assert app.main() == 1

        published_summary = mock_publish.call_args.args[0]

        assert published_summary["status"] == "Failed"