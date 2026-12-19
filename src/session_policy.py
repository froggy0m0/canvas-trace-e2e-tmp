"""Session expiration policy."""

import math


def get_idle_timeout_minutes(role: str = "user", is_shared_device: bool = False) -> int:
    """Return idle session timeout in minutes."""
    _ = is_shared_device
    return 30 if role == "admin" else 15


def _calc_remaining_seconds(idle_seconds: float, timeout_seconds: int) -> int:
    return timeout_seconds - math.floor(idle_seconds)


def is_session_expired(
    idle_seconds: float,
    role: str = "user",
    is_shared_device: bool = False,
) -> bool:
    """Return True if the session has reached or exceeded the idle timeout."""
    timeout_seconds = get_idle_timeout_minutes(role=role, is_shared_device=is_shared_device) * 60
    return _calc_remaining_seconds(idle_seconds, timeout_seconds) <= 0
