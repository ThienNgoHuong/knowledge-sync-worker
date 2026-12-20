import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Cho phép import các module trong src/ khi chạy từ thư mục project.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.citations import get_citation_urls


SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""


def show_grounding_metadata(response):
    """Hiển thị các tài liệu thực sự được Gemini truy xuất."""

    print("\n" + "=" * 65)
    print("GROUNDING METADATA")
    print("=" * 65)

    candidates = response.candidates or []

    if not candidates:
        print("No candidates returned.")
        return

    metadata = candidates[0].grounding_metadata

    if not metadata:
        print("No grounding metadata returned.")
        return

    chunks = metadata.grounding_chunks or []

    print(f"Retrieved chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks, start=1):
        context = getattr(chunk, "retrieved_context", None)

        if not context:
            continue

        print(f"\n[Chunk {index}]")
        print(f"Document: {getattr(context, 'title', None) or 'N/A'}")
        print(f"URI: {getattr(context, 'uri', None) or 'N/A'}")

        text = getattr(context, "text", None)

        if text:
            preview = text.strip().replace("\n", " ")
            print(f"Content preview: {preview[:300]}")


def ask_optibot(client, model, store_name, question):
    response = client.models.generate_content(
        model=model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[
                types.Tool(
                    file_search=types.FileSearch(
                        file_search_store_names=[store_name]
                    )
                )
            ],
        ),
    )

    print("\n" + "=" * 65)
    print("OPTIBOT RESPONSE")
    print("=" * 65)
    print(response.text or "No answer returned.")

    print("\n" + "=" * 65)
    print("ARTICLE URL CITATIONS")
    print("=" * 65)

    citation_urls = get_citation_urls(response, limit=3)

    if citation_urls:
        for url in citation_urls:
            print(f"Article URL: {url}")
    else:
        print("No article URLs found in grounding metadata.")

    show_grounding_metadata(response)

    usage = getattr(response, "usage_metadata", None)

    if usage:
        print("\n" + "=" * 65)
        print("TOKEN USAGE")
        print("=" * 65)
        print(f"Prompt tokens: {getattr(usage, 'prompt_token_count', 'N/A')}")
        print(f"Response tokens: {getattr(usage, 'candidates_token_count', 'N/A')}")
        print(f"Total tokens: {getattr(usage, 'total_token_count', 'N/A')}")


def main():
    load_dotenv(ROOT / ".env")

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    store_name = os.getenv("GEMINI_FILE_SEARCH_STORE_ID")

    if not store_name:
        print("ERROR: GEMINI_FILE_SEARCH_STORE_ID is missing from .env")
        return 1

    if not api_key:
        print("ERROR: GEMINI_API_KEY is missing from .env")
        return 1

    client = genai.Client(api_key=api_key)

    print("=" * 65)
    print("OPTIBOT - INTERACTIVE SUPPORT ASSISTANT")
    print("=" * 65)
    print(f"Model: {model}")
    print(f"File Search Store: {store_name}")
    print("Mode: Gemini File Search (RAG)")
    print("Type 'exit' to quit.")
    print("=" * 65)

    try:
        while True:
            try:
                question = input("\nYou > ").strip()
            except EOFError:
                break

            if question.lower() in {"exit", "quit", "q"}:
                print("\nOptiBot session ended.")
                break

            if not question:
                continue

            try:
                ask_optibot(client, model, store_name, question)
            except Exception as exc:
                print(f"\nERROR: {type(exc).__name__}: {exc}")

    except KeyboardInterrupt:
        print("\nOptiBot session interrupted.")

    finally:
        client.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())