import os
import time

from pathlib import Path
from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    store_id = os.getenv("GEMINI_FILE_SEARCH_STORE_ID")

    if not api_key or not store_id:
        raise ValueError("Missing Gemini API key or File Search Store ID")

    client = genai.Client(api_key=api_key)

    article_dir = Path("data/articles")
    markdown_files = sorted(article_dir.glob("*.md"))

    if not markdown_files:
        raise FileNotFoundError("No Markdown files fount in data/articles")

    file_path = markdown_files[0]

    print(f"Uploading {file_path.name}")

    operation =  client.file_search_stores.upload_to_file_search_store(
        file_search_store_name=store_id,
        file=str(file_path),
        config={"display_name": file_path.name}
    )

    while not operation.done:
        print("Processing document...")
        time.sleep(5)

        operation = client.operations.get(operation)

    if operation.error:
        raise RuntimeError(f"File indexing failed: {operation.error}")

    print("File uploaded and indexed successfully!")

if __name__ == "__main__":
    main()