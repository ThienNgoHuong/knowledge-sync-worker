import os
import sys

from dotenv import load_dotenv

def main():
    print("=" * 40)
    print("Knowledge Sync Worker")
    print("=" * 40)

    load_dotenv()

    print(f"Python version: {sys.version.split()[0]}")

    api_key = os.getenv("GEMINI_API_KEY")

    if api_key:
        print("Gemini API Key: Configured")
    else:
        print("Gemini API Key: Missing")

    print("=" * 40)
    print("Environment setup completed!")

if __name__ == "__main__":
    main()