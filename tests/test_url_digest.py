"""Tests for 1-Tap URL Ingestion and Web Reader."""

import pytest
from unittest.mock import MagicMock, patch

from app.core.web_reader import extract_urls, is_url_dominant_message, infer_resource_type
from app.url_digest_service import execute_url_digest_pipeline


def test_url_extraction():
    text = "Check out this paper: https://arxiv.org/abs/2301.00001 it's great"
    urls = extract_urls(text)
    assert len(urls) == 1
    assert urls[0] == "https://arxiv.org/abs/2301.00001"
    assert is_url_dominant_message(text) is True


def test_infer_resource_type():
    assert infer_resource_type("https://youtube.com/watch?v=123") == "Video"
    assert infer_resource_type("https://arxiv.org/abs/2301.00001") == "Paper"
    assert infer_resource_type("https://docs.python.org/3/") == "Docs"
    assert infer_resource_type("https://blog.bytebytego.com/p/ep1") == "Article"


@patch("app.url_digest_service.fetch_url_content")
@patch("app.url_digest_service.generate_text")
def test_execute_url_digest_pipeline(mock_generate, mock_fetch):
    mock_fetch.return_value = {
        "url": "https://example.com/article",
        "canonical_url": "https://example.com/article",
        "title": "Scaling Distributed Databases",
        "raw_text": "Article body discussing Raft and Paxos...",
        "source": "Web",
    }
    mock_generate.return_value = "Key Takeaway: Raft is simpler than Multi-Paxos."

    mock_notion = MagicMock()
    mock_notion.client = MagicMock()

    res = execute_url_digest_pipeline(
        url="https://example.com/article",
        notion_client=mock_notion,
    )

    assert res["status"] == "success"
    assert res["title"] == "Scaling Distributed Databases"
    assert "Raft is simpler" in res["summary"]
