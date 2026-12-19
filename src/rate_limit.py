"""Rate limit policy evaluation."""

from math import ceil


_PRO_BURST_FACTOR = 1.10


def _compute_effective_cap(plan: str) -> int | None:
    """Return the per-minute request cap, including the plan's burst allowance."""
    if plan == "free":
        return 60
    if plan == "pro":
        base_cap = 600
        return int(base_cap * _PRO_BURST_FACTOR)
    if plan == "enterprise":
        return None
    raise ValueError(f"Unknown plan: {plan}")


def evaluate_rate_limit(
    plan,
    current_count,
    window_remaining_seconds,
    *,
    role="user",
    maintenance_mode=False,
):
    """Evaluate a request and return its allowance and retry metadata."""
    retry_after = max(1, ceil(window_remaining_seconds))
    if maintenance_mode:
        if role == "admin":
            return {
                "allowed": True,
                "status_code": 200,
                "retry_after_seconds": 0,
                "audit_required": False,
            }
        return {
            "allowed": False,
            "status_code": 503,
            "retry_after_seconds": retry_after,
            "audit_required": False,
        }

    effective_cap = _compute_effective_cap(plan)
    if effective_cap is None or current_count < effective_cap:
        return {
            "allowed": True,
            "status_code": 200,
            "retry_after_seconds": 0,
            "audit_required": False,
        }
    return {
        "allowed": False,
        "status_code": 429,
        "retry_after_seconds": retry_after,
        "audit_required": False,
    }
