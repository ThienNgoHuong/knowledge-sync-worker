from types import SimpleNamespace

from src.sync import (calculate_sha256, get_document_hash,)
from unittest.mock import MagicMock, patch

from src.sync import upload_document


def test_same_content_same_hash(tmp_path):

    file_a = tmp_path / "a.md"
    file_b = tmp_path / "b.md"

    file_a.write_text("# Hello", encoding="utf-8")

    file_b.write_text("# Hello",encoding="utf-8")

    assert calculate_sha256(file_a) == calculate_sha256(file_b)


def test_changed_content_different_hash(tmp_path):

    file_path = tmp_path / "article.md"

    file_path.write_text("# Version 1",encoding="utf-8")

    first_hash = calculate_sha256(file_path)

    file_path.write_text("# Version 2",encoding="utf-8")

    second_hash = calculate_sha256(file_path)

    assert first_hash != second_hash


def test_read_remote_hash():

    document = SimpleNamespace(
        custom_metadata=[
            SimpleNamespace(
                key="sha256",
                string_value="abc123"
            )
        ]
    )

    assert get_document_hash(document) == "abc123"


def test_legacy_document_without_hash():

    document = SimpleNamespace(custom_metadata=[])

    assert get_document_hash(document) is None

    def test_upload_markdown_uses_correct_mime_type(tmp_path):
        # Create a temporary Markdown file
        file_path = tmp_path / "article.md"

        file_path.write_text(
            "# Test Article",
            encoding="utf-8"
        )

        # Create a fake Gemini client
        client = MagicMock()

        # Simulate an upload operation that completes immediately
        client.file_search_stores.upload_to_file_search_store.return_value.done = True

        client.file_search_stores.upload_to_file_search_store.return_value.error = None

        # Call the real upload_document function
        upload_document(
            client=client,
            store_id="fileSearchStores/test-store",
            file_path=file_path,
            file_hash="abc123"
        )

        # Inspect the arguments used for uploading
        call_args = (
            client.file_search_stores
            .upload_to_file_search_store
            .call_args
        )

        config = call_args.kwargs["config"]

        assert config["mime_type"] == "text/markdown"