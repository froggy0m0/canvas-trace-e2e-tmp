import unittest

from src.session_policy import get_idle_timeout_minutes, is_session_expired


class SessionPolicyTests(unittest.TestCase):
    def test_timeout_by_role_and_device(self) -> None:
        self.assertEqual(get_idle_timeout_minutes(), 15)
        for role, timeout in (("user", 15), ("admin", 60), ("other", 15)):
            for shared in (False, True):
                with self.subTest(role=role, shared=shared):
                    self.assertEqual(get_idle_timeout_minutes(role, shared),
                                     15 if shared else timeout)

    def test_expiration_boundary_by_role_and_device(self) -> None:
        for role, timeout in (("user", 15), ("admin", 60), ("other", 15)):
            for shared in (False, True):
                boundary = (15 if shared else timeout) * 60
                for idle, expired in ((0, False), (boundary - 1, False),
                                      (boundary - 0.1, False), (boundary, True),
                                      (boundary + 0.1, True)):
                    with self.subTest(role=role, shared=shared, idle=idle):
                        self.assertEqual(is_session_expired(idle, role, shared), expired)


if __name__ == "__main__":
    unittest.main()
