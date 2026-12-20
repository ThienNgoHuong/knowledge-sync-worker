import json
import logging
import os
from datetime import datetime, timezone

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient, ContentSettings


logger = logging.getLogger(__name__)


def publish_latest_run(summary: dict) -> str | None:
    """
    Publish the latest pipeline result as a public JSON file.

    On local development, skip publishing if storage is not configured.
    On Azure, use Managed Identity to authenticate with Blob Storage.
    """
    account_name = os.getenv("AZURE_STORAGE_ACCOUNT")

    if not account_name:
        logger.info(
            "AZURE_STORAGE_ACCOUNT not configured. "
            "Skipping public log publishing."
        )
        return None

    client_id = os.getenv("AZURE_CLIENT_ID")

    credential = DefaultAzureCredential(managed_identity_client_id=client_id or None)

    account_url = f"https://{account_name}.blob.core.windows.net"

    blob_service = BlobServiceClient(
        account_url=account_url,
        credential=credential,
    )

    document = {
        "job": os.getenv("AZURE_JOB_NAME", "knowledge-sync-worker"),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **summary,
    }

    content = json.dumps(
        document,
        indent=2,
        ensure_ascii=False,
    )

    blob_client = blob_service.get_blob_client(
        container="$web",
        blob="latest-run.json",
    )

    try:
        blob_client.upload_blob(
            content.encode("utf-8"),
            overwrite=True,
            content_settings=ContentSettings(
                content_type="application/json",
                cache_control="no-cache",
            ),
        )
    finally:
        blob_service.close()
        credential.close()

    public_endpoint = os.getenv("AZURE_STATIC_WEBSITE_URL")

    if public_endpoint:
        public_url = (
            public_endpoint.rstrip("/") + "/latest-run.json"
        )
        logger.info("Public log updated: %s", public_url)
        return public_url

    logger.info("Public log uploaded: latest-run.json")
    return None