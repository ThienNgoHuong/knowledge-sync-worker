import hashlib
import logging
import time
from fileinput import filename
from pathlib import Path

from src.vector_store import create_client, get_store_id

ARTICLES_DIR = Path("data/articles")

CHUNK_SIZE = 200
CHUNK_OVERLAP = 20

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

logger = logging.getLogger(__name__)

def calculate_sha256(file_path: Path) -> str:
    """
    Calculate the sha256 hash of a file.
    """

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(8192), b""):
            sha256.update(block)

    return sha256.hexdigest()

def get_document_hash(document):
    """
    Read SHA-256 from a Gemini document's metadata.
    Return None for a legacy documents without a hash.

    """

    for metadata in document.custom_metadata or []:
        if metadata.key == "sha256":
            return metadata.string_value

    return None

def get_remote_documents(client, store_id):
    """
    Read all documents currently stored in Gemini

    Returns:
        Dictionanry:
            filename -> list of remote documents
    """

    documents_by_filename = {}

    documents = client.file_search_stores.documents.list(parent=store_id)

    for document in documents:
        filename = document.display_name
        if not filename:
            continue

        documents_by_filename.setdefault(filename, []).append(document)

    return documents_by_filename

def upload_document(client, store_id, file_path, file_hash):
    """
    Upload a Markdown file with its SHA-256 metadata
    """

    logger.info("Uploading: %s", file_path.name)

    operation = (
        client.file_search_stores.upload_to_file_search_store(
            file_search_store_name=store_id,
            file=str(file_path),
            config={
                "display_name": file_path.name,
                "mime_type": "text/markdown",
                "custom_metadata": [
                    {
                        "key": "sha256",
                        "string_value": file_hash,
                    }
                ],
                "chunking_config": {
                    "white_space_config": {
                        "max_tokens_per_chunk": CHUNK_SIZE,
                        "max_overlap_tokens": CHUNK_OVERLAP,
                    }
                },

            }
        )
    )
    while not operation.done:
        time.sleep(5)

        operation = client.operations.get(operation)

    if operation.error:
        raise RuntimeError(f"Indexing failed: {operation.error}")

    logger.info("Indexed: %s", file_path.name)

def delete_document(client, document):
    """
    Delete an old document and its chunks.
    """

    logger.info("Deleting old document: %s", document.name)

    client.file_search_stores.documents.delete(name=document.name, config={"force": True})


def sync_articles():
    """
    Synchronize local Markdown files with Gemini File Search.
    Detects added, updated, and unchanged files.
    """

    client = create_client()

    store_id = get_store_id()

    markdown_files = sorted(ARTICLES_DIR.glob("*.md"))

    if not markdown_files:
        raise FileNotFoundError("No Markdown files found in data/articles")

    remote_documents = get_remote_documents(client, store_id)

    added = 0
    updated = 0
    skipped = 0
    failed = 0

    for file_path in markdown_files:
        filename = file_path.name
        file_hash = calculate_sha256(file_path)
        existing = remote_documents.get(filename, [])

        matching =[
            document
            for document in existing
            if get_document_hash(document) == file_hash
        ]

        try:
            if matching:
                obsolete = [
                    document
                    for document in existing
                    if document not in matching
                ]

                for document in obsolete:
                    delete_document(client, document)

                for document in matching[1:]:
                    delete_document(client, document)
                logger.info("SKIPPED: %s", filename)

                skipped += 1
                continue

            upload_document(client, store_id, file_path, file_hash)

            for document in existing:
                delete_document(client, document)

            if existing:
                logger.info("UPDATED: %s", filename)
                updated += 1

            else:
                logger.info("ADDED: %s", filename)
                added += 1

        except Exception:
            failed += 1

            logger.exception("FAILED: %s", filename)

    logger.info("=" * 50)
    logger.info("SYNC SUMMARY")
    logger.info("=" * 50)

    logger.info("Total files: %s", len(markdown_files))
    logger.info("Added: %s", added)
    logger.info("Updated: %s", updated)
    logger.info("Skipped: %s", skipped)
    logger.info("Failed: %s", failed)

    if failed:
        raise RuntimeError(f"Synchronization failed for {failed} files")

    return {
        "total": len(markdown_files),
        "added": added,
        "updated": updated,
        "skipped": skipped,
        "failed": failed,
    }


if __name__ == "__main__":
    sync_articles()

