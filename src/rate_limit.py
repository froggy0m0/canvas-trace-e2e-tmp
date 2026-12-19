"""Plan-based per-minute request limits."""

import math

_PRO_BURST_FACTOR = 120


def _compute_effective_cap(plan):
    if plan == "free":
        return 30
    if plan == "pro":
        return 600 * _PRO_BURST_FACTOR // 100
    if plan == "enterprise":
        return None
    raise ValueError(f"Unknown plan: {plan}")


def evaluate_rate_limit(plan, current_count, window_remaining_seconds, *, role="user", maintenance_mode=False):
    """Return admission, HTTP status, retry delay, and audit requirement."""
    cap = _compute_effective_cap(plan)
    if maintenance_mode:
        allowed = role == "admin"
        status_code = 200 if allowed else 503
    else:
        allowed = cap is None or current_count < cap
        status_code = 200 if allowed else 429
    return {
        "allowed": allowed,
        "status_code": status_code,
        "retry_after_seconds": 0 if allowed else max(1, math.ceil(window_remaining_seconds)),
        "audit_required": maintenance_mode and role == "admin",
    }
