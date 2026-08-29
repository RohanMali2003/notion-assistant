"""Unit tests for WhatsApp interactive methods and card sending."""

from unittest.mock import MagicMock, patch
import pytest
from app.core.cards import Card, CardAction, CardSection
from app.whatsapp_client import WhatsAppAssistantClient


@pytest.fixture
def mock_post():
    with patch("httpx.Client.post") as mock:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "messaging_product": "whatsapp",
            "messages": [{"id": "wamid.mock_interactive_id"}],
        }
        mock.return_value = mock_response
        yield mock


def test_send_interactive_buttons(mock_post):
    client = WhatsAppAssistantClient(token="mock_token", phone_number_id="12345")
    resp = client.send_interactive_buttons(
        to="+1234567890",
        body_text="Choose an action:",
        buttons=[
            {"id": "btn_start", "title": "Start Deep Work"},
            {"id": "btn_delay", "title": "Delay"},
        ],
        header_text="Today Focus",
        footer_text="Ocean Assistant",
    )
    assert resp["messages"][0]["id"] == "wamid.mock_interactive_id"
    mock_post.assert_called_once()
    called_payload = mock_post.call_args[1]["json"]
    assert called_payload["type"] == "interactive"
    assert called_payload["interactive"]["type"] == "button"
    assert len(called_payload["interactive"]["action"]["buttons"]) == 2


def test_send_interactive_list(mock_post):
    client = WhatsAppAssistantClient(token="mock_token", phone_number_id="12345")
    resp = client.send_interactive_list(
        to="+1234567890",
        body_text="Select a category:",
        button_label="Categories",
        sections=[
            {
                "title": "Projects",
                "rows": [{"id": "proj_1", "title": "Ocean Notion"}],
            }
        ],
    )
    assert resp["messages"][0]["id"] == "wamid.mock_interactive_id"
    called_payload = mock_post.call_args[1]["json"]
    assert called_payload["interactive"]["type"] == "list"


def test_send_card(mock_post):
    client = WhatsAppAssistantClient(token="mock_token", phone_number_id="12345")
    card = Card(
        header="Opportunity",
        subtitle="Prof. Berger",
        sections=[CardSection(title="Action", content="Draft email")],
        actions=[CardAction(id="btn_email", label="Email", is_primary=True)],
    )
    resp = client.send_card(to="+1234567890", card=card)
    assert resp["messages"][0]["id"] == "wamid.mock_interactive_id"
