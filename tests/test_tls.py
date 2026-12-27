import os, shutil, socket, ssl, stat, tempfile, time, unittest
from unittest import mock

from support import LiveServer, manager, reset_state


@unittest.skipUnless(shutil.which("openssl"), "needs openssl")
class TlsTest(unittest.TestCase):
    def setUp(self):
        self.data = tempfile.mkdtemp()
        for name, value in (("DATA", self.data), ("TLS", "self-signed"), ("TLS_CERT", ""), ("TLS_KEY", ""), ("LAN_IP", "192.168.1.5"),
                            ("CONF", os.path.join(self.data, "missing.conf"))):
            p = mock.patch.object(manager, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.cert = os.path.join(self.data, "tls.crt")

    def client(self):
        ctx = ssl.create_default_context(cafile=self.cert)      # trusts exactly this certificate
        return ctx

    def test_makes_a_certificate_once_and_keeps_it(self):
        manager.tls_context()
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.data, "tls.key")).st_mode), 0o600)
        first = manager.tls_fingerprint(self.cert)
        manager.tls_context()
        self.assertEqual(manager.tls_fingerprint(self.cert), first)
        self.assertTrue(manager.tls_cert_ok(self.cert, ["DNS:localhost", "IP:127.0.0.1", "IP:192.168.1.5"]))

    def test_a_new_lan_address_makes_a_new_certificate(self):
        manager.tls_context()
        first = manager.tls_fingerprint(self.cert)
        manager.LAN_IP = "192.168.1.6"
        manager.tls_context()
        self.assertNotEqual(manager.tls_fingerprint(self.cert), first)

    def test_a_key_that_does_not_match_is_replaced(self):
        manager.tls_context()
        other = tempfile.mkdtemp()
        manager.make_tls_cert(os.path.join(other, "c"), os.path.join(other, "k"), ["DNS:localhost"])
        shutil.copy(os.path.join(other, "k"), os.path.join(self.data, "tls.key"))
        self.assertIsNotNone(manager.tls_context())

    def test_server_name_goes_in_the_certificate(self):
        with open(manager.CONF, "w") as f:
            f.write("conn ikev2-cp\n  leftid=@vpn.example.com\n")
        self.assertIn("DNS:vpn.example.com", manager.tls_names())
        with open(manager.CONF, "w") as f:
            f.write("conn ikev2-cp\n  leftid=cafe\n")
        self.assertIn("DNS:cafe", manager.tls_names())
        with open(manager.CONF, "w") as f:
            f.write("conn ikev2-cp\n  leftid=203.0.113.9\n")
        self.assertIn("IP:203.0.113.9", manager.tls_names())

    def test_wrong_settings_stop_the_program(self):
        manager.TLS = "yes please"
        with self.assertRaises(SystemExit):
            manager.tls_context()
        manager.TLS, manager.TLS_CERT = "", "/nowhere.crt"
        with self.assertRaises(SystemExit):
            manager.tls_context()

    def test_off_by_default(self):
        manager.TLS = ""
        self.assertIsNone(manager.tls_context())

    def test_https_requests_plain_redirect_and_secure_cookie(self):
        reset_state()
        web = LiveServer(manager.tls_context())
        self.addCleanup(web.close)
        status, body, _ = web.request("GET", "/api/session", context=self.client())
        self.assertEqual(status, 200)
        self.assertTrue(body["needsSetup"])

        status, _, r = web.request("GET", "/cnf/abcdefghijkl?os=apple", headers={"Host": "192.168.1.5:8090"})
        self.assertEqual(status, 301)
        self.assertEqual(r.getheader("Location"), "https://192.168.1.5:8090/cnf/abcdefghijkl?os=apple")

        with mock.patch.object(manager, "new_backup_key"):
            status, body, r = web.request("POST", "/api/setup", {"username": "owner", "password": "p" * 14, "confirmPassword": "p" * 14}, context=self.client())
        self.assertEqual(status, 200, body)
        cookie = r.getheader("Set-Cookie")
        self.assertTrue(cookie.startswith("__Host-session="))
        self.assertIn("; Secure", cookie)

    def test_a_handshake_that_never_comes_is_cut_off(self):
        web = LiveServer(manager.tls_context())
        self.addCleanup(web.close)
        with mock.patch.object(manager.Handler, "timeout", 1):
            s = socket.create_connection(("127.0.0.1", web.port), timeout=5)
            try:
                s.sendall(b"\x16\x03\x01")      # the start of a handshake, then nothing
                began = time.monotonic()
                self.assertEqual(s.recv(1), b"")
                self.assertLess(time.monotonic() - began, 4)
            finally:
                s.close()


if __name__ == "__main__":
    unittest.main()
