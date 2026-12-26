import hashlib, json, os, sqlite3, tempfile, unittest

from support import manager

# What hwdsl2's ikev2.sh writes
HWDSL2 = """conn ikev2-cp
  left=%defaultroute
  leftcert=vpn.example.com
  leftsendcert=always
  leftsubnet=0.0.0.0/0
  leftrsasigkey=%cert
  right=%any
  rightid=%fromcert
  rightaddresspool=192.168.43.10-192.168.43.250
  rightca=%same
  rightrsasigkey=%cert
  narrowing=yes
  dpddelay=30
  retransmit-timeout=300s
  dpdaction=clear
  auto=add
  ikev2=insist
  rekey=no
  pfs=no
  ike=aes256-sha2,aes128-sha2,aes256-sha1,aes128-sha1
  phase2alg=aes_gcm-null,aes128-sha1,aes256-sha1,aes128-sha2,aes256-sha2
  ikelifetime=24h
  salifetime=24h
  encapsulation=yes
  leftid=@vpn.example.com
  modecfgdns="9.9.9.9 149.112.112.112"
  mobike=no
"""


class ConfTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, manager, "CONF", manager.CONF)
        manager.CONF = os.path.join(tempfile.mkdtemp(), "missing.conf")

    def refused(self, conf):
        with self.assertRaises((manager.Problem, ValueError)):
            manager.check_conf(conf)

    def test_accepts_what_hwdsl2_writes(self):
        manager.check_conf(HWDSL2)
        manager.check_conf(HWDSL2 + "  authby=rsa-sha1\n  leftauth=rsasig\n  rightauth=ecdsa\n")
        manager.check_conf("# made by hand\n" + HWDSL2.replace("left=%defaultroute", "left=%defaultroute\n  authby=rsasig,ecdsa"))

    def test_refuses_a_second_connection(self):
        self.refused(HWDSL2 + "\nconn hidden\n  left=%defaultroute\n  right=%any\n  authby=rsasig\n  auto=add\n")
        self.refused(HWDSL2 + "\nconn ikev2-cp\n  auto=add\n")
        self.refused("conn other\n  auto=add\n" + HWDSL2)
        self.refused(HWDSL2 + "conn %default\n  authby=secret\n")

    def test_refuses_weaker_sign_in(self):
        for line in ("authby=secret", "authby=rsasig,secret", "authby=null", "authby=never", "leftauth=secret", "rightauth=null",
                     "rightauth=eaponly", "rightrsasigkey=0sAwEAAbcd", "leftrsasigkey=%none", 'authby="secret"'):
            self.refused(HWDSL2 + "  " + line + "\n")

    def test_still_refuses_unknown_keys(self):
        self.refused(HWDSL2 + "  leftupdown=/tmp/x\n")
        self.refused(HWDSL2 + "include /etc/other.conf\n")


class OpenBackupTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, manager, "CONF", manager.CONF)
        manager.CONF = os.path.join(tempfile.mkdtemp(), "missing.conf")

    def backup(self, conf, history=None):
        saved = {"user": {"name": "admin", "username": "admin", "password": "0" * 32 + ":" + "0" * 64, "totp": None},
                 "clients": {}, "revoked": []}
        files = {"ipsec.d/cert9.db": b"x", "ipsec.d/key4.db": b"x", "ipsec.d/ikev2.conf": conf.encode(),
                 "data/manager.json": json.dumps(saved).encode(), "data/history.db": history or HistoryFileTest().history_bytes()}
        files["manifest.json"] = json.dumps({"format": 2, "sha256": {n: hashlib.sha256(d).hexdigest() for n, d in files.items()}}).encode()
        return manager.pack(files)

    def test_plain_backup_opens(self):
        files, saved, _ = manager.open_backup(self.backup(HWDSL2), [])
        self.assertEqual(saved["user"]["username"], "admin")

    def test_hidden_connection_is_refused(self):
        with self.assertRaises(manager.Problem) as e:
            manager.open_backup(self.backup(HWDSL2 + "conn hidden\n  authby=secret\n  auto=add\n"), [])
        self.assertEqual(e.exception.code, 400)

    def test_history_with_trigger_is_refused(self):
        bad = HistoryFileTest().history_bytes("CREATE TRIGGER t AFTER INSERT ON events BEGIN DELETE FROM events; END;")
        with self.assertRaises(manager.Problem) as e:
            manager.open_backup(self.backup(HWDSL2, bad), [])
        self.assertIn("damaged", e.exception.message)


class HistoryFileTest(unittest.TestCase):
    def history_bytes(self, extra=""):
        with tempfile.TemporaryDirectory() as d:
            h = manager.History(os.path.join(d, "h.db"))
            h.event("signin", ip="192.0.2.1")
            if extra:
                h.db.executescript(extra)
            data = manager.sqlite_bytes(None, h.db)
            h.db.close()
            return data

    def test_accepts_its_own_history(self):
        manager.check_history(self.history_bytes())

    def test_refuses_triggers_views_and_other_tables(self):
        for extra in ("CREATE TRIGGER t AFTER INSERT ON events BEGIN DELETE FROM connections; END;",
                      "CREATE VIEW v AS SELECT * FROM events;",
                      "CREATE TABLE other(x);",
                      "DROP TABLE photos; CREATE TABLE photos(id TEXT, data BLOB, extra TEXT);"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                manager.check_history(self.history_bytes(extra))

    def test_refuses_garbage(self):
        with self.assertRaises(ValueError):
            manager.check_history(b"not a database" * 100)

    def test_replace_brings_back_missing_tables(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.path.join(d, "old.db")
            db = sqlite3.connect(old)
            db.executescript(manager.SCHEMA + "DROP TABLE photos;")
            db.close()
            h = manager.History(os.path.join(d, "h.db"))
            h.replace(old)
            self.assertIsNone(h.photo("me"))
            h.db.close()


if __name__ == "__main__":
    unittest.main()
