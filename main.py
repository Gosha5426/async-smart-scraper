"""Entry point — demonstrates a minimal scraping run."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import config
from src.core.browser import launch_browser, shutdown
from src.engine.scraper import ScraperEngine
from src.utils.export import export_json, export_csv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


async def main() -> None:
    browser = await launch_browser()
    try:
        engine = ScraperEngine(browser)
        urls = [
            "https://example.com",
            "https://httpbin.org/html",
        ]
        results = await engine.run(urls)

        for res in results:
            status_icon = "✓" if res.status == "ok" else "✗"
            print(f"{status_icon} {res.url} — {res.status}")

        export_json(results, config.OUTPUT_DIR / "scrape.json")
        export_csv(results, config.OUTPUT_DIR / "scrape.csv")
        print(f"Output written to {config.OUTPUT_DIR.resolve()}")
    finally:
        await shutdown()


if __name__ == "__main__":
    asyncio.run(main())