"""Surface-Agnostic Visualization Service for Ocean.

Supports:
- "unicode": Zero-latency inline sparklines, progress bars, and monospace text for WhatsApp/Telegram.
- "whatsapp" / "image": High-resolution dark-mode Matplotlib PNG byte generation for milestone reviews.
- "notion": Notion-compatible block and callout structures.
"""

from dataclasses import dataclass, field
import io
import logging
from typing import Any, Dict, List, Optional, Union

from app.core.visuals import metric_badge, progress_bar, sparkline

logger = logging.getLogger("ocean.visualization_service")


@dataclass
class VisualizationSpec:
    """Surface-agnostic specification of a data visualization."""

    chart_type: str  # "donut", "bar", "velocity_line", "mastery", "sparkline", "progress_bar"
    title: str
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class VisualizationService:
    """Unified rendering engine dispatching to targeted surfaces."""

    def render(
        self,
        spec: VisualizationSpec,
        surface: str = "unicode",
    ) -> Union[str, bytes, List[Dict[str, Any]]]:
        """Render a visualization spec for the specified target surface."""
        norm_surface = surface.lower().strip()
        if norm_surface == "unicode":
            return self._render_unicode(spec)
        elif norm_surface in ("whatsapp", "image", "pdf", "png"):
            return self._render_image(spec)
        elif norm_surface == "notion":
            return self._render_notion(spec)
        else:
            return self._render_unicode(spec)

    # -------------------------------------------------------------------------
    # Surface 1: Rich Zero-Latency Unicode Text
    # -------------------------------------------------------------------------

    def _render_unicode(self, spec: VisualizationSpec) -> str:
        data = spec.data
        if spec.chart_type == "progress_bar":
            curr = data.get("current", 0)
            tot = data.get("total", 100)
            label = data.get("label", spec.title)
            bar = progress_bar(curr, tot)
            return f"*{label}*\n{bar}"

        elif spec.chart_type == "sparkline":
            vals = data.get("values", [])
            label = data.get("label", spec.title)
            spark = sparkline(vals)
            return f"*{label}*: {spark}"

        elif spec.chart_type in ("donut", "spending_breakdown", "bar"):
            # Render category breakdown as inline progress bars
            items = data.get("items", {})
            total = sum(items.values()) if items else 1.0
            lines = [f"*{spec.title.upper()}*"]
            for cat, val in items.items():
                pct = int(round((val / total) * 100)) if total > 0 else 0
                lines.append(f"• *{cat}*: ${val:,.2f} ({pct}%)")
            return "\n".join(lines)

        elif spec.chart_type == "velocity_line":
            score = data.get("velocity_score", 85)
            completed = data.get("completed_tasks", 10)
            total = data.get("total_tasks", 12)
            lines = [
                f"⚡ *{spec.title.upper()}*",
                f"Score: *{score}/100*",
                f"Tasks: {progress_bar(completed, total)}",
            ]
            return "\n".join(lines)

        return f"*{spec.title}*"

    # -------------------------------------------------------------------------
    # Surface 2: High-Resolution Dark Mode Matplotlib Image (Milestone Reviews)
    # -------------------------------------------------------------------------

    def _render_image(self, spec: VisualizationSpec) -> bytes:
        """Render dark-mode PNG image bytes using Matplotlib or pure-Python fallback."""
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            plt.style.use("dark_background")
            fig, ax = plt.subplots(figsize=(6, 4.5), dpi=200)

            # Apply custom theme colors
            fig.patch.set_facecolor("#111827")
            ax.set_facecolor("#111827")

            data = spec.data

            if spec.chart_type in ("donut", "spending_breakdown"):
                items = data.get("items", {})
                labels = list(items.keys()) or ["Empty"]
                values = list(items.values()) or [1.0]
                colors = ["#6366F1", "#EC4899", "#10B981", "#F59E0B", "#8B5CF6", "#3B82F6"]

                wedges, texts, autotexts = ax.pie(
                    values,
                    labels=labels,
                    autopct="%1.0f%%",
                    pctdistance=0.75,
                    colors=colors[: len(labels)],
                    wedgeprops=dict(width=0.4, edgecolor="#111827", linewidth=2),
                )
                for t in texts + autotexts:
                    t.set_color("#F9FAFB")
                    t.set_fontsize(9)
                ax.set_title(spec.title, color="#F9FAFB", fontsize=12, pad=15)

            elif spec.chart_type == "bar":
                labels = data.get("labels", [])
                values = data.get("values", [])
                ax.bar(labels, values, color="#6366F1", edgecolor="#4F46E5", width=0.5)
                ax.set_title(spec.title, color="#F9FAFB", fontsize=12, pad=15)
                ax.tick_params(colors="#9CA3AF")
                ax.grid(axis="y", linestyle="--", alpha=0.2, color="#9CA3AF")

            elif spec.chart_type == "velocity_line":
                days = data.get("days", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
                vals = data.get("values", [1, 2, 4, 3, 5, 4, 6])
                ax.plot(days, vals, marker="o", color="#10B981", linewidth=2.5, markersize=6)
                ax.fill_between(days, vals, color="#10B981", alpha=0.15)
                ax.set_title(spec.title, color="#F9FAFB", fontsize=12, pad=15)
                ax.tick_params(colors="#9CA3AF")
                ax.grid(True, linestyle="--", alpha=0.2, color="#9CA3AF")

            plt.tight_layout()
            buf = io.BytesIO()
            plt.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
            plt.close(fig)
            buf.seek(0)
            return buf.getvalue()

        except Exception as exc:
            logger.warning("Matplotlib render failed (%s). Falling back to pure-Python PNG.", exc)
            return self._generate_fallback_png(title=spec.title)

    def _generate_fallback_png(self, width: int = 400, height: int = 200, title: str = "Ocean Chart") -> bytes:
        """Generates a valid PNG byte stream in pure Python without external dependencies."""
        import struct
        import zlib

        raw_data = bytearray()
        for y in range(height):
            raw_data.append(0)  # Filter type None
            for x in range(width):
                if y < 30 or x in (0, width - 1) or y in (0, height - 1):
                    raw_data.extend((31, 41, 55))  # #1F2937 border
                else:
                    raw_data.extend((17, 24, 39))  # #111827 background

        compressed = zlib.compress(raw_data)

        def png_chunk(chunk_type: bytes, chunk_data: bytes) -> bytes:
            crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
            return struct.pack(">I", len(chunk_data)) + chunk_type + chunk_data + struct.pack(">I", crc)

        header = b"\x89PNG\r\n\x1a\n"
        ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
        idat = compressed

        return header + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", idat) + png_chunk(b"IEND", b"")

    # -------------------------------------------------------------------------
    # Surface 3: Notion Block Structures
    # -------------------------------------------------------------------------

    def _render_notion(self, spec: VisualizationSpec) -> List[Dict[str, Any]]:
        text_repr = self._render_unicode(spec)
        return [
            {
                "object": "block",
                "type": "callout",
                "callout": {
                    "rich_text": [{"type": "text", "text": {"content": text_repr}}],
                    "icon": {"emoji": "📊"},
                },
            }
        ]


# Global singleton instance
visualization_service = VisualizationService()
