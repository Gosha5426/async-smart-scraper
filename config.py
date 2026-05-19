"""Centralized configuration for Async Smart Scraper."""

from __future__ import annotations

from pathlib import Path
from typing import List

BASE_DIR: Path = Path(__file__).resolve().parent
OUTPUT_DIR: Path = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

HEADLESS: bool = True
BROWSER_TYPE: str = "chromium"
VIEWPORT_WIDTH: int = 1920
VIEWPORT_HEIGHT: int = 1080
USER_AGENTS: List[str] = [
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
]

NAVIGATION_TIMEOUT: int = 30000
PAGE_LOAD_TIMEOUT: int = 45000
REQUEST_TIMEOUT: int = 15000
RETRY_DELAY: float = 2.0
MAX_RETRIES: int = 3

MAX_CONCURRENT_PAGES: int = 4

PROXY: dict[str, str] | None = None
