from unittest.mock import MagicMock, patch

from src.public_logs import publish_latest_run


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