import os

from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(model="gemini-3.5-flash-lite", contents="Reply with exactly: Gemini API connected")
    print(response.text)

if __name__ == "__main__":
    main()