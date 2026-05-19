"""Data-export helpers for JSON and CSV."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import List, Sequence

from src.models.schemas import ParsedItem, ScrapeResult
from src.utils.errors import ExportError


def _make_json_safe(value: object) -> object:
    """Convert Pydantic models and other objects to plain JSON-serializable types."""
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, set):
        return list(value)
    return value


def export_json(
    results: Sequence[ScrapeResult],
    target: Path,
    indent: int = 2,
) -> Path:
    """Serialize a collection of ScrapeResult objects into a JSON file."""
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        serializable = [_make_json_safe(item) for item in results]
        with open(target, "w", encoding="utf-8") as fh:
            json.dump(serializable, fh, ensure_ascii=False, indent=indent, default=str)
    except (OSError, TypeError) as exc:
        raise ExportError(f"Failed to write JSON to {target}: {exc}") from exc
    return target


def export_csv(
    results: Sequence[ScrapeResult],
    target: Path,
    flatten_items: bool = True,
) -> Path:
    """Write scraped data to CSV.

    If *flatten_items* is True each ``ParsedItem`` becomes its own row
    so that one ScrapeResult can produce multiple CSV rows.
    """
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        all_items: List[ParsedItem] = []
        for result in results:
            if result.status == "error":
                all_items.append(
                    ParsedItem(
                        url=str(result.url),
                        title=f"ERROR: {result.error_message}",
                    )
                )
            else:
                all_items.extend(result.items)

        fieldnames = ["url", "title", "content"]
        with open(target, "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for item in all_items:
                writer.writerow(item.model_dump(include={"url", "title", "content"}))
    except OSError as exc:
        raise ExportError(f"Failed to write CSV to {target}: {exc}") from exc
    return target