import os

from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing")

    client = genai.Client(api_key=api_key)

    store = client.file_search_stores.create(config={"display_name": "knowledge-sync-store"})

    print("File Search Store created successfully!")
    print(f"Store name: {store.name}")

if __name__ == "__main__":
    main()