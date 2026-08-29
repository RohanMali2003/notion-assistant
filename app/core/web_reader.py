"""Centralized Web Reader & Link Ingestion Utilities for Ocean.

Provides robust, unified helpers for:
- URL extraction and dominant URL message detection
- Resilient HTTP link verification (HEAD with GET fallback)
- Resource type classification (Video, Paper, Article, Docs)
- Web content & academic paper (ArXiv) metadata extraction
"""

import html
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple
import httpx

from app.schemas import ResourceTypeLiteral

logger = logging.getLogger("notion-assistant.core.web_reader")

URL_REGEX = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


def extract_urls(text: str) -> List[str]:
    """Extract all HTTP/HTTPS URLs from a given text string."""
    if not text:
        return []
    matches = URL_REGEX.findall(text)
    cleaned_urls = []
    for m in matches:
        clean = m.rstrip(".,;!?)>]\'\"")
        if clean and clean not in cleaned_urls:
            cleaned_urls.append(clean)
    return cleaned_urls


def is_url_dominant_message(text: str) -> bool:
    """Return True if message contains a URL and minimal surrounding text."""
    urls = extract_urls(text)
    if not urls:
        return False
    stripped = text
    for u in urls:
        stripped = stripped.replace(u, "")
    words = stripped.strip().split()
    return len(words) <= 8


def infer_resource_type(url: str, title: str = "") -> ResourceTypeLiteral:
    """Infer resource type (Article/Video/Docs/Paper) from URL and title."""
    url_lower = url.lower()
    title_lower = title.lower()

    # Video detection
    video_domains = ["youtube.com", "youtu.be", "vimeo.com", "twitch.tv", "loom.com", "coursera.org", "udemy.com"]
    if any(vd in url_lower for vd in video_domains) or "video" in title_lower or "lecture" in title_lower:
        return "Video"

    # Paper detection
    paper_indicators = ["arxiv.org", "doi.org", "ieee.org", "acm.org", "semanticscholar.org", "nature.com", "biorxiv.org", "openreview.net"]
    if any(pi in url_lower for pi in paper_indicators) or url_lower.endswith(".pdf") or "paper" in title_lower or "thesis" in title_lower:
        return "Paper"

    # Docs detection
    docs_indicators = [
        "docs.", "documentation", "readthedocs.io", "manual",
        "developer.mozilla.org", "rust-lang.org/book", "devdocs.io",
        "/docs/", "/documentation/", "/manual/", "/tutorial/", "tutorial", "guide", "handbook", "reference",
        "developer.", "spec."
    ]
    if any(di in url_lower for di in docs_indicators) or "documentation" in title_lower or "official guide" in title_lower or "tutorial" in title_lower or "guide" in title_lower or "manual" in title_lower:
        return "Docs"

    return "Article"


def verify_link_liveness(url: str, timeout: float = 6.0) -> Tuple[bool, Optional[int], Optional[str]]:
    """Perform a live HEAD request (or GET fallback if HEAD is blocked) to verify link liveness.

    Returns (is_valid, status_code, error_message).
    Only 2xx and 3xx statuses are treated as valid.
    """
    if not url or not url.startswith(("http://", "https://")):
        logger.warning("Dropped invalid URL format: %s", url)
        return False, None, "Invalid URL scheme"

    headers = {"User-Agent": DEFAULT_USER_AGENT}

    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
            try:
                head_resp = client.head(url)
                status = head_resp.status_code
                if 200 <= status < 400:
                    return True, status, None
                # If HEAD is blocked or method not allowed (400, 403, 405), fallback to GET
                if status in (400, 403, 405):
                    get_resp = client.get(url)
                    status = get_resp.status_code
                    if 200 <= status < 400:
                        return True, status, None
                    logger.warning("Dropped link %s: GET returned status %s", url, status)
                    return False, status, f"HTTP {status}"
                else:
                    logger.warning("Dropped link %s: HEAD returned status %s", url, status)
                    return False, status, f"HTTP {status}"
            except (httpx.RequestError, httpx.HTTPStatusError) as req_err:
                # Attempt GET fallback on connection/request error with HEAD
                try:
                    get_resp = client.get(url)
                    status = get_resp.status_code
                    if 200 <= status < 400:
                        return True, status, None
                    logger.warning("Dropped link %s: GET fallback returned status %s", url, status)
                    return False, status, f"HTTP {status}"
                except Exception as get_err:
                    logger.warning("Dropped link %s: Unreachable (%s)", url, get_err)
                    return False, None, str(get_err)
    except Exception as exc:
        logger.warning("Dropped link %s: Exception during check (%s)", url, exc)
        return False, None, str(exc)


