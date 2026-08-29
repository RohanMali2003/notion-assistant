"""Unit tests for Surface-Agnostic Visualization Service."""

from app.core.visualization_service import (
    VisualizationService,
    VisualizationSpec,
)


def test_visualization_unicode_progress():
    service = VisualizationService()
    spec = VisualizationSpec(
        chart_type="progress_bar",
        title="Weekly Goal",
        data={"current": 4, "total": 5, "label": "LeetCode Problems"},
    )
    result = service.render(spec, surface="unicode")
    assert isinstance(result, str)
    assert "*LeetCode Problems*" in result
    assert "[████████░░]" in result


def test_visualization_unicode_spending():
    service = VisualizationService()
    spec = VisualizationSpec(
        chart_type="spending_breakdown",
        title="Monthly Breakdown",
        data={"items": {"Food": 400.0, "Housing": 1200.0}},
    )
    result = service.render(spec, surface="unicode")
    assert isinstance(result, str)
    assert "*MONTHLY BREAKDOWN*" in result
    assert "• *Housing*: $1,200.00" in result


def test_visualization_image_rendering():
    service = VisualizationService()
    spec = VisualizationSpec(
        chart_type="donut",
        title="Monthly Expenses",
        data={"items": {"Food": 300, "Rent": 1000, "Books": 150}},
    )
    img_bytes = service.render(spec, surface="whatsapp")
    assert isinstance(img_bytes, bytes)
    assert len(img_bytes) > 0
    # Check PNG magic header bytes: \x89PNG\r\n\x1a\n
    assert img_bytes.startswith(b"\x89PNG\r\n\x1a\n")


def test_visualization_notion_blocks():
    service = VisualizationService()
    spec = VisualizationSpec(
        chart_type="sparkline",
        title="Trend",
        data={"values": [1, 5, 3, 8], "label": "Focus Hours"},
    )
    blocks = service.render(spec, surface="notion")
    assert isinstance(blocks, list)
    assert len(blocks) == 1
    assert blocks[0]["type"] == "callout"
