import os

from dotenv import load_dotenv
from google import genai


def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    store_id = os.getenv("GEMINI_FILE_SEARCH_STORE_ID")

    if not api_key or not store_id:
        raise ValueError("Missing Gemini API configuration")

    client = genai.Client(api_key=api_key)

    print("=" * 50)
    print("GEMINI FILE SEARCH ACCESS CHECK")
    print("=" * 50)

    print(f"Configured Store: {store_id}")

    print("\nListing accessible File Search Stores...")

    stores = list(client.file_search_stores.list())

    print(f"Accessible stores: {len(stores)}")

    found = False

    for store in stores:
        print(f"- {store.name}")

        if store.name == store_id:
            found = True

    print("\nConfigured Store accessible:", found)

    if not found:
        raise RuntimeError(
            "Configured store is not accessible "
            "with the current API key."
        )

    print("\nChecking document access...")

    documents = list(
        client.file_search_stores.documents.list(
            parent=store_id
        )
    )

    print(f"Accessible documents: {len(documents)}")

    print("\nSUCCESS: Store access verified!")


if __name__ == "__main__":
    main()