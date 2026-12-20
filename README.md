# Knowledge Sync Worker — OptiBot Mini-Clone

A one-shot Python worker that fetches OptiSigns Help Center articles, converts HTML to Markdown, and incrementally indexes them in **Gemini File Search**. A separate CLI demonstrates grounded OptiBot answers with source citations.

## Setup & run

Requires Python 3.11 and a Gemini API key with File Search access.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.sample .env
```

Set `GEMINI_API_KEY` and `GEMINI_MODEL` in `.env`; set the File Search Store variable used by your code to an existing store's **resource name** (`fileSearchStores/...`).


Use the returned `s.name`, not the human-readable display name. Stores belong to the API key's Google Cloud **project**, not to the key individually; an empty list means no accessible stores in that project.

```powershell
python main.py                         # Fetch → Markdown → API sync; exit
python scripts/interactive_demo.py     # Interactive RAG Q&A
python -m pytest -q                   # Tests
```

**Sanity check:** Ask **“How do I add a YouTube video?”** in the CLI. Inspect the answer, `Article URL:` citations, and retrieved grounding chunks. [CLI screenshot and grounding evidence](screenshots/04.2-optibot-demo.png).

## Ingestion & incremental sync

- **Source:** OptiSigns Zendesk Help Center API: 30 articles plus the YouTube guide (**31 total**). HTML becomes Markdown in `data/articles/`, retaining headings, links, and original `Article URL:`.
- **API-only indexing:** `src/sync.py` uploads Markdown via the Gemini File Search Python API (not manual UI upload). **Chunking strategy:** use short, overlapping text chunks (up to **200 tokens**, **20-token overlap**) to retrieve focused passages while keeping context across boundaries; verify these values against the active upload configuration in `src/sync.py`. Gemini performs indexing and embedding. The worker logs file counts and `Added / Updated / Skipped / Failed`; retrieved grounding chunks are **not** the total number of indexed chunks.
- **Delta sync:** SHA-256 hashes skip unchanged files; changed files are replaced and missing local documents are reconciled with the store.
- **Assistant:** `src/assistant.py` uses the required OptiBot system prompt and File Search; citations map back to up to three source article URLs.

## Docker & scheduled cloud run

```powershell
docker build -t knowledge-sync-worker .
docker run --rm --env-file .env knowledge-sync-worker
```

The container runs `main.py` once and exits with code **0** on success; it never waits for user input. An **Azure Container Apps Job** (`job-knowledge-sync-v2`, Korea Central) runs daily at **02:00 ICT** (`0 19 * * *` UTC). Azure managed identity publishes the latest execution summary to a public JSON endpoint.

**Public last-run JSON:** [latest-run.json](https://stkslogs2026v2.z12.web.core.windows.net/latest-run.json) · **Cloud evidence:** [Azure execution](screenshots/05-azure-job-succeeded.png).

## Scope & limitations

This is a **31-article proof of concept**, not a complete Help Center mirror. The current logs do not report a verified total indexed-chunk count. The assistant is demonstrated in a **Python CLI**, not the AI Studio UI requested by the brief.
