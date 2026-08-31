import logging
import os
import re
from typing import Any, Dict, Optional
import httpx

logger = logging.getLogger(__name__)


class WhatsAppAssistantClient:
    """Thin wrapper around WhatsApp Cloud API HTTP endpoints."""

    def __init__(
        self,
        token: Optional[str] = None,
        phone_number_id: Optional[str] = None,
        api_url: Optional[str] = None,
    ):
        from app.config import settings

        if token is not None:
            raw_token = token
        else:
            raw_token = os.getenv("WHATSAPP_TOKEN") or getattr(settings, "WHATSAPP_TOKEN", "")
        self.token = raw_token.strip().replace("\r", "").replace("\n", "") if raw_token else ""

        if phone_number_id is not None:
            raw_phone = phone_number_id
        else:
            raw_phone = (
                os.getenv("WHATSAPP_PHONE_NUMBER_ID")
                or getattr(settings, "WHATSAPP_PHONE_NUMBER_ID", "")
            )
        self.phone_number_id = raw_phone.strip().replace("\r", "").replace("\n", "") if raw_phone else ""

        if api_url is not None:
            base_api = api_url
        else:
            base_api = (
                os.getenv("WHATSAPP_API_URL")
                or getattr(settings, "WHATSAPP_API_URL", "https://graph.facebook.com/v20.0")
            )
        self.api_url = base_api.strip().rstrip("/")
        self.messages_url = f"{self.api_url}/{self.phone_number_id}/messages"

    def send_template_message(
        self,
        to: str,
        template_name: str = "ocean_notification",
        body_text: str = "",
        language_code: str = "en_US",
    ) -> Dict[str, Any]:
        """Send a pre-approved utility template message via WhatsApp Cloud API.

        Bypasses the 24-hour customer service window restrictions for $0 within
        the 1,000 free monthly conversation quota.
        """
        if not self.token or not self.phone_number_id:
            logger.warning("WhatsApp credentials missing. Template not sent.")
            return {"status": "skipped", "reason": "missing_credentials"}

        clean_to = re.sub(r"[^\d]", "", to.strip())

        # Build template payload with dynamic body parameter {{1}}
        template_components = []
        if body_text:
            template_components.append({
                "type": "body",
                "parameters": [
                    {
                        "type": "text",
                        "text": body_text[:1024],  # WhatsApp template parameter character limit
                    }
                ],
            })

        payload: Dict[str, Any] = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code,
                },
            },
        }
        if template_components:
            payload["template"]["components"] = template_components

        clean_token = self.token.strip().replace("\r", "").replace("\n", "")
        headers = {
            "Authorization": f"Bearer {clean_token}",
            "Content-Type": "application/json",
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.post(self.messages_url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()

    def send_message(
        self,
        to: str,
        text: str,
        preview_url: bool = False,
        use_template_fallback: bool = True,
        template_name: str = "ocean_notification",
        language_code: str = "en_US",
    ) -> Dict[str, Any]:
        """Send a text message via WhatsApp Cloud API with automatic template fallback."""
        if not self.token or not self.phone_number_id:
            logger.warning(
                "WhatsApp credentials missing (token=%s, phone_number_id=%s). Message not sent.",
                bool(self.token),
                bool(self.phone_number_id),
            )
            return {"status": "skipped", "reason": "missing_credentials"}

        # Normalize phone number (keep digits only)
        clean_to = re.sub(r"[^\d]", "", to.strip())

        payload: Dict[str, Any] = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_to,
            "type": "text",
            "text": {
                "preview_url": preview_url,
                "body": text,
            },
        }
        clean_token = self.token.strip().replace("\r", "").replace("\n", "")
        headers = {
            "Authorization": f"Bearer {clean_token}",
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(self.messages_url, json=payload, headers=headers)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as exc:
            # Check if error is due to 24-hour window restriction (code 131047 or 400)
            is_window_expired = False
            try:
                err_json = exc.response.json()
                err_data = err_json.get("error", {})
                err_code = err_data.get("code")
                err_subcode = err_data.get("error_subcode")
                err_msg = err_data.get("message", "").lower()
                if (
                    err_code in (131047, 131026, 131000)
                    or err_subcode == 131047
                    or "24 hours" in err_msg
                    or "template" in err_msg
                ):
                    is_window_expired = True
            except Exception:
                is_window_expired = True

            if use_template_fallback and is_window_expired:
                logger.info(
                    "WhatsApp 24-hour window expired. Falling back to template '%s' for %s",
                    template_name,
                    clean_to,
                )
                try:
                    return self.send_template_message(
                        to=clean_to,
                        template_name=template_name,
                        body_text=text,
                        language_code=language_code,
                    )
                except Exception as t_err:
                    logger.error("WhatsApp template fallback also failed: %s", t_err)
                    raise exc
            raise exc

    def send_interactive_buttons(
        self,
        to: str,
        body_text: str,
        buttons: list[Dict[str, str]],
        header_text: Optional[str] = None,
        footer_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send an interactive quick-reply button message (up to 3 buttons)."""
        if not self.token or not self.phone_number_id:
            logger.warning("WhatsApp credentials missing. Interactive buttons not sent.")
            return {"status": "skipped", "reason": "missing_credentials"}

        clean_to = re.sub(r"[^\d]", "", to.strip())
        clean_token = self.token.strip().replace("\r", "").replace("\n", "")

        btn_payload = [
            {
                "type": "reply",
                "reply": {
                    "id": b.get("id", f"btn_{i}")[:256],
                    "title": b.get("title", f"Option {i+1}")[:20],
                },
            }
            for i, b in enumerate(buttons[:3])
        ]

        interactive_obj: Dict[str, Any] = {
            "type": "button",
            "body": {"text": body_text},
            "action": {"buttons": btn_payload},
        }
        if header_text:
            interactive_obj["header"] = {"type": "text", "text": header_text}
        if footer_text:
            interactive_obj["footer"] = {"text": footer_text}

        payload: Dict[str, Any] = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_to,
            "type": "interactive",
            "interactive": interactive_obj,
        }

        headers = {
            "Authorization": f"Bearer {clean_token}",
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(self.messages_url, json=payload, headers=headers)
                response.raise_for_status()
                return response.json()
        except Exception as exc:
            logger.warning(
                "WhatsApp interactive buttons delivery failed (%s). Falling back to text/template message for %s",
                exc,
                clean_to,
            )
            return self.send_message(
                to=clean_to,
                text=body_text,
                use_template_fallback=True,
            )

    def send_interactive_list(
        self,
        to: str,
        body_text: str,
        button_label: str,
        sections: list[Dict[str, Any]],
        header_text: Optional[str] = None,
        footer_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send an interactive list picker message."""
        if not self.token or not self.phone_number_id:
            logger.warning("WhatsApp credentials missing. Interactive list not sent.")
            return {"status": "skipped", "reason": "missing_credentials"}

        clean_to = re.sub(r"[^\d]", "", to.strip())
        clean_token = self.token.strip().replace("\r", "").replace("\n", "")

        interactive_obj: Dict[str, Any] = {
            "type": "list",
            "body": {"text": body_text},
            "action": {
                "button": button_label[:20],
                "sections": sections,
            },
        }
        if header_text:
            interactive_obj["header"] = {"type": "text", "text": header_text}
        if footer_text:
            interactive_obj["footer"] = {"text": footer_text}

        payload: Dict[str, Any] = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_to,
            "type": "interactive",
            "interactive": interactive_obj,
        }

        headers = {
            "Authorization": f"Bearer {clean_token}",
            "Content-Type": "application/json",
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.post(self.messages_url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()

    def send_image(
        self,
        to: str,
        image_url: Optional[str] = None,
        image_bytes: Optional[bytes] = None,
        caption: str = "",
    ) -> Dict[str, Any]:
        """Send an image to WhatsApp via URL or direct binary upload."""
        if not self.token or not self.phone_number_id:
            logger.warning("WhatsApp credentials missing. Image not sent.")
            return {"status": "skipped", "reason": "missing_credentials"}

        clean_to = re.sub(r"[^\d]", "", to.strip())
        clean_token = self.token.strip().replace("\r", "").replace("\n", "")
        headers = {"Authorization": f"Bearer {clean_token}"}

        media_id = None
        if image_bytes:
            upload_url = f"{self.api_url}/{self.phone_number_id}/media"
            files = {"file": ("chart.png", image_bytes, "image/png")}
            data = {"messaging_product": "whatsapp", "type": "image/png"}
            with httpx.Client(timeout=15.0) as client:
                res = client.post(upload_url, headers=headers, data=data, files=files)
                res.raise_for_status()
                media_id = res.json().get("id")

        payload: Dict[str, Any] = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_to,
            "type": "image",
            "image": {},
        }
        if media_id:
            payload["image"]["id"] = media_id
        elif image_url:
            payload["image"]["link"] = image_url
        else:
            raise ValueError("Either image_url or image_bytes must be provided.")

        if caption:
            payload["image"]["caption"] = caption

        with httpx.Client(timeout=10.0) as client:
            resp = client.post(
                self.messages_url,
                json=payload,
                headers={"Authorization": f"Bearer {clean_token}", "Content-Type": "application/json"},
            )
            resp.raise_for_status()
            return resp.json()

    def send_card(self, to: str, card: Any) -> Dict[str, Any]:
        """Send a composable Card object with text and interactive buttons/list."""
        text = card.render_text()
        buttons = card.get_whatsapp_buttons(max_buttons=3)
        if buttons:
            return self.send_interactive_buttons(to=to, body_text=text, buttons=buttons)
        return self.send_message(to=to, text=text)

    def download_media_bytes(self, media_id: str, timeout: float = 15.0) -> tuple[bytes, str]:
        """Fetch media URL from WhatsApp Cloud API and download raw binary bytes.

        Returns (media_bytes, mime_type).
        """
        if not self.token:
            raise ValueError("WhatsApp token is missing.")

        media_meta_url = f"{self.api_url}/{media_id}"
        clean_token = self.token.strip().replace("\r", "").replace("\n", "")
        headers = {"Authorization": f"Bearer {clean_token}"}

        with httpx.Client(timeout=timeout) as client:
            # 1. Query media metadata
            meta_resp = client.get(media_meta_url, headers=headers)
            meta_resp.raise_for_status()
            meta_data = meta_resp.json()

            download_url = meta_data.get("url")
            mime_type = meta_data.get("mime_type", "image/jpeg")

            if not download_url:
                raise ValueError(f"No download URL returned for WhatsApp media ID {media_id}")

            # 2. Download binary stream with auth header
            download_resp = client.get(download_url, headers=headers)
            download_resp.raise_for_status()
            return download_resp.content, mime_type
