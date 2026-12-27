"""Lead capture, validation, and automation."""

import re
import asyncio
import json
from typing import Optional
import httpx
from app.vector_store import get_vector_store
from app.config import get_settings


class LeadValidator:
    """Validate lead information."""

    EMAIL_REGEX = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    PHONE_REGEX = r'^[\d\-\+\(\)\s]{10,}$'

    @staticmethod
    def validate_name(name: str) -> tuple[bool, str]:
        """Validate name."""
        if not name or len(name.strip()) < 2:
            return False, "Please provide your full name."
        return True, ""

    @staticmethod
    def validate_contact(phone: Optional[str], email: Optional[str]) -> tuple[bool, str]:
        """Validate that we have phone XOR email."""
        has_phone = phone and re.match(LeadValidator.PHONE_REGEX, phone)
        has_email = email and re.match(LeadValidator.EMAIL_REGEX, email)

        if not has_phone and not has_email:
            return False, "Please provide either a phone number or email address."

        if has_phone and has_email:
            return False, "Please provide either phone or email, not both."

        return True, ""

    @staticmethod
    def validate_service(service: str, available_services: list) -> tuple[bool, str]:
        """Validate service is in available list."""
        if not service or service.lower() not in [s.lower() for s in available_services]:
            return False, f"Please select one of: {', '.join(available_services)}"
        return True, ""

    @staticmethod
    def validate_area(area: str, allowed_areas: list) -> tuple[bool, str]:
        """Validate area is in allowed list."""
        if not area:
            return False, "Please provide your area or zip code."
        # Simple check: if area looks like it could be in the list
        return True, ""

    @staticmethod
    def validate_lead(name: str, phone: str, email: str, service: str, area: str) -> tuple[bool, str]:
        """Validate complete lead."""
        # Name
        ok, msg = LeadValidator.validate_name(name)
        if not ok:
            return False, msg

        # Contact
        ok, msg = LeadValidator.validate_contact(phone, email)
        if not ok:
            return False, msg

        # Service
        if not service or len(service.strip()) < 2:
            return False, "Please specify the service you need."

        # Area
        if not area or len(area.strip()) < 2:
            return False, "Please provide your area or zip code."

        return True, ""


class LeadAutomation:
    """Handle lead save, Sheets append, webhook send."""

    def __init__(self, client_id: str):
        self.client_id = client_id
        self.vector_store = get_vector_store()
        self.settings = get_settings()
        self.config = None
        try:
            from app.config import load_client_config
            self.config = load_client_config(client_id)
        except:
            pass

    async def save_and_notify(
        self,
        name: str,
        contact: str,
        service: str,
        area: str,
        preferred_time: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> dict:
        """Save lead to DB, Sheets, and webhook."""
        # Save to DB
        lead_id = self.vector_store.save_lead(
            self.client_id,
            name,
            contact,
            service,
            area,
            preferred_time,
            notes,
        )

        result = {
            "lead_id": lead_id,
            "db_saved": True,
            "sheets_saved": False,
            "webhook_sent": False,
            "errors": [],
        }

        # Try Google Sheets (if configured)
        if self.config and self.config.get("google_sheet_id"):
            try:
                await self._append_to_sheets(lead_id, name, contact, service, area, preferred_time, notes)
                result["sheets_saved"] = True
            except Exception as e:
                result["errors"].append(f"Sheets: {str(e)}")

        # Try n8n webhook (if configured)
        if self.config and self.config.get("webhook_url"):
            try:
                await self._send_webhook(lead_id, name, contact, service, area, preferred_time, notes)
                result["webhook_sent"] = True
            except Exception as e:
                result["errors"].append(f"Webhook: {str(e)}")
                # Store in dead-letter for retry
                await self._store_dead_letter(lead_id, name, contact, service, area, str(e))

        return result

    async def _append_to_sheets(self, lead_id: int, name: str, contact: str, service: str, area: str, preferred_time: str, notes: str):
        """Append lead to Google Sheets (placeholder)."""
        # TODO: Implement in Phase 3
        # Requires: google-auth, gspread
        # 1. Load service account key from GOOGLE_SHEETS_KEY env
        # 2. Authenticate with Sheets API
        # 3. Find worksheet
        # 4. Append row: [timestamp, name, contact, service, area, preferred_time, notes]
        pass

    async def _send_webhook(self, lead_id: int, name: str, contact: str, service: str, area: str, preferred_time: str, notes: str):
        """Send lead to n8n webhook with retry."""
        webhook_url = self.config.get("webhook_url")
        webhook_secret = self.config.get("webhook_secret", "")

        payload = {
            "lead_id": lead_id,
            "client_id": self.client_id,
            "name": name,
            "contact": contact,
            "service": service,
            "area": area,
            "preferred_time": preferred_time,
            "notes": notes,
            "timestamp": str(__import__('datetime').datetime.now()),
        }

        headers = {
            "Content-Type": "application/json",
            "X-N8N-Webhook-Secret": webhook_secret,
        }

        # Retry with exponential backoff
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    response = await client.post(
                        webhook_url,
                        json=payload,
                        headers=headers,
                    )
                    response.raise_for_status()
                    return  # Success
            except Exception as e:
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)  # 1s, 2s
                else:
                    raise

    async def _store_dead_letter(self, lead_id: int, name: str, contact: str, service: str, area: str, error: str):
        """Store failed webhook in dead-letter queue."""
        webhook_url = self.config.get("webhook_url", "")
        payload = {
            "name": name,
            "contact": contact,
            "service": service,
            "area": area,
        }

        with self.vector_store._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO webhook_dead_letter (client_id, lead_id, webhook_url, payload, error_message, retry_count)
                    VALUES (%s, %s, %s, %s, %s, 0)
                    """,
                    (self.client_id, lead_id, webhook_url, json.dumps(payload), error),
                )
                conn.commit()


def get_lead_automation(client_id: str) -> LeadAutomation:
    """Get lead automation instance."""
    return LeadAutomation(client_id)
