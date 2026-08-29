"""Unit tests for Composable Cards & Action Model."""

from app.core.cards import Card, CardAction, CardSection


def test_card_action_to_whatsapp_button():
    action = CardAction(id="btn_done", label="Mark Done", is_primary=True)
    wa_btn = action.to_whatsapp_reply_button()
    assert wa_btn == {"id": "btn_done", "title": "Mark Done"}


def test_card_action_to_whatsapp_list_row():
    action = CardAction(id="row_1", label="Project Alpha")
    wa_row = action.to_whatsapp_list_row(description="High priority engineering")
    assert wa_row["id"] == "row_1"
    assert wa_row["title"] == "Project Alpha"
    assert wa_row["description"] == "High priority engineering"


def test_card_render_text():
    card = Card(
        header="Today's Mission",
        subtitle="Strategic Objective",
        confidence=0.95,
        sections=[
            CardSection(title="Lead Domino", content="Secure meeting with Prof. Berger", badge="🎯")
        ],
        metrics=["🔥 Deep Work: 2/4"],
        actions=[
            CardAction(id="btn_email", label="Email Draft", is_primary=True),
            CardAction(id="btn_more", label="More..."),
        ],
        footer="Ocean Executive",
    )
    rendered = card.render_text()
    assert "*TODAY'S MISSION*" in rendered
    assert "Secure meeting with Prof. Berger" in rendered
    assert "_Ocean Executive_" in rendered


def test_card_get_whatsapp_buttons_sorting():
    card = Card(
        header="Actions",
        actions=[
            CardAction(id="btn_secondary_1", label="Delay", is_primary=False),
            CardAction(id="btn_primary", label="Start", is_primary=True),
            CardAction(id="btn_secondary_2", label="Dismiss", is_primary=False),
            CardAction(id="btn_ignored", label="Ignored", is_primary=False),
        ],
    )
    buttons = card.get_whatsapp_buttons(max_buttons=3)
    assert len(buttons) == 3
    assert buttons[0]["id"] == "btn_primary"
    assert buttons[0]["title"] == "Start"


def test_card_get_whatsapp_list_sections():
    card = Card(
        header="Select Category",
        actions=[
            CardAction(id="cat_1", label="Research"),
            CardAction(id="cat_2", label="Engineering"),
        ],
    )
    sections = card.get_whatsapp_list_sections()
    assert len(sections) == 1
    assert sections[0]["title"] == "Select Category"
    assert len(sections[0]["rows"]) == 2
