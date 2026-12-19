import unittest

from src.session_policy import get_idle_timeout_minutes, is_session_expired


class SessionPolicyTests(unittest.TestCase):
    def test_default_idle_timeout_is_30_minutes(self) -> None:
        self.assertEqual(get_idle_timeout_minutes("user"), 30)
        self.assertEqual(get_idle_timeout_minutes("admin"), 30)
        self.assertFalse(is_session_expired(1799, "user"))
        self.assertTrue(is_session_expired(1800, "user"))


if __name__ == "__main__":
    unittest.main()
