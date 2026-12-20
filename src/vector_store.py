import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.auth import api_key

ARTICLES_DIR = Path("data/articles")

def create_client():
    """
    Create Gemini API client
    """

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing")

    return genai.Client(api_key=api_key)

def get_store_id():
    """
    Get File Search Store ID from environment.
    """

    load_dotenv()

    store_id = os.getenv("GEMINI_FILE_SEARCH_STORE_ID")

    if not store_id:
        raise ValueError("Gemini File Search Store ID is missing")

    return store_id

def get_existing_documents(client, store_id):
    """
    Get filenames already indexed in the store.
    """
    exsting_files = set()

    documents = client.file_search_stores.documents.list(parent=store_id)

    for document in documents:
        if document.display_name:
            exsting_files.add(document.display_name)

    return exsting_files

def upload_files(client, store_id, file_path):
    """
    Upload one Markdown file and wait for indexing.
    """

    print(f"Uploading: {file_path.name}")

    operation = client.file_search_stores.upload_to_file_search_store(
        file_search_store_name=store_id,
        file=str(file_path),
        config={
            "display_name": file_path.name,
            "chunking_config": {
                "white_space_config": {
                    "max_tokens_per_chunk": 200,
                    "max_overlap_tokens": 20
                }
            }
        }
    )

    while not operation.done:
        time.sleep(5)

        operation = client.operations.get(operation)

    if operation.error:
        raise RuntimeError(f"Indexing failed: {operation.error}")
    print(f"Success: {file_path.name}")


def upload_all_articles():
    """
    Upload Markdown files that are not already present in the Gemini File Search store.
    """
    client = create_client()
    store_id = get_store_id()

    markdown_files = sorted(ARTICLES_DIR.glob("*.md"))

    if not markdown_files:
        raise FileNotFoundError("No Markdown files found in data/articles")
    print(f"found {len(markdown_files)} Markdown files")

    existing_files = get_existing_documents(client, store_id)
    print(f"Existing documents in store: "f"{len(existing_files)}")

    added = 0;
    skipped = 0;
    failed = 0;

    for file_path in markdown_files:
        if file_path.name in existing_files:
            print(f"Skipped: {file_path.name}")

            skipped += 1
            continue
        try:
            upload_files(client, store_id, file_path)

            added += 1

        except Exception as error:
            print(f"Failed: {file_path.name}")
            print(f"Error: {error}")

            failed += 1

    print("\n" + "=" * 50)
    print("UPLOAD SIMMARY")
    print("=" * 50)

    print(f"Total files: {len(markdown_files)}")
    print(f"Added: {added}")
    print(f"Skipped: {skipped}")
    print(f"Failed: {failed}")

    if failed > 0:
        raise RuntimeError(f"{failed} files failed to upload")

if __name__ == "__main__":
    upload_all_articles()
