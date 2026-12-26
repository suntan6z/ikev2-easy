import unittest
from unittest import mock

from support import LiveServer, manager, reset_state

ADMIN = {"name": "admin", "username": "admin", "password": "00" * 16 + ":" + "00" * 32, "totp": None}


class SetupTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.web = LiveServer()

    @classmethod
    def tearDownClass(cls):
        cls.web.close()

    def test_setup_after_admin_exists_does_not_hash(self):
        reset_state(dict(ADMIN))
        with mock.patch.object(manager, "hash_password", side_effect=AssertionError("hashed")) as hashed:
            for _ in range(20):
                code, body, _ = self.web.request("POST", "/api/setup", {"username": "someone", "password": "x" * 20, "confirmPassword": "x" * 20})
                self.assertEqual(code, 403)
                self.assertIn("already exists", body["error"])
        hashed.assert_not_called()
        self.assertEqual(manager.state["user"]["username"], "admin")

    def test_first_setup_still_works(self):
        reset_state()
        with mock.patch.object(manager, "new_backup_key"):
            code, body, r = self.web.request("POST", "/api/setup", {"username": "owner", "password": "p" * 14, "confirmPassword": "p" * 14})
        self.assertEqual(code, 200, body)
        self.assertEqual(body["user"]["username"], "owner")
        self.assertIn("session=", r.getheader("Set-Cookie"))
        self.assertTrue(manager.check_password("p" * 14, manager.state["user"]["password"]))


if __name__ == "__main__":
    unittest.main()
