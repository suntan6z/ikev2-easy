import socket, time, unittest
from unittest import mock

from support import LiveServer, manager, reset_state


class SlowRequestTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reset_state()
        cls.web = LiveServer()

    @classmethod
    def tearDownClass(cls):
        cls.web.close()

    def setUp(self):
        for name, value in (("HEAD_TIME", 1), ("BODY_RATE", 10**6)):
            p = mock.patch.object(manager, name, value)
            p.start()
            self.addCleanup(p.stop)

    def drip(self, start, rest, seconds=3):
        """Sends `start` at once, then `rest` a byte at a time. Whether the server hung up before `seconds` passed."""
        s = socket.create_connection(("127.0.0.1", self.web.port), timeout=5)
        try:
            s.sendall(start)
            began = time.monotonic()
            for ch in rest:
                if time.monotonic() - began > seconds:
                    return False
                s.sendall(bytes([ch]))
                time.sleep(0.1)
            s.settimeout(seconds)
            return s.recv(1) == b""
        except (BrokenPipeError, ConnectionResetError):
            return True
        except socket.timeout:
            return False
        finally:
            s.close()

    def test_headers_sent_a_byte_at_a_time_are_cut_off(self):
        self.assertTrue(self.drip(b"G", b"ET /api/session HTTP/1.1\r\nHost: x\r\n" + b"X-Pad: y\r\n" * 40))

    def test_a_body_sent_a_byte_at_a_time_is_cut_off(self):
        head = b"POST /api/login HTTP/1.1\r\nHost: x\r\nX-Requested-With: vpn\r\nContent-Type: application/json\r\nContent-Length: 2000\r\n\r\n"
        self.assertTrue(self.drip(head, b"{" + b" " * 1999))

    def test_a_kept_alive_connection_can_wait_before_its_next_request(self):
        s = socket.create_connection(("127.0.0.1", self.web.port), timeout=5)
        try:
            for _ in range(2):
                s.sendall(b"GET /api/session HTTP/1.1\r\nHost: x\r\n\r\n")
                f = s.makefile("rb")
                self.assertIn(b" 200 ", f.readline())
                while f.readline() not in (b"\r\n", b""):
                    pass
                time.sleep(1.5)       # longer than HEAD_TIME: the clock only starts with a request
        finally:
            s.close()

    def test_normal_requests_still_work(self):
        status, body, _ = self.web.request("GET", "/api/session")
        self.assertEqual(status, 200)
        self.assertIn("needsSetup", body)


class VisitorTest(unittest.TestCase):
    def test_an_ipv6_64_is_one_visitor(self):
        self.assertEqual(manager.visitor("2001:db8:1:2::1"), manager.visitor("2001:db8:1:2:ffff::9"))
        self.assertNotEqual(manager.visitor("2001:db8:1:2::1"), manager.visitor("2001:db8:1:3::1"))
        self.assertEqual(manager.visitor("192.0.2.7"), "192.0.2.7")

    def test_connection_limit_counts_a_64_together(self):
        server = manager.Server.__new__(manager.Server)
        server.count, server.count_lock = {}, __import__("threading").Lock()
        closed = []
        server.shutdown_request = closed.append
        with mock.patch.object(manager.http.server.ThreadingHTTPServer, "process_request"):
            for i in range(manager.Server.MOST_EACH + 5):
                server.process_request("req%d" % i, ("2001:db8::%x" % (i + 1), 1))
        self.assertEqual(len(closed), 5)


if __name__ == "__main__":
    unittest.main()
