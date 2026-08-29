"""Composable Conversation Card Specification and Renderers.

Encapsulates structured assistant cards, action verbs, confidence metrics,
and serializes seamlessly into WhatsApp Interactive Buttons/Lists,
Telegram inline buttons, and rich Unicode text.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from app.core.visuals import format_card_container, format_divider


@dataclass
class CardAction:
    """Represents a discrete, high-leverage action button."""

    id: str
    label: str
    is_primary: bool = False
    action_verb: str = ""
    payload: Dict[str, Any] = field(default_factory=dict)

    def to_whatsapp_reply_button(self) -> Dict[str, str]:
        """Convert to WhatsApp Cloud API quick-reply button dict."""
        return {
            "id": self.id[:256],
            "title": self.label[:20],  # WhatsApp button title character limit
        }

    def to_whatsapp_list_row(self, description: Optional[str] = None) -> Dict[str, str]:
        """Convert to WhatsApp Cloud API list row dict."""
        row: Dict[str, str] = {
            "id": self.id[:200],
            "title": self.label[:24],
        }
        if description:
            row["description"] = description[:72]
        return row


@dataclass
class CardSection:
    """Represents a discrete visual section inside a card."""

    title: Optional[str] = None
    content: str = ""
    badge: Optional[str] = None

    def render_text(self) -> str:
        """Render section to formatted text."""
        parts = []
        if self.title:
            prefix = f"{self.badge} " if self.badge else ""
            parts.append(f"{prefix}*{self.title}*")
        if self.content:
            parts.append(self.content)
        return "\n".join(parts)


@dataclass
class Card:
    """Unified composable card model."""

    header: str
    subtitle: Optional[str] = None
    sections: List[CardSection] = field(default_factory=list)
    metrics: List[str] = field(default_factory=list)
    confidence: Optional[float] = None
    actions: List[CardAction] = field(default_factory=list)
    footer: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def render_text(self) -> str:
        """Render card to clean Markdown / WhatsApp text format."""
        section_texts = [s.render_text() for s in self.sections if s.render_text()]
        
        # If confidence is set, prepend a subtle indicator
        formatted_metrics = list(self.metrics)
        if self.confidence is not None:
            conf_pct = int(round(self.confidence * 100))
            if conf_pct < 80:
                formatted_metrics.insert(0, f"🎯 _Confidence: {conf_pct}%_")

        return format_card_container(
            title=self.header,
            subtitle=self.subtitle,
            sections=section_texts,
            metrics=formatted_metrics,
            footer=self.footer,
        )

    def get_whatsapp_buttons(self, max_buttons: int = 3) -> List[Dict[str, str]]:
        """Extract up to max_buttons (default 3) for WhatsApp quick reply buttons.
        
        Ensures the primary action appears first.
        """
        if not self.actions:
            return []

        # Sort so primary actions come first
        sorted_actions = sorted(self.actions, key=lambda a: not a.is_primary)
        return [a.to_whatsapp_reply_button() for a in sorted_actions[:max_buttons]]

    def get_whatsapp_list_sections(self) -> List[Dict[str, Any]]:
        """Serialize actions into sectioned list picker rows for WhatsApp."""
        if not self.actions:
            return []

        rows = [a.to_whatsapp_list_row() for a in self.actions[:10]]
        return [
            {
                "title": self.header[:24],
                "rows": rows,
            }
        ]