def fetch_url_content(url: str, timeout: float = 10.0) -> Dict[str, Any]:
    """Fetch metadata and main body text from an external URL."""
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    # 1. Specialized ArXiv Handler
    if "arxiv.org" in url.lower():
        arxiv_match = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]+\.[0-9]+)", url, re.IGNORECASE)
        if arxiv_match:
            arxiv_id = arxiv_match.group(1)
            abs_url = f"https://arxiv.org/abs/{arxiv_id}"
            try:
                with httpx.Client(timeout=timeout, follow_redirects=True) as client:
                    resp = client.get(abs_url, headers=headers)
                    if resp.status_code == 200:
                        content = resp.text
                        # Title
                        title_m = re.search(r'<h1 class="title mathjax"><span class="descriptor">Title:</span>(.*?)</h1>', content, re.DOTALL | re.IGNORECASE)
                        title = html.unescape(title_m.group(1).strip()) if title_m else f"ArXiv Paper {arxiv_id}"
                        # Abstract
                        abs_m = re.search(r'<blockquote class="abstract mathjax"><span class="descriptor">Abstract:</span>(.*?)</blockquote>', content, re.DOTALL | re.IGNORECASE)
                        abstract = html.unescape(abs_m.group(1).strip()) if abs_m else ""
                        # Authors
                        authors_m = re.search(r'<div class="authors"><span class="descriptor">Authors:</span>(.*?)</div>', content, re.DOTALL | re.IGNORECASE)
                        authors_raw = re.sub(r'<[^>]+>', '', authors_m.group(1)).strip() if authors_m else ""

                        return {
                            "url": url,
                            "canonical_url": abs_url,
                            "title": title,
                            "authors": authors_raw,
                            "raw_text": f"Paper Title: {title}\nAuthors: {authors_raw}\nAbstract:\n{abstract}",
                            "inferred_format": "Paper",
                            "source": "ArXiv",
                        }
            except Exception as arxiv_err:
                logger.warning("ArXiv fetch failed for %s: %s", url, arxiv_err)

    # 2. General Web Handler
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            resp = client.get(url, headers=headers)
            if resp.status_code != 200:
                return {
                    "url": url,
                    "canonical_url": url,
                    "title": f"Resource from {url}",
                    "raw_text": f"Could not fetch full content (HTTP {resp.status_code})",
                    "inferred_format": infer_resource_type(url),
                    "source": "Web",
                }

            content = resp.text

            # Extract title: <title>...</title>
            title_m = re.search(r"<title[^>]*>(.*?)</title>", content, re.DOTALL | re.IGNORECASE)
            title = html.unescape(title_m.group(1).strip()) if title_m else url

            # Strip scripts, styles, nav, footer
            clean_html = re.sub(r"<(script|style|nav|footer|header|aside)[^>]*>.*?</\1>", " ", content, flags=re.DOTALL | re.IGNORECASE)
            clean_text = re.sub(r"<[^>]+>", " ", clean_html)
            clean_text = html.unescape(clean_text)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            return {
                "url": url,
                "canonical_url": str(resp.url),
                "title": title[:200],
                "raw_text": clean_text[:8000],
                "inferred_format": infer_resource_type(url, title),
                "source": "Web",
            }
    except Exception as exc:
        logger.warning("Web fetch failed for %s: %s", url, exc)
        return {
            "url": url,
            "canonical_url": url,
            "title": f"Resource ({url})",
            "raw_text": f"Encountered network error during fetch: {exc}",
            "inferred_format": infer_resource_type(url),
            "source": "Web",
        }
