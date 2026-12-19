import unittest

from src.session_policy import get_idle_timeout_minutes, is_session_expired


class SessionPolicyTests(unittest.TestCase):
    def test_user_timeout_is_15_minutes(self) -> None:
        self.assertEqual(get_idle_timeout_minutes(), 15)
        self.assertEqual(get_idle_timeout_minutes("user"), 15)
        self.assertFalse(is_session_expired(899.9, "user"))
        self.assertTrue(is_session_expired(900, "user"))
        self.assertTrue(is_session_expired(900.1, "user"))

    def test_admin_timeout_is_30_minutes(self) -> None:
        self.assertEqual(get_idle_timeout_minutes("admin"), 30)
        self.assertFalse(is_session_expired(1799.9, "admin"))
        self.assertTrue(is_session_expired(1800, "admin"))


if __name__ == "__main__":
    unittest.main()
