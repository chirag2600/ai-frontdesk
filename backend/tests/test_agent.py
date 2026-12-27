"""Tests for agent and tool calling."""

import pytest
from app.agent import RAGAgent, BUYING_INTENT_KEYWORDS


class TestBuyingIntent:
    """Test buying intent detection."""

    def test_detect_booking_intent(self):
        """Test booking keywords."""
        texts = [
            "I'd like to book a cleaning",
            "Can I schedule a service?",
            "When are you available?",
        ]

        agent = RAGAgent("sparklenest", "test-session")
        for text in texts:
            assert agent.detect_buying_intent(text), f"Should detect: {text}"

    def test_detect_pricing_intent(self):
        """Test pricing keywords."""
        texts = [
            "How much is a deep clean?",
            "What's your pricing?",
            "What does a standard clean cost?",
        ]

        agent = RAGAgent("sparklenest", "test-session")
        for text in texts:
            assert agent.detect_buying_intent(text), f"Should detect: {text}"

    def test_no_intent_in_faq(self):
        """Test that FAQ questions don't trigger booking intent."""
        texts = [
            "What products do you use?",
            "Are you licensed?",
            "How long have you been in business?",
        ]

        agent = RAGAgent("sparklenest", "test-session")
        for text in texts:
            # These should not trigger booking intent (no keywords)
            assert not agent.detect_buying_intent(text), f"Should not detect: {text}"

    def test_case_insensitive(self):
        """Test case-insensitive detection."""
        agent = RAGAgent("sparklenest", "test-session")
        assert agent.detect_buying_intent("I WANT TO BOOK NOW")
        assert agent.detect_buying_intent("Can i reserve an appointment?")


class TestAgentInitialization:
    """Test agent initialization."""

    def test_agent_init(self):
        """Test agent can be initialized."""
        agent = RAGAgent("sparklenest", "session-123")
        assert agent.client_id == "sparklenest"
        assert agent.session_id == "session-123"
        assert agent.conversation_history == []
        assert agent.lead_data == {}
