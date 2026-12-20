import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from src.citations import get_citation_urls

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""

def create_client():
    """
    Create GeminiAPI client.
    """

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY environment is missing.")

    return genai.Client(api_key=api_key)

def ask_optibot(question: str):
    """
    Ask Optibot using documents in Gemini File Search.
    """

    load_dotenv()

    store_id = os.getenv("GEMINI_FILE_SEARCH_STORE_ID")

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    if not store_id:
        raise ValueError("GEMINI_FILE_SEARCH_STORE_ID is missing.")

    client = create_client()

    reasponse = client.models.generate_content(
        model=model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[
                types.Tool(
                    file_search=types.FileSearch(
                        file_search_store_names=[store_id]
                    )
                )
            ]
        )
    )
    return reasponse

def main():
    question = "How do I add a YouTube video?"

    print("=" * 60)
    print("OPTIBOT AI ASSISTANT")
    print("=" * 60)

    print(f"\nQuestion: {question}")
    print("\nSearching knowledge base...")

    response = ask_optibot(question)

    print("\n" + "=" * 60)
    print("OPTIBOT RESPONSE")
    print("=" * 60)

    answer = response.text or "No answer returned."

    print(answer)

    citation_urls = get_citation_urls(response)

    if citation_urls:
        print("\nSOURCES")
        for url in citation_urls:
            print(f"Article URL: {url}")

    else:
        print("\nNo document citations found.")

    print("\n" + "=" * 60)
    print("GROUNDING METADATA")
    print("=" * 60)

    if response.candidates:
        grounding = response.candidates[0].grounding_metadata

        if grounding:
            print(grounding)
        else:
            print("No grounding metadata returned.")
    else:
        print("No candidates returned.")

if __name__ == "__main__":
    main()


