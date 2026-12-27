import os, tempfile, time, unittest
from unittest import mock

from support import manager


class PollWaitTest(unittest.TestCase):
    def setUp(self):
        for name in ("block_due", "home_due", "refresh_due"):
            p = mock.patch.object(manager, name, False)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.dict(manager.live, {"sessions": {}, "watched": 0})
        p.start()
        self.addCleanup(p.stop)

    def test_idle_polls_slowly(self):
        self.assertEqual(manager.poll_wait(), manager.POLL_IDLE)

    def test_fast_while_somebody_is_connected(self):
        manager.live["sessions"] = {"abc": {}}
        self.assertEqual(manager.poll_wait(), manager.POLL)

    def test_fast_while_the_page_is_open(self):
        manager.live["watched"] = time.time() - 5
        self.assertEqual(manager.poll_wait(), manager.POLL)
        manager.live["watched"] = time.time() - manager.WATCHED - 1
        self.assertEqual(manager.poll_wait(), manager.POLL_IDLE)

    def test_fast_while_something_must_be_tried_again(self):
        for name in ("block_due", "home_due", "refresh_due"):
            with self.subTest(name), mock.patch.object(manager, name, True):
                self.assertEqual(manager.poll_wait(), manager.POLL)


class ServerNameTest(unittest.TestCase):
    def test_read_again_only_when_the_file_changes(self):
        conf = os.path.join(tempfile.mkdtemp(), "ikev2.conf")
        with mock.patch.object(manager, "CONF", conf):
            with open(conf, "w") as f:
                f.write("conn ikev2-cp\n  leftid=@vpn.example.com\n")
            self.assertEqual(manager.server_name(), "vpn.example.com")
            with mock.patch("builtins.open", side_effect=AssertionError("read again")):
                self.assertEqual(manager.server_name(), "vpn.example.com")
            with open(conf + ".new", "w") as f:
                f.write("conn ikev2-cp\n  leftid=203.0.113.4\n")
            os.replace(conf + ".new", conf)        # how a restore writes it
            self.assertEqual(manager.server_name(), "203.0.113.4")


if __name__ == "__main__":
    unittest.main()
