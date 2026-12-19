import unittest

from src.rate_limit import evaluate_rate_limit


class RateLimitTests(unittest.TestCase):
    def test_plan_limits_and_burst_boundaries(self):
        for plan, cap in (("free", 60), ("pro", 660)):
            with self.subTest(plan=plan):
                self.assertEqual(evaluate_rate_limit(plan, cap - 1, 3.2), {
                    "allowed": True, "status_code": 200, "retry_after_seconds": 0, "audit_required": False,
                })
                self.assertEqual(evaluate_rate_limit(plan, cap, 3.2), {
                    "allowed": False, "status_code": 429, "retry_after_seconds": 4, "audit_required": False,
                })
        self.assertTrue(evaluate_rate_limit("enterprise", 10**9, 1)["allowed"])

    def test_retry_after_is_at_least_one(self):
        for remaining in (0, -2, 0.1):
            with self.subTest(remaining=remaining):
                self.assertEqual(evaluate_rate_limit("free", 60, remaining)["retry_after_seconds"], 1)
                self.assertEqual(evaluate_rate_limit("free", 0, remaining, maintenance_mode=True)["retry_after_seconds"], 1)

    def test_maintenance_for_non_admin_and_admin(self):
        self.assertEqual(evaluate_rate_limit("enterprise", 0, 2.1, role="other", maintenance_mode=True), {
            "allowed": False, "status_code": 503, "retry_after_seconds": 3, "audit_required": False,
        })
        self.assertEqual(evaluate_rate_limit("free", 1000, 2, role="admin", maintenance_mode=True), {
            "allowed": True, "status_code": 200, "retry_after_seconds": 0, "audit_required": False,
        })
        self.assertFalse(evaluate_rate_limit("free", 60, 2, role="admin")["allowed"])

    def test_unknown_plan_raises_even_during_maintenance(self):
        for maintenance in (False, True):
            with self.subTest(maintenance=maintenance), self.assertRaises(ValueError):
                evaluate_rate_limit("unknown", 0, 1, role="admin", maintenance_mode=maintenance)


if __name__ == "__main__":
    unittest.main()
