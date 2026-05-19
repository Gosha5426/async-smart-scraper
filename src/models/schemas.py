"""Pydantic models for scraped data validation."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, HttpUrl, field_validator


class ParsedItem(BaseModel):
    """Generic item extracted from a target page."""

    url: HttpUrl
    title: Optional[str] = None
    content: Optional[str] = None
    meta: Dict[str, Any] = Field(default_factory=dict)
    extractions: Dict[str, List[str]] = Field(default_factory=dict)

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: Optional[str]) -> Optional[str]:
        if isinstance(v, str):
            return v.strip() or None
        return v

    @field_validator("content", mode="before")
    @classmethod
    def strip_content(cls, v: Optional[str]) -> Optional[str]:
        if isinstance(v, str):
            return v.strip() or None
        return v


class ScrapeResult(BaseModel):
    """Wrapper returned after processing a single URL."""

    url: HttpUrl
    status: str
    items: List[ParsedItem] = Field(default_factory=list)
    error_message: Optional[str] = None
    timestamp_iso: Optional[str] = None