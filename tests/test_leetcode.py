"""Tests for LeetCode Solution Review Service."""

import pytest
from unittest.mock import MagicMock, patch

from app.leetcode_service import analyze_leetcode_solution, fetch_github_leetcode_solution


@patch("app.leetcode_service.generate_text")
def test_analyze_leetcode_solution(mock_generate):
    mock_generate.return_value = "Pattern: Two Pointers\nTime: O(N)\nSpace: O(1)"

    mock_notion = MagicMock()
    mock_notion.client = MagicMock()

    review = analyze_leetcode_solution(
        problem_title="Two Sum II",
        solution_code="def twoSum(nums, target): pass",
        notion_client=mock_notion,
    )

    assert "LeetCode Review: Two Sum II" in review
    assert "Pattern: Two Pointers" in review
