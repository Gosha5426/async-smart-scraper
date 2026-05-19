"""Async scraping engine — orchestrates pages, contexts, and data extraction."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import Callable, Coroutine, List, Optional, Sequence

from playwright.async_api import Browser, BrowserContext, Page

import config
from src.core.browser import create_context
from src.models.schemas import ParsedItem, ScrapeResult
from src.utils.errors import NavigationError, ParseError

logger = logging.getLogger(__name__)

ParseFn = Callable[[Page], Coroutine[None, None, List[ParsedItem]]]


class ScraperEngine:
    """High-level async scraper that handles concurrency and error resilience."""

    def __init__(self, browser: Browser, max_concurrency: int = config.MAX_CONCURRENT_PAGES) -> None:
        self._browser: Browser = browser
        self._semaphore: asyncio.Semaphore = asyncio.Semaphore(max_concurrency)

    async def run(
        self,
        urls: Sequence[str],
        parse_fn: Optional[ParseFn] = None,
    ) -> List[ScrapeResult]:
        """Process *urls* concurrently, applying *parse_fn* to each page.

        If no *parse_fn* is supplied the engine falls back to
        :meth:`_extract_default`.
        """
        _parser: ParseFn = parse_fn or self._extract_default
        tasks = [self._scrape_one(url, _parser) for url in urls]
        return await asyncio.gather(*tasks)

    async def _scrape_one(self, url: str, parse_fn: ParseFn) -> ScrapeResult:
        """Visit a single URL with retries and return a structured result.

        Failures are captured inside the returned :class:`ScrapeResult` so
        that one broken page never stops the entire batch.
        """
        last_error: Optional[str] = None

        for attempt in range(1, config.MAX_RETRIES + 1):
            context: Optional[BrowserContext] = None
            page: Optional[Page] = None
            try:
                context = await create_context(self._browser)
                page = await context.new_page()
                page.set_default_navigation_timeout(config.NAVIGATION_TIMEOUT)
                page.set_default_timeout(config.PAGE_LOAD_TIMEOUT)

                async with self._semaphore:
                    resp = await page.goto(url, wait_until="domcontentloaded")
                    if resp is not None and resp.status >= 400:
                        raise NavigationError(
                            f"HTTP {resp.status} for {url}"
                        )
                    items: List[ParsedItem] = await parse_fn(page)

                return ScrapeResult(
                    url=url,  # type: ignore[arg-type]
                    status="ok",
                    items=items,
                    timestamp_iso=datetime.now(timezone.utc).isoformat(),
                )

            except Exception as exc:
                last_error = f"[attempt {attempt}] {type(exc).__name__}: {exc}"
                logger.warning("Scrape error for %s — %s", url, last_error)
                if attempt < config.MAX_RETRIES:
                    await asyncio.sleep(config.RETRY_DELAY)
            finally:
                if page is not None:
                    await page.close()
                if context is not None:
                    await context.close()

        return ScrapeResult(
            url=url,  # type: ignore[arg-type]
            status="error",
            error_message=last_error,
            timestamp_iso=datetime.now(timezone.utc).isoformat(),
        )

    @staticmethod
    async def _extract_default(page: Page) -> List[ParsedItem]:
        """Default extraction logic: title + visible text."""
        try:
            title: Optional[str] = await page.title()
            content: Optional[str] = await page.inner_text("body")
        except Exception as exc:
            raise ParseError(f"Default extraction failed: {exc}") from exc
        return [
            ParsedItem(
                url=page.url,  # type: ignore[arg-type]
                title=title,
                content=content,
            )
        ]