"""Per-minute rate limit policy."""

import math


def evaluate_rate_limit(
    plan, current_count, window_remaining_seconds, *, role="user", maintenance_mode=False
):
    """Return the request decision for a plan and current window."""
    caps = {"free": 60, "pro": 660, "enterprise": None}
    if plan not in caps:
        raise ValueError(f"Unknown plan: {plan}")
    cap = caps[plan]
    if maintenance_mode:
        if role == "admin":
            return {"allowed": True, "status_code": 200, "retry_after_seconds": 0, "audit_required": False}
        return {"allowed": False, "status_code": 503, "retry_after_seconds": max(1, math.ceil(window_remaining_seconds)), "audit_required": False}
    if cap is None or current_count < cap:
        return {"allowed": True, "status_code": 200, "retry_after_seconds": 0, "audit_required": False}
    return {"allowed": False, "status_code": 429, "retry_after_seconds": max(1, math.ceil(window_remaining_seconds)), "audit_required": False}
