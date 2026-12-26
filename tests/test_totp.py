import base64, hashlib, hmac, secrets, struct, time, unittest

from support import LiveServer, manager, reset_state

SECRET = base64.b32encode(secrets.token_bytes(20)).decode()


def code(step=None):
    step = int(time.time() // 30) if step is None else step
    h = hmac.new(base64.b32decode(SECRET), struct.pack(">Q", step), "sha1").digest()
    o = h[-1] & 15
    return "%06d" % ((struct.unpack(">I", h[o:o + 4])[0] & 0x7FFFFFFF) % 10**6)


class DisableTotpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.web = LiveServer()
        cls.password = manager.hash_password("correct horse battery")

    @classmethod
    def tearDownClass(cls):
        cls.web.close()

    def setUp(self):
        reset_state({"name": "admin", "username": "admin", "password": self.password, "totp": SECRET, "totp_step": 0})
        token = secrets.token_urlsafe(32)
        manager.state["sessions"][hashlib.sha256(token.encode()).hexdigest()] = time.time() + 3600
        self.cookie = {"Cookie": "session=" + token}

    def disable(self, **body):
        return self.web.request("POST", "/api/me/totp", {"step": "disable", "currentPassword": "correct horse battery", **body}, self.cookie)

    def test_password_alone_is_not_enough(self):
        status, body, _ = self.disable()
        self.assertEqual(status, 403)
        self.assertEqual(manager.state["user"]["totp"], SECRET)

    def test_wrong_code_is_refused(self):
        right = code()
        status, _, _ = self.disable(code="000000" if right != "000000" else "111111")
        self.assertEqual(status, 403)
        self.assertEqual(manager.state["user"]["totp"], SECRET)

    def test_password_and_code_disable_it(self):
        status, body, _ = self.disable(code=code())
        self.assertEqual(status, 200, body)
        self.assertFalse(body["user"]["totp"])
        self.assertIsNone(manager.state["user"]["totp"])

    def test_a_used_code_does_not_work_again(self):
        manager.state["user"]["totp_step"] = int(time.time() // 30) + 1
        status, _, _ = self.disable(code=code())
        self.assertEqual(status, 403)
        self.assertEqual(manager.state["user"]["totp"], SECRET)

    def test_wrong_password_with_right_code_is_refused(self):
        status, _, _ = self.disable(currentPassword="wrong password!", code=code())
        self.assertEqual(status, 403)
        self.assertEqual(manager.state["user"]["totp"], SECRET)


if __name__ == "__main__":
    unittest.main()
