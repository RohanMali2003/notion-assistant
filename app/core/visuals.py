"""Rich Unicode Visual Formatting and Micro-Visualizations for Ocean.

Provides zero-latency, monospace-friendly progress bars, sparklines,
metric badges, and structured box-drawing containers.
"""

from typing import Iterable, List, Optional, Union


def progress_bar(
    current: Union[int, float],
    total: Union[int, float],
    width: int = 10,
    filled_char: str = "█",
    empty_char: str = "░",
    show_percent: bool = True,
    show_counts: bool = True,
) -> str:
    """Renders a clean Unicode progress bar.

    Example:
        progress_bar(3, 5, width=10) -> "[██████░░░░] 60% (3/5)"
    """
    if total <= 0:
        ratio = 0.0
    else:
        ratio = max(0.0, min(1.0, float(current) / float(total)))

    filled_len = int(round(ratio * width))
    empty_len = width - filled_len

    bar = f"[{filled_char * filled_len}{empty_char * empty_len}]"
    parts = [bar]

    if show_percent:
        percent_str = f"{int(round(ratio * 100))}%"
        parts.append(percent_str)

    if show_counts:
        # If integer counts, display cleanly without decimals
        c_str = f"{int(current)}" if isinstance(current, int) or current.is_integer() else f"{current:.1f}"
        t_str = f"{int(total)}" if isinstance(total, int) or total.is_integer() else f"{total:.1f}"
        parts.append(f"({c_str}/{t_str})")

    return " ".join(parts)


def sparkline(values: Iterable[Union[int, float]]) -> str:
    """Renders an inline Unicode sparkline chart from numeric series.

    Example:
        sparkline([10, 20, 50, 80, 100, 40]) -> " ▂▄▆█▃"
    """
    val_list = list(values)
    if not val_list:
        return ""

    bars = [" ", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
    min_val = min(val_list)
    max_val = max(val_list)

    if max_val == min_val:
        return bars[len(bars) // 2] * len(val_list)

    val_range = max_val - min_val
    result = []
    for v in val_list:
        # Normalize to 0..7 index
        idx = int(round(((v - min_val) / val_range) * (len(bars) - 1)))
        idx = max(0, min(len(bars) - 1, idx))
        result.append(bars[idx])

    return "".join(result)


def metric_badge(label: str, value: str, icon: Optional[str] = None) -> str:
    """Renders a standardized metric badge.

    Example:
        metric_badge("Deep Work", "3/5", "🔥") -> "🔥 Deep Work: 3/5"
    """
    prefix = f"{icon} " if icon else ""
    return f"{prefix}*{label}*: {value}"


def format_divider(char: str = "─", length: int = 24) -> str:
    """Renders a sleek horizontal separator."""
    return char * length


def format_card_container(
    title: str,
    subtitle: Optional[str] = None,
    sections: Optional[List[str]] = None,
    metrics: Optional[List[str]] = None,
    footer: Optional[str] = None,
) -> str:
    """Assembles a structured text card layout with consistent spacing and dividers."""
    lines: List[str] = []

    # Header
    lines.append(f"*{title.upper()}*")
    if subtitle:
        lines.append(f"_{subtitle}_")

    lines.append(format_divider())

    # Metrics (if any)
    if metrics:
        for m in metrics:
            lines.append(m)
        lines.append("")

    # Sections
    if sections:
        for s in sections:
            lines.append(s)

    # Footer
    if footer:
        lines.append(format_divider())
        lines.append(f"_{footer}_")

    return "\n".join(lines).strip()
