import sys
import logging
import time

from src.scrapper import fetch_articles, fetch_article_by_id
from src.markdown_converter import save_articles
from src.sync import sync_articles
from src.public_logs import publish_latest_run

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)

logger = logging.getLogger(__name__)

def run_pipeline():
    """
    Run the complete knowledge synchronization pipeline.
    """

    start_time = time.monotonic()

    logger.info("=" * 60)
    logger.info("KNOWLEDGE SYNC PIPELINE STARTED")
    logger.info("=" * 60)

    # STEP 1: Fetch articles
    logger.info("STEP 1/3: Fetching articles...")

    articles = fetch_articles(limit=30)

    # Include the YouTube guide required for the assistant demo.
    youtube_article = fetch_article_by_id(360051014713)

    # Avoid duplicates if the article already exists in the fetched list.
    existing_ids = {str(article["id"]) for article in articles}

    if str(youtube_article["id"]) not in existing_ids:
        articles.append(youtube_article)

    logger.info(
        "Fetched %d articles from Zendesk",
        len(articles)
    )

    # STEP 2: Convert and save Markdown
    logger.info("STEP 2/3: Converting articles to Markdown...")

    saved_count = save_articles(articles)

    logger.info(
        "Saved %d Markdown files",
        saved_count
    )

    if saved_count < 30:
        raise RuntimeError(
            f"Expected at least 30 Markdown files, "
            f"but saved only {saved_count}"
        )

    # STEP 3: Sync with Gemini
    logger.info("STEP 3/3: Synchronizing Gemini File Search...")

    sync_result = sync_articles()

    if sync_result["failed"] > 0:
        raise RuntimeError(
            f"Gemini sync failed for {sync_result['failed']} document(s)"
        )

    summary = {
        "status": "Succeeded",
        "articles_fetched": len(articles),
        "markdown_files_saved": saved_count,
        "added": sync_result["added"],
        "updated": sync_result["updated"],
        "skipped": sync_result["skipped"],
        "failed": sync_result["failed"],
    }

    publish_latest_run(summary)

    # Final summary
    elapsed_time = time.monotonic() - start_time

    logger.info("=" * 60)
    logger.info("PIPELINE SUMMARY")
    logger.info("=" * 60)

    logger.info("Articles fetched: %d", len(articles))
    logger.info("Markdown files saved: %d", saved_count)

    logger.info("Added: %d", sync_result["added"])
    logger.info("Updated: %d", sync_result["updated"])
    logger.info("Skipped: %d", sync_result["skipped"])
    logger.info("Failed: %d", sync_result["failed"])

    logger.info(
        "Execution time: %.2f seconds",
        elapsed_time
    )

    logger.info("PIPELINE COMPLETED SUCCESSFULLY")

    return sync_result


def main():
    try:
        run_pipeline()
        return 0

    except Exception:
        logger.exception("PIPELINE FAILED")

        try:
            publish_latest_run({
                "status": "Failed",
                "error": "Pipeline execution failed. See Azure execution logs.",
            })
        except Exception:
            logger.exception("Could not publish failure status")

        return 1


if __name__ == "__main__":
    sys.exit(main())