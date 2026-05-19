"""Domain-specific exceptions for the scraper."""

from __future__ import annotations


class ScraperError(Exception):
    """Base exception for all scraper-related failures."""


class BrowserLaunchError(ScraperError):
    """Raised when the browser process cannot be started."""


class NavigationError(ScraperError):
    """Raised after the page fails to load within the configured timeout."""


class ParseError(ScraperError):
    """Raised when DOM extraction logic encounters an unexpected structure."""


class ExportError(ScraperError):
    """Raised when writing results to disk fails."""