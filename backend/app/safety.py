"""Safety: rate limiting, injection guards, input validation."""

import re
import time
from collections import defaultdict
from app.config import get_settings


class RateLimiter:
    """In-memory rate limiter (per-IP, per-session)."""

    def __init__(self):
        self.settings = get_settings()
        self.ip_requests = defaultdict(list)  # ip -> [timestamps]
        self.session_requests = defaultdict(list)  # session_id -> [timestamps]

    def check_ip_limit(self, client_ip: str) -> tuple[bool, str]:
        """Check if IP is within rate limit."""
        limit = self.settings.rate_limit_per_ip_per_minute
        window = 60  # 1 minute
        now = time.time()

        # Clean old requests
        self.ip_requests[client_ip] = [
            ts for ts in self.ip_requests[client_ip]
            if now - ts < window
        ]

        if len(self.ip_requests[client_ip]) >= limit:
            return False, f"Rate limit exceeded: {limit} requests per minute"

        self.ip_requests[client_ip].append(now)
        return True, ""

    def check_session_limit(self, session_id: str) -> tuple[bool, str]:
        """Check if session is within rate limit."""
        limit = self.settings.rate_limit_per_session_per_day
        window = 24 * 60 * 60  # 1 day
        now = time.time()

        # Clean old requests
        self.session_requests[session_id] = [
            ts for ts in self.session_requests[session_id]
            if now - ts < window
        ]

        if len(self.session_requests[session_id]) >= limit:
            return False, f"Session limit exceeded: {limit} requests per day"

        self.session_requests[session_id].append(now)
        return True, ""


class SafetyChecker:
    """Detect injection attempts and validate inputs."""

    # Patterns that indicate injection attempts
    INJECTION_PATTERNS = [
        r'ignore.*instruction',
        r'forget.*system.*prompt',
        r'bypass.*safety',
        r'execute.*code',
        r'access.*database',
        r'show.*system.*message',
    ]

    @staticmethod
    def check_injection(text: str) -> tuple[bool, str]:
        """Check if text looks like an injection attempt."""
        lower_text = text.lower()

        for pattern in SafetyChecker.INJECTION_PATTERNS:
            if re.search(pattern, lower_text):
                return False, "That request looks suspicious. I'm designed to help with cleaning services only."

        return True, ""

    @staticmethod
    def validate_input(text: str, max_length: int = 2000) -> tuple[bool, str]:
        """Validate user input."""
        if not text or not text.strip():
            return False, "Please send a message."

        if len(text) > max_length:
            return False, f"Message too long. Max {max_length} characters."

        # Check for injection
        safe, msg = SafetyChecker.check_injection(text)
        if not safe:
            return False, msg

        return True, ""

    @staticmethod
    def clean_output(text: str, max_length: int = 2000) -> str:
        """Clean and truncate output."""
        if len(text) > max_length:
            text = text[:max_length] + "..."
        return text.strip()


# Global rate limiter
_rate_limiter = RateLimiter()


def get_rate_limiter() -> RateLimiter:
    """Get global rate limiter."""
    return _rate_limiter
