import unittest

from src.rate_limit import evaluate_rate_limit


class RateLimitTests(unittest.TestCase):
    def assert_result(self, result, allowed, status, retry, audit=False):
        self.assertEqual(result, dict(allowed=allowed, status_code=status,
                                     retry_after_seconds=retry, audit_required=audit))

    def test_plan_boundaries(self):
        for plan, cap in (("free", 30), ("pro", 720)):
            with self.subTest(plan=plan):
                self.assert_result(evaluate_rate_limit(plan, cap - 1, 2.1), True, 200, 0)
                self.assert_result(evaluate_rate_limit(plan, cap, 2.1), False, 429, 3)
                self.assert_result(evaluate_rate_limit(plan, cap + 1, 2.1), False, 429, 3)
        self.assert_result(evaluate_rate_limit("enterprise", 10**20, 1), True, 200, 0)

    def test_retry_rounding_and_minimum(self):
        for remaining, retry in ((2.1, 3), (2, 2), (0, 1), (-2, 1)):
            for maintenance in (False, True):
                with self.subTest(remaining=remaining, maintenance=maintenance):
                    self.assert_result(evaluate_rate_limit("free", 1000, remaining,
                                       maintenance_mode=maintenance), False,
                                       503 if maintenance else 429, retry)

    def test_maintenance_roles_and_plans(self):
        for plan in ("free", "pro", "enterprise"):
            for role in ("user", "guest", "admin"):
                with self.subTest(plan=plan, role=role):
                    admin = role == "admin"
                    self.assert_result(evaluate_rate_limit(plan, 10**20, 2.1,
                                       role=role, maintenance_mode=True),
                                       admin, 200 if admin else 503, 0 if admin else 3, admin)

    def test_normal_admin_obeys_limit(self):
        self.assert_result(evaluate_rate_limit("free", 1000, 1, role="admin"), False, 429, 1)

    def test_unknown_plan(self):
        for maintenance in (False, True):
            for role in ("user", "admin"):
                with self.subTest(maintenance=maintenance, role=role):
                    with self.assertRaises(ValueError):
                        evaluate_rate_limit("unknown", 0, 1, role=role, maintenance_mode=maintenance)


if __name__ == "__main__":
    unittest.main()
