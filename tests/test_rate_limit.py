import unittest

from src.rate_limit import evaluate_rate_limit


class RateLimitTests(unittest.TestCase):
    def test_free_plan_allows_up_to_base_cap(self):
        self.assertTrue(evaluate_rate_limit("free", 59, 10)["allowed"])
        self.assertEqual(evaluate_rate_limit("free", 60, 10)["status_code"], 429)

    def test_pro_plan_includes_ten_percent_burst_rounded_down(self):
        self.assertTrue(evaluate_rate_limit("pro", 659, 10)["allowed"])
        self.assertEqual(evaluate_rate_limit("pro", 660, 10)["status_code"], 429)

    def test_enterprise_plan_is_unlimited(self):
        self.assertTrue(evaluate_rate_limit("enterprise", 10**9, 10)["allowed"])

    def test_unknown_plan_raises_value_error(self):
        with self.assertRaises(ValueError):
            evaluate_rate_limit("starter", 0, 10)

    def test_limit_exceeded_sets_retry_after_and_no_audit(self):
        self.assertEqual(
            evaluate_rate_limit("free", 60, 1.2),
            {"allowed": False, "status_code": 429, "retry_after_seconds": 2, "audit_required": False},
        )
        self.assertEqual(evaluate_rate_limit("free", 60, 0)["retry_after_seconds"], 1)

    def test_maintenance_blocks_regular_roles(self):
        self.assertEqual(
            evaluate_rate_limit("free", 0, 2.1, maintenance_mode=True),
            {"allowed": False, "status_code": 503, "retry_after_seconds": 3, "audit_required": False},
        )

    def test_maintenance_allows_admin_without_audit_requirement(self):
        self.assertEqual(
            evaluate_rate_limit("free", 1000, 5, role="admin", maintenance_mode=True),
            {"allowed": True, "status_code": 200, "retry_after_seconds": 0, "audit_required": False},
        )


if __name__ == "__main__":
    unittest.main()
