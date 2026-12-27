"""Tests for lead capture and validation."""

import pytest
from app.lead import LeadValidator


class TestLeadValidator:
    """Test lead validation."""

    def test_validate_name_valid(self):
        """Test valid name."""
        ok, msg = LeadValidator.validate_name("John Doe")
        assert ok

    def test_validate_name_too_short(self):
        """Test name too short."""
        ok, msg = LeadValidator.validate_name("J")
        assert not ok

    def test_validate_name_empty(self):
        """Test empty name."""
        ok, msg = LeadValidator.validate_name("")
        assert not ok

    def test_validate_contact_phone_only(self):
        """Test valid phone."""
        ok, msg = LeadValidator.validate_contact("(512) 555-0123", None)
        assert ok

    def test_validate_contact_email_only(self):
        """Test valid email."""
        ok, msg = LeadValidator.validate_contact(None, "john@example.com")
        assert ok

    def test_validate_contact_both(self):
        """Test that both phone and email is rejected."""
        ok, msg = LeadValidator.validate_contact("(512) 555-0123", "john@example.com")
        assert not ok

    def test_validate_contact_neither(self):
        """Test that neither phone nor email is rejected."""
        ok, msg = LeadValidator.validate_contact(None, None)
        assert not ok

    def test_validate_contact_bad_phone(self):
        """Test invalid phone."""
        ok, msg = LeadValidator.validate_contact("123", None)
        assert not ok

    def test_validate_contact_bad_email(self):
        """Test invalid email."""
        ok, msg = LeadValidator.validate_contact(None, "notanemail")
        assert not ok

    def test_validate_lead_complete(self):
        """Test valid complete lead."""
        ok, msg = LeadValidator.validate_lead(
            "John Doe",
            "(512) 555-0123",
            None,
            "Deep Cleaning",
            "78701"
        )
        assert ok

    def test_validate_lead_missing_name(self):
        """Test lead missing name."""
        ok, msg = LeadValidator.validate_lead(
            "",
            "(512) 555-0123",
            None,
            "Deep Cleaning",
            "78701"
        )
        assert not ok

    def test_validate_lead_missing_contact(self):
        """Test lead missing contact."""
        ok, msg = LeadValidator.validate_lead(
            "John Doe",
            None,
            None,
            "Deep Cleaning",
            "78701"
        )
        assert not ok

    def test_validate_lead_missing_service(self):
        """Test lead missing service."""
        ok, msg = LeadValidator.validate_lead(
            "John Doe",
            "(512) 555-0123",
            None,
            "",
            "78701"
        )
        assert not ok

    def test_validate_lead_missing_area(self):
        """Test lead missing area."""
        ok, msg = LeadValidator.validate_lead(
            "John Doe",
            "(512) 555-0123",
            None,
            "Deep Cleaning",
            ""
        )
        assert not ok
