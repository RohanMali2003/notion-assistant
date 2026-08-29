"""Unit tests for Rich Unicode Visuals."""

from app.core.visuals import (
    format_card_container,
    format_divider,
    metric_badge,
    progress_bar,
    sparkline,
)


def test_progress_bar_standard():
    bar = progress_bar(current=3, total=5, width=10)
    assert "[██████░░░░]" in bar
    assert "60%" in bar
    assert "(3/5)" in bar


def test_progress_bar_zero_total():
    bar = progress_bar(current=0, total=0, width=10)
    assert "[░░░░░░░░░░]" in bar
    assert "0%" in bar


def test_progress_bar_complete():
    bar = progress_bar(current=10, total=10, width=10)
    assert "[██████████]" in bar
    assert "100%" in bar


def test_sparkline_series():
    series = [10, 20, 50, 80, 100, 40]
    spark = sparkline(series)
    assert len(spark) == 6
    assert spark[-2] == "█"  # Maximum element has highest block


def test_sparkline_constant():
    series = [50, 50, 50]
    spark = sparkline(series)
    assert len(spark) == 3


def test_sparkline_empty():
    assert sparkline([]) == ""


def test_metric_badge():
    badge = metric_badge("Deep Work", "3/5", "🔥")
    assert badge == "🔥 *Deep Work*: 3/5"


def test_format_divider():
    div = format_divider("─", length=10)
    assert div == "──────────"


def test_format_card_container():
    card_text = format_card_container(
        title="Today's Focus",
        subtitle="Active priorities",
        sections=["• Finish CS HW", "• Review Notion Docs"],
        metrics=["🔥 *Deep Work*: 3/5"],
        footer="Ocean Assistant",
    )
    assert "*TODAY'S FOCUS*" in card_text
    assert "_Active priorities_" in card_text
    assert "• Finish CS HW" in card_text
    assert "_Ocean Assistant_" in card_text
