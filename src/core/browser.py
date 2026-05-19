"""Playwright browser lifecycle helpers."""

from __future__ import annotations

import random
from typing import Optional

from playwright.async_api import async_playwright, Browser, BrowserContext
from playwright.async_api._generated import Playwright

import config


_playwright_instance: Optional[Playwright] = None


async def _get_playwright() -> Playwright:
    """Return a singleton Playwright instance, reusing across the process."""
    global _playwright_instance
    if _playwright_instance is None:
        pw = await async_playwright().start()
        _playwright_instance = pw
    return _playwright_instance


async def launch_browser() -> Browser:
    """Launch a browser instance using the project configuration."""
    pw: Playwright = await _get_playwright()
    browser_launcher = getattr(pw, config.BROWSER_TYPE)
    return await browser_launcher.launch(
        headless=config.HEADLESS,
        proxy=config.PROXY,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-setuid-sandbox",
        ],
    )


async def create_context(browser: Browser) -> BrowserContext:
    """Create a fresh browser context with stealth settings and a random User-Agent."""
    user_agent: str = random.choice(config.USER_AGENTS)
    context = await browser.new_context(
        user_agent=user_agent,
        viewport={"width": config.VIEWPORT_WIDTH, "height": config.VIEWPORT_HEIGHT},
    )
    await context.add_init_script(
        """
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
        """
    )
    return context


async def shutdown() -> None:
    """Gracefully stop the Playwright instance."""
    global _playwright_instance
    if _playwright_instance is not None:
        await _playwright_instance.stop()
        _playwright_instance = None