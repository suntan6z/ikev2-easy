#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 Lorenzo Loconsole. See LICENSE and NOTICE.md.
"""ikev2-easy: client manager for an IKEv2 VPN (Libreswan, set up by hwdsl2's scripts or image).

Works on the VPN's certificate store (/etc/ipsec.d) and its control socket. With Docker, both are
shared with the VPN's container, and this program has no access to Docker itself.

  create   = a new client certificate signed by the VPN's CA
  disable  = its serial number goes on the CA's revocation list (CRL)
  enable   = the serial number comes off that list
  delete   = the serial number stays on the list for good, certificate removed
"""
import base64, contextlib, hashlib, hmac, http.server, io, ipaddress, json, mmap, os, plistlib, re, secrets, shutil, signal
import socket, sqlite3, ssl, struct, subprocess, sys, tarfile, tempfile, threading, time, traceback, urllib.error, urllib.request, uuid, zlib
from urllib.parse import parse_qs, quote, urlsplit

DB = "sql:/etc/ipsec.d"
CA = "IKEv2 VPN CA"
CONF = "/etc/ipsec.d/ikev2.conf"
CRL_FILE = "/etc/ipsec.d/revoked.crl"
HOME_CONF = "/etc/ipsec.d/ikev2-easy.conf"
HOME_NET = os.environ.get("HOME_NET", "192.168.1.0/24")      # what clients limited to the home network reach
SOCK = "/run/pluto/pluto.ctl"
DATA = os.environ.get("DATA_DIR", "/data")
WWW = os.environ.get("WWW_DIR", "/app/www")
BIND = os.environ.get("BIND", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))
VERSION = "0.1.2"
MODE = os.environ.get("MODE", "dashboard")                  # "full" = installed together with the VPN
LAN_IP = os.environ.get("LAN_IP", "")                       # only shown in the set-up guide
SETUP_CODE = os.environ.get("SETUP_CODE", "")               # whoever has it may create the admin account
TITLE = os.environ.get("TITLE", "ikev2-easy")
TLS = os.environ.get("TLS", "").strip().lower()             # "self-signed" = HTTPS with a certificate made here
TLS_CERT = os.environ.get("TLS_CERT", "")                   # or your own certificate and key, as PEM files
TLS_KEY = os.environ.get("TLS_KEY", "")
STATE = os.path.join(DATA, "manager.json")
POLL = 2
POLL_IDLE = 6           # while nobody is connected and nobody has the page open
WATCHED = 30            # the page counts as open this long after it last asked for the clients
MAX_PHOTO = 100 * 1024
MAX_REACH = 10          # addresses or ranges per client
LINK_TTL = 300          # a one-time link works for 5 minutes...
LINK_GRACE = 60         # ...and for 1 more minute after it is first opened
SHORT_SESSION = 12 * 3600
LONG_SESSION = 30 * 86400

lock = threading.RLock()            # guards `state`, `live` and `links`
nss_lock = threading.Lock()         # one change to the certificate store at a time
scrypt_slots = threading.Semaphore(2)
change_lock = threading.Lock()      # one create / enable / delete at a time
reserved = set()                    # certificates being made right now
links = {}                          # token -> {client, expires, used}
live = {"ok": False, "updated": 0, "sessions": {}, "watched": 0}
kicked = {}
fails = {}
refresh_due = False
block_due = False                   # the block list, or the rules of what clients may reach, could not be
home_due = False                    # brought up to date: the poll loop tries again


class Problem(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


def log(*a):
    print(time.strftime("%F %T"), *a, flush=True)


def run(args, stdin=None, timeout=30, check=True, env=None):
    p = subprocess.run(args, input=stdin, capture_output=True, text=True, timeout=timeout,
                       env={**os.environ, **(env or {})})
    if check and p.returncode:
        raise RuntimeError("%s failed: %s" % (args[0], (p.stderr or p.stdout).strip()[:300]))
    return p


# ---------------------------------------------------------------- saved state

def load_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {"user": None, "sessions": {}, "clients": {}, "revoked": [], "counters": {}}


state = load_state()


def save():
    with lock:
        tmp = STATE + ".new"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(state, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, STATE)


# ---------------------------------------------------------------- history

KEEP = 90 * 86400       # connections, traffic and activity older than this are deleted
SCHEMA = """
    CREATE TABLE IF NOT EXISTS connections(id INTEGER PRIMARY KEY AUTOINCREMENT, client TEXT, name TEXT, remote TEXT,
        lease TEXT, start INTEGER, last INTEGER, end INTEGER, rx INTEGER, tx INTEGER);
    CREATE INDEX IF NOT EXISTS connections_client ON connections(client, start);
    CREATE TABLE IF NOT EXISTS traffic(client TEXT, hour INTEGER, rx INTEGER, tx INTEGER, PRIMARY KEY(client, hour)) WITHOUT ROWID;
    CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, t INTEGER, kind TEXT, client TEXT, name TEXT,
        detail TEXT, ip TEXT, n INTEGER DEFAULT 1, until INTEGER);
    CREATE TABLE IF NOT EXISTS photos(id TEXT PRIMARY KEY, data BLOB);
"""


class History:
    """Who was connected when, traffic per hour, and what happened. Kept in one SQLite file."""

    def __init__(self, path):
        self.lock = threading.RLock()
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;" + SCHEMA)
        self.resume()

    def resume(self):
        self.pending, self.purged = {}, 0
        # Connections still open when this program stopped go on, if the VPN still has them
        self.open = {(x["client"], x["lease"]): {**dict(x), "missed": 0, "resumed": True, "dirty": False}
                     for x in self.db.execute("SELECT * FROM connections WHERE end IS NULL")}

    def seen(self, c, s, rx, tx, now):
        """One session in one poll. A key renewal replaces the session, but is still the same connection."""
        with self.lock:
            key = (c["id"], s["lease"])
            o = self.open.get(key)
            if o and o.pop("resumed", False) and s["since"] > o["last"] + 5:
                self.close(key)
                o = None
            if o is None:
                o = {"client": c["id"], "name": c["name"], "remote": s["remote"], "lease": s["lease"], "start": s["since"], "rx": 0, "tx": 0}
                o["id"] = self.db.execute("INSERT INTO connections(client,name,remote,lease,start,last,rx,tx) VALUES(?,?,?,?,?,?,0,0)",
                                          (o["client"], o["name"], o["remote"], o["lease"], o["start"], int(now))).lastrowid
                self.open[key] = o
            o.update(remote=s["remote"], last=int(now), missed=-1, dirty=True)
            o["rx"] += rx
            o["tx"] += tx
            if rx or tx:
                p = self.pending.setdefault((c["id"], int(now // 3600) * 3600), [0, 0])
                p[0] += rx
                p[1] += tx
            return o["start"]

    def replace(self, path):
        """Take over the content of another history file."""
        with self.lock:
            src = sqlite3.connect(path)
            src.backup(self.db)
            src.close()
            self.db.executescript(SCHEMA)
            self.resume()

    def photo(self, who, data=None, remove=False):
        """Pictures chosen for clients (by id) and for the admin ("me"). They live here to be in every backup."""
        with self.lock:
            if remove:
                self.db.execute("DELETE FROM photos WHERE id=?", (who,))
            elif data:
                self.db.execute("INSERT OR REPLACE INTO photos VALUES(?,?)", (who, data))
            else:
                x = self.db.execute("SELECT data FROM photos WHERE id=?", (who,)).fetchone()
                return x and x[0]

    def close(self, key):
        o = self.open.pop(key)
        self.db.execute("UPDATE connections SET remote=?, last=?, end=?, rx=?, tx=? WHERE id=?",
                        (o["remote"], o["last"], o["last"], o["rx"], o["tx"], o["id"]))

    def tick(self, now):
        """After every poll: what was not seen twice in a row has ended."""
        with self.lock:
            for key, o in list(self.open.items()):
                o["missed"] += 1
                if o["missed"] >= 2:
                    self.close(key)
            if now - self.purged > 86400:
                self.purged = now
                old = int(now - KEEP)
                self.db.execute("DELETE FROM connections WHERE end < ?", (old,))
                self.db.execute("DELETE FROM traffic WHERE hour < ?", (old,))
                self.db.execute("DELETE FROM events WHERE coalesce(until, t) < ?", (old,))

    def flush(self):
        with self.lock:
            rows, self.pending = self.pending, {}
            dirty = [o for o in self.open.values() if o["dirty"]]
            if not rows and not dirty:
                return
            self.db.execute("BEGIN")
            self.db.executemany("INSERT INTO traffic VALUES(?,?,?,?) ON CONFLICT(client,hour) DO UPDATE SET rx=rx+excluded.rx, tx=tx+excluded.tx",
                                [(k[0], k[1], v[0], v[1]) for k, v in rows.items()])
            for o in dirty:
                o["dirty"] = False
                self.db.execute("UPDATE connections SET remote=?, last=?, rx=?, tx=? WHERE id=?", (o["remote"], o["last"], o["rx"], o["tx"], o["id"]))
            self.db.execute("COMMIT")

    def event(self, kind, c=None, detail="", ip="", n=1, merge=0):
        """merge: repeats of the same thing within this many seconds are counted on one line."""
        now = int(time.time())
        with self.lock:
            if merge:
                x = self.db.execute("SELECT id FROM events WHERE kind=? AND ip=? AND coalesce(until, t) > ? ORDER BY id DESC LIMIT 1",
                                    (kind, ip, now - merge)).fetchone()
                if x:
                    self.db.execute("UPDATE events SET n=n+?, until=? WHERE id=?", (n, now, x["id"]))
                    return
            self.db.execute("INSERT INTO events(t,kind,client,name,detail,ip,n) VALUES(?,?,?,?,?,?,?)",
                            (now, kind, c["id"] if c else "", c["name"] if c else "", detail, ip, n))

    @staticmethod
    def names(rows):
        """Today's name for clients that still exist, else the name at the time."""
        out = []
        for x in rows:
            x = dict(x)
            c = state["clients"].get(x["client"])
            x["exists"] = bool(c)
            x["name"] = c["name"] if c else x["name"]
            out.append(x)
        return out

    def stats(self, since, client):
        self.flush()
        now = int(time.time())
        who, arg = (" AND client=?", [client]) if client else ("", [])
        with self.lock:
            hours = self.db.execute("SELECT hour, sum(rx), sum(tx) FROM traffic WHERE hour >= ?%s GROUP BY hour ORDER BY hour" % who, [since, *arg]).fetchall()
            used = {x[0]: (x[1], x[2]) for x in self.db.execute("SELECT client, sum(rx), sum(tx) FROM traffic WHERE hour >= ?%s GROUP BY client" % who, [since, *arg])}
            conns = self.names(self.db.execute(
                "SELECT client, max(name) name, count(*) count, sum(coalesce(end, ?) - max(start, ?)) seconds FROM connections "
                "WHERE coalesce(end, ?) >= ?%s GROUP BY client" % who, [now, since, now, since, *arg]))
            refused = 0 if client else self.db.execute("SELECT coalesce(sum(n), 0) FROM events WHERE kind='refused' AND coalesce(until, t) >= ?", (since,)).fetchone()[0]
        for x in conns:
            x["rx"], x["tx"] = used.get(x["client"], (0, 0))
        return {"hours": [list(x) for x in hours], "clients": conns, "refused": refused}

    def connections(self, client, before, limit):
        self.flush()
        with self.lock:
            rows = self.db.execute("SELECT id, client, name, remote, lease, start, end, rx, tx FROM connections WHERE id < ? AND (?='' OR client=?) "
                                   "ORDER BY id DESC LIMIT ?", (before, client, client, limit + 1)).fetchall()
        return {"items": self.names(rows[:limit]), "more": len(rows) > limit}

    def events(self, client, before, limit):
        with self.lock:
            rows = self.db.execute("SELECT * FROM events WHERE id < ? AND (?='' OR client=?) ORDER BY id DESC LIMIT ?",
                                   (before, client, client, limit + 1)).fetchall()
        return {"items": self.names(rows[:limit]), "more": len(rows) > limit}

    def clear(self):
        with self.lock:
            self.pending = {}
            self.db.executescript("DELETE FROM connections WHERE end IS NOT NULL; DELETE FROM traffic; DELETE FROM events;")


history = None          # opened in main()


# ---------------------------------------------------------------- certificates

names_seen = {}         # (file, inode, change time, size) -> the server's name in it


def server_name():
    s = os.stat(CONF)
    key = (CONF, s.st_ino, s.st_mtime_ns, s.st_size)
    if key not in names_seen:
        with open(CONF) as f:
            m = re.search(r"^\s*leftid=@?(\S+)", f.read(), re.M)
        if not m:
            raise RuntimeError("no leftid in ikev2.conf")
        names_seen.clear()
        names_seen[key] = m.group(1)
    return names_seen[key]


def cert_names():
    out = run(["certutil", "-L", "-d", DB]).stdout
    names = []
    for line in out.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]{1,64})\s+\S*,\S*,\S*\s*$", line)
        if m:
            names.append(m.group(1))
    return names


def cert_serial(name):
    der = subprocess.run(["certutil", "-L", "-d", DB, "-n", name, "-r"], capture_output=True, timeout=15, check=True).stdout
    p = subprocess.run(["openssl", "x509", "-inform", "DER", "-noout", "-serial", "-startdate"], input=der,
                       capture_output=True, timeout=15, check=True).stdout.decode()
    serial = int(re.search(r"serial=([0-9A-Fa-f]+)", p).group(1), 16)
    start = re.search(r"notBefore=(.+)", p).group(1).replace(" GMT", "")
    import calendar
    return serial, calendar.timegm(time.strptime(start, "%b %d %H:%M:%S %Y"))


def crl_serials():
    """Serial numbers now on the revocation list, or None if there is no list yet."""
    p = run(["crlutil", "-L", "-d", DB, "-n", CA], check=False)
    if p.returncode:
        return None
    found = set()
    for m in re.finditer(r"Serial Number:\s*(?:(\d+) \(0x[0-9a-f]+\)|\n\s*([0-9a-f:]+))", p.stdout):
        found.add(int(m.group(1)) if m.group(1) else int(m.group(2).replace(":", ""), 16))
    return found


def wanted_blocked():
    with lock:
        return {c["serial"] for c in state["clients"].values() if not c["enabled"]} | set(state["revoked"])


def write_crl(mode, script):
    """Change the list, and keep a copy in a file whose address is stored with it.

    The VPN keeps its own cached copy of the list for minutes. It only drops that copy at once
    after `ipsec crls` has downloaded the list from its address, which may be a local file.
    """
    new = CRL_FILE + ".new"
    if os.path.exists(new):
        os.remove(new)      # crlutil does not shorten a file that is already there
    with tempfile.NamedTemporaryFile("w") as f:
        f.write(script)
        f.flush()
        args = ["-c", f.name] if mode == "-G" else []
        p = run(["crlutil", mode, "-d", DB, "-n", CA, "-u", "file://" + CRL_FILE, "-o", new, *args],
                stdin=None if mode == "-G" else script, check=False)
    if p.returncode == 0 and os.path.exists(new):
        os.replace(new, CRL_FILE)


def refresh_vpn():
    """Make the running VPN use the list now. If it misses it, the poll loop tries again."""
    global refresh_due
    refresh_due = False
    if not os.path.exists(CRL_FILE):
        return
    try:
        p = run(["ipsec", "whack", "--ctlsocket", SOCK, "--fetchcrls"], check=False, timeout=10)
        refresh_due = "imported CRL" not in p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        refresh_due = True
    if refresh_due:
        log("the VPN did not confirm the new block list, trying again")


def apply_blocklist(fresh=False):
    """Make the revocation list match the saved state, then tell the VPN. Verified, retried.

    fresh: start a new list, dated now, because the VPN ignores one older than what it has seen.
    """
    global block_due
    with nss_lock:
        block_due = False       # first, so that a change made meanwhile is not forgotten
        try:
            update_blocklist(fresh)
        except Exception:
            block_due = True
            raise


def update_blocklist(fresh):
    fresh = fresh and run(["crlutil", "-D", "-d", DB, "-n", CA], check=False).returncode == 0
    for _ in range(6):
        want, have = wanted_blocked(), crl_serials()
        if have == want or (have is None and not want and not fresh):
            break
        if have is None:
            write_crl("-G", "")
        else:
            now = time.strftime("%Y%m%d%H%M%SZ", time.gmtime())
            script = "".join("addcert %d %s\n" % (s, now) for s in sorted(want - have))
            script += "".join("rmcert %d\n" % s for s in sorted(have - want))
            write_crl("-M", script)
        # A list is only replaced by one dated at least a second later
        if crl_serials() != want:
            time.sleep(1.1)
    else:
        raise RuntimeError("the block list could not be updated")
    refresh_vpn()


def create_cert(name):
    used = wanted_blocked() | {c["serial"] for c in state["clients"].values()}
    serial = next(s for s in iter(lambda: secrets.randbelow(2**31 - 2) + 1, None) if s not in used)
    with nss_lock, tempfile.TemporaryDirectory() as d:
        noise = os.path.join(d, "noise")
        with open(noise, "wb") as f:
            f.write(os.urandom(2048))
        run(["certutil", "-z", noise, "-S", "-c", CA, "-n", name, "-s", "O=IKEv2 VPN,CN=" + name, "-m", str(serial),
             "-k", "rsa", "-g", "3072", "-v", "120", "-d", DB, "-t", ",,",
             "--keyUsage", "digitalSignature,keyEncipherment", "--extKeyUsage", "serverAuth,clientAuth", "-8", name],
            timeout=60)
    got, _ = cert_serial(name)
    return got


def delete_cert(name):
    with nss_lock:
        run(["certutil", "-F", "-d", DB, "-n", name], check=False)
        run(["certutil", "-D", "-d", DB, "-n", name], check=False)
        # Profiles the VPN image itself exported for this client, if any
        for ext in ("p12", "mobileconfig", "sswan"):
            try:
                os.remove("/etc/ipsec.d/%s.%s" % (name, ext))
            except FileNotFoundError:
                pass
    if name in cert_names():
        raise RuntimeError("certificate %s could not be removed" % name)


def export_p12(name, password):
    """The client's key and certificate as PKCS#12, in the old encryption every device can read."""
    with nss_lock, tempfile.TemporaryDirectory() as d:
        p = lambda n: os.path.join(d, n)
        env = {"PA": secrets.token_urlsafe(24), "PB": password}
        with open(p("pw"), "w") as f:
            f.write(env["PA"])
        run(["pk12util", "-d", DB, "-n", name, "-w", p("pw"), "-o", p("a.p12")])
        base = ["openssl", "pkcs12", "-in", p("a.p12"), "-passin", "env:PA"]
        run(base + ["-cacerts", "-nokeys", "-out", p("ca.crt")], env=env)
        run(base + ["-clcerts", "-nokeys", "-out", p("c.crt")], env=env)
        run(base + ["-nocerts", "-passout", "env:PA", "-out", p("c.key")], env=env)
        pem = "".join(open(p(n)).read() for n in ("c.key", "c.crt", "ca.crt"))
        with open(p("all.pem"), "w") as f:
            f.write(pem)
        out = ["openssl", "pkcs12", "-export", "-in", p("all.pem"), "-out", p("b.p12"), "-name", name,
               "-keypbe", "PBE-SHA1-3DES", "-certpbe", "PBE-SHA1-3DES", "-passin", "env:PA", "-passout", "env:PB"]
        if run(out + ["-legacy"], env=env, check=False).returncode:
            run(out, env=env)
        with open(p("b.p12"), "rb") as f:
            return f.read()


def ca_der():
    return subprocess.run(["certutil", "-L", "-d", DB, "-n", CA, "-r"], capture_output=True, timeout=15, check=True).stdout


def profile_apple(c):
    host, cert = server_name(), c["cert"]
    # Fixed ids, so installing a newer copy replaces the old profile instead of adding a second one
    uid = lambda part: str(uuid.uuid5(uuid.NAMESPACE_DNS, "%s.%s.%s" % (part, c["id"], host))).upper()
    pw = secrets.token_urlsafe(18)
    sa = {"DiffieHellmanGroup": 19, "EncryptionAlgorithm": "AES-256-GCM", "LifeTimeInMinutes": 1410}
    vpn = {
        "PayloadType": "com.apple.vpn.managed", "PayloadVersion": 1, "PayloadUUID": uid("vpn"),
        "PayloadIdentifier": "com.apple.vpn.managed." + uid("vpn"), "PayloadDisplayName": "VPN", "PayloadOrganization": TITLE,
        "PayloadDescription": "Configures VPN settings", "UserDefinedName": c["vpn"], "VPNType": "IKEv2",
        "IPv4": {"OverridePrimary": 1}, "Proxies": {"HTTPEnable": 0, "HTTPSEnable": 0},
        "IKEv2": {
            "AuthenticationMethod": "Certificate", "PayloadCertificateUUID": uid("p12"),
            "RemoteAddress": host, "RemoteIdentifier": host, "LocalIdentifier": cert,
            "ChildSecurityAssociationParameters": dict(sa),
            "IKESecurityAssociationParameters": {**sa, "IntegrityAlgorithm": "SHA2-256"},
            "DeadPeerDetectionRate": "Medium", "DisableRedirect": True, "EnableCertificateRevocationCheck": 0,
            "EnablePFS": 0, "OnDemandEnabled": 0, "UseConfigurationAttributeInternalIPSubnet": 0,
        },
    }
    if c.get("auto"):
        vpn["IKEv2"]["OnDemandEnabled"] = 1
        vpn["IKEv2"]["OnDemandRules"] = [
            {"InterfaceTypeMatch": "WiFi", "SSIDMatch": c["wifi"], "Action": "Disconnect"},
            # A cable says nothing about where a Mac is, so leave the VPN as it was
            *([{"InterfaceTypeMatch": "Ethernet", "Action": "Ignore"}] if c.get("device") == "mac" else []),
            {"Action": "Connect"},
        ]
    p12 = {
        "PayloadType": "com.apple.security.pkcs12", "PayloadVersion": 1, "PayloadUUID": uid("p12"),
        "PayloadIdentifier": "com.apple.security.pkcs12." + uid("p12"), "PayloadDisplayName": cert,
        "PayloadDescription": "Adds this device's certificate", "PayloadCertificateFileName": cert,
        "Password": pw, "PayloadContent": export_p12(cert, pw),
    }
    ca = {
        "PayloadType": "com.apple.security.root", "PayloadVersion": 1, "PayloadUUID": uid("ca"),
        "PayloadIdentifier": "com.apple.security.root." + uid("ca"),
        "PayloadDisplayName": "Certificate Authority (CA)", "PayloadDescription": "Adds the VPN's root certificate",
        "PayloadCertificateFileName": "ikev2vpnca", "PayloadContent": ca_der(),
    }
    return plistlib.dumps({
        "PayloadType": "Configuration", "PayloadVersion": 1, "PayloadUUID": uid("profile"),
        "PayloadIdentifier": "com.apple.vpn.managed." + uid("profile"), "PayloadRemovalDisallowed": False,
        "PayloadDisplayName": c["vpn"], "PayloadOrganization": TITLE, "PayloadContent": [vpn, p12, ca],
    })


def profile_android(c):
    host = server_name()
    return json.dumps({
        "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "android.%s.%s" % (c["id"], host))),
        "name": c["vpn"], "type": "ikev2-cert", "remote": {"addr": host},
        "local": {"p12": base64.b64encode(export_p12(c["cert"], "")).decode(), "rsa-pss": "true"},
        "ike-proposal": "aes256-sha256-modp2048", "esp-proposal": "aes128gcm16",
    }, indent=2).encode()


# Drawings to choose from besides one for each device
MORE_ART = ("iphone-home", "ipad-home")
# Which profile a device takes. Empty = made before this was asked
DEVICES = {"": None, "iphone": "apple", "ipad": "apple", "android": "android", "tablet": "android", "mac": "apple", "windows": "windows", "linux": "windows",
           "other": None}     # None = depends on what it runs
PROFILES = {
    "apple": (profile_apple, "mobileconfig", "application/x-apple-aspen-config"),
    "android": (profile_android, "sswan", "application/vnd.strongswan.profile"),
    "windows": (lambda c: export_p12(c["cert"], ""), "p12", "application/x-pkcs12"),
}


# ---------------------------------------------------------------- home network only

def reachable(c):
    """The networks this client's VPN leads to; None = everything."""
    kind = c.get("traffic", "all")
    if kind == "home":
        return [HOME_NET]
    if kind == "some":
        return list(c.get("reach") or [])
    return None


def clean_lan(v):
    return bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", v))


def clean_reach(v):
    """Addresses and networks, as the administrator typed them."""
    if not isinstance(v, list) or len(v) > 50:
        raise Problem(400, "Not valid.")
    out = []
    for x in v:
        x = str(x).strip()
        if not x:
            continue
        try:
            n = ipaddress.IPv4Network(x, strict=False)
        except ValueError:
            raise Problem(400, "“%s” is not an address. Use one like 192.168.1.20, or a range like 192.168.1.0/28." % x[:40])
        if n.prefixlen < 8:
            raise Problem(400, "The range %s is too large." % n)
        out.append(n)
    out = [str(n) for n in ipaddress.collapse_addresses(out)]
    if len(out) > MAX_REACH:
        raise Problem(400, "At most %d addresses or ranges." % MAX_REACH)
    return out


def home_rules():
    """One copy of the VPN's own connection per client that may not reach everything, offering just its networks.

    The VPN picks the rule that names the device, so it decides what the device may send through it and
    the profile stays the same. Two rules each, because devices give their name in two ways.
    """
    with open(CONF) as f:
        body = re.search(r"^conn ikev2-cp\n((?:[ \t]+.*\n?|\n)+)", f.read(), re.M).group(1)
    body = body.strip("\n")
    rules = {}
    with lock:
        for c in state["clients"].values():
            nets = reachable(c)
            if nets:
                mine = re.sub(r"(?m)^\s*leftsubnet=.*", "  leftsubnet=" + ",".join(nets), body)
                # A name server the device cannot reach would leave it without names: then it keeps its own
                mine = re.sub(r"(?m)^\s*modecfgdns=(.*)\n?", lambda m: dns_within(m.group(1), nets), mine).rstrip("\n")
                for n, ident in (("1", "@" + c["cert"]), ("2", "CN=%s, O=IKEv2 VPN" % c["cert"])):
                    rules["ikev2-home-%s-%s" % (c["id"], n)] = re.sub(r"(?m)^\s*rightid=.*", lambda _: '  rightid="%s"' % ident, mine)
    return rules


def dns_within(value, nets):
    nets = [ipaddress.ip_network(n) for n in nets]
    keep = [a for a in re.split(r"[\s,\"]+", value) if re.fullmatch(r"[\d.]+", a) and any(ipaddress.ip_address(a) in n for n in nets)]
    return '  modecfgdns="%s"\n' % " ".join(keep) if len(keep) > 1 else "  modecfgdns=%s\n" % keep[0] if keep else ""


def apply_home(running=True):
    """Save the rules (the VPN reads them when it starts) and load what changed into the running VPN. If that fails, it is tried again."""
    global home_due
    home_due = False
    try:
        load_home(running)
    except Exception:
        home_due = True
        raise


def load_home(running):
    global home_due
    rules = home_rules()
    text = "".join("conn %s\n%s\n\n" % r for r in rules.items())
    try:
        with open(HOME_CONF) as f:
            saved = f.read()
    except FileNotFoundError:
        saved = ""
    old = dict(re.findall(r"^conn (\S+)\n((?:[ \t]+.*\n)+)", saved, re.M))
    if text != saved:
        with open(HOME_CONF + ".new", "w") as f:
            f.write(text)
        os.replace(HOME_CONF + ".new", HOME_CONF)
    if not running:
        return
    whack = ["ipsec", "whack", "--ctlsocket", SOCK]

    def loaded():
        p = run(whack + ["--status"], check=False, timeout=10)
        here = re.search(r'^"ikev2-cp": \S+===([0-9.]+)', p.stdout, re.M)
        return here and here.group(1), set(re.findall(r'^"(ikev2-home-[0-9a-f]{12}-[12])": \S+===', p.stdout, re.M))
    address, live_rules = loaded()
    if not address:
        home_due = True         # it may have been starting, and have read the file just before it changed
        return log("the VPN is not running; it will read the rules of what each client may reach when it starts")
    keep = {n for n in live_rules if n in rules and old.get(n, "").strip() == rules[n].strip()}
    for n in live_rules - keep:
        try:
            run(whack + ["--name", n, "--delete"], check=False, timeout=5)
        except subprocess.TimeoutExpired:
            pass
    with tempfile.NamedTemporaryFile("w", suffix=".conf") as f:
        # %defaultroute would be this container's address, not the VPN's
        f.write(text.replace("left=%defaultroute", "left=" + address))
        f.flush()
        for n in sorted(set(rules) - keep):
            run(["ipsec", "addconn", "--config", f.name, "--ctlsocket", SOCK, n], check=False, timeout=10)
    if loaded()[1] != set(rules):
        raise RuntimeError("the VPN did not take the rules of what each client may reach")


# ---------------------------------------------------------------- the running VPN

LINE = re.compile(r'^#(\d+): "ikev2-(?:cp|home-[0-9a-f]{12}-[12])"\S* ([0-9a-fA-F.:]+?),.*?add_time=(\d+), inBytes=(\d+), outBytes=(\d+),.*?id=\'([^\']*)\'(?:.*?lease=([0-9.]+))?')


def read_sessions():
    p = run(["ipsec", "whack", "--ctlsocket", SOCK, "--trafficstatus"], check=False, timeout=8)
    if p.returncode:
        return None
    out = []
    for line in p.stdout.splitlines():
        m = LINE.match(line.strip())
        if not m:
            continue
        ident = m.group(6)
        cn = re.search(r"CN=([^,]+)", ident)
        out.append({"rule": line.split('"')[1], "state": m.group(1), "remote": m.group(2), "since": int(m.group(3)), "rx": int(m.group(4)),
                    "tx": int(m.group(5)), "cert": cn.group(1).strip() if cn else ident.lstrip("@"), "lease": m.group(7) or ""})
    return out


def read_refused():
    """How many devices the VPN has turned away since it started (it does not say which)."""
    p = run(["ipsec", "whack", "--ctlsocket", SOCK, "--globalstatus"], check=False, timeout=8)
    m = re.search(r"^total\.ikev2\.sent\.notifies\.error\.AUTHENTICATION_FAILED=(\d+)", p.stdout, re.M)
    return int(m.group(1)) if m else 0 if p.returncode == 0 else None


def kick(number):
    """Disconnect one session. A device that vanished never answers, so do not wait for it."""
    if time.time() - kicked.get(number, 0) < 30:
        return
    kicked[number] = time.time()
    try:
        run(["ipsec", "whack", "--ctlsocket", SOCK, "--deletestate", number], check=False, timeout=2)
    except subprocess.TimeoutExpired:
        pass


def sync_certs():
    """Adopt certificates made outside this page (the VPN's first client, ikev2.sh --addclient)."""
    known = {c["cert"] for c in state["clients"].values()}
    added = False
    for name in cert_names():
        if name in known or name in reserved:
            continue
        serial, created = cert_serial(name)
        with lock:
            if serial in state["revoked"] or any(c["cert"] == name for c in state["clients"].values()):
                continue
            cid = uuid.uuid4().hex[:12]
            blocked = serial in (crl_serials() or set())
            state["clients"][cid] = new_client(cid, name, name, serial, created, None, not blocked)
            added = True
            log("found client", name)
    if added:
        save()


def new_client(cid, name, cert, serial, created, expires, enabled=True, vpn=""):
    # vpn = what the connection is called on the device; chosen by the admin, so empty until then
    return {"id": cid, "name": name, "vpn": vpn, "cert": cert, "serial": serial, "created": created, "expires": expires,
            "device": "", "traffic": "all", "reach": [], "auto": False, "wifi": [], "avatar": "", "enabled": enabled, "rx": 0, "tx": 0, "last_seen": 0, "last_ip": "", "last_lease": ""}


def catch_up(prev, now, running):
    """Try again what could not be brought up to date: a block that does not work must not go unnoticed."""
    if not (block_due or (home_due and running)) or now < prev.get("retry", 0) or not change_lock.acquire(blocking=False):
        return
    try:
        for due, what in ((block_due, apply_blocklist), (home_due and running, apply_home)):
            if due:
                try:
                    what()
                except Exception as e:
                    log("not up to date yet, trying again:", e)
    finally:
        change_lock.release()
    prev["retry"] = now + 30


def too_free(c, s):
    """Whether a client that may not reach everything got in by another rule than its own."""
    return reachable(c) is not None and s["rule"] not in ("ikev2-home-%s-1" % c["id"], "ikev2-home-%s-2" % c["id"])


def expire(prev, now):
    global block_due
    expired = []
    with lock:
        for c in state["clients"].values():
            if c["enabled"] and c["expires"] and c["expires"] <= now:
                c["enabled"] = False
                expired.append(c)
    if expired:
        block_due = True
        prev["retry"] = 0
        save()
        for c in expired:
            log("client expired:", c["name"])
            history.event("client.expired", c)


def poll_once(prev):
    now = time.time()
    expire(prev, now)
    sessions = read_sessions()
    catch_up(prev, now, sessions is not None)
    if sessions is None:
        with lock:
            live["ok"] = False
            live["updated"] = now
        history.tick(now)
        prev["down"] = prev.get("down", 0) + 1
        if prev["down"] == 3 and "t" in prev:
            history.event("vpn.down")
        return prev
    if prev.pop("down", 0) >= 3 and "t" in prev:
        history.event("vpn.up")
    by_cert = {c["cert"]: c for c in state["clients"].values()}
    if any(s["cert"] not in by_cert for s in sessions) and time.time() - prev.get("sync", 0) > 20:
        prev["sync"] = time.time()
        with nss_lock:
            sync_certs()
        by_cert = {c["cert"]: c for c in state["clients"].values()}
    merged, counters, drop = {}, {}, []
    dt = max(0.5, now - prev.get("t", now - POLL))
    with lock:
        for s in sessions:
            key = "%s.%s" % (s["state"], s["since"])
            c = by_cert.get(s["cert"])
            if c is None or not c["enabled"]:
                drop.append(s["state"])
                if c is None:
                    continue
            elif too_free(c, s):
                drop.append(s["state"])
                if now - prev.setdefault("free", {}).get(c["id"], 0) > 3600:
                    prev["free"][c["id"]] = now
                    log("disconnected, because the VPN did not limit what it may reach:", c["name"])
                    history.event("client.unlimited", c, ip=s["remote"])
            old = state["counters"].get(key, [0, 0])
            drx, dtx = max(0, s["rx"] - old[0]), max(0, s["tx"] - old[1])
            counters[key] = [s["rx"], s["tx"]]
            c["rx"] += drx
            c["tx"] += dtx
            c["last_seen"], c["last_ip"], c["last_lease"] = int(now), s["remote"], s["lease"]
            since = history.seen(c, s, drx, dtx, now)
            prev["dirty"] = True
            m = merged.setdefault(c["id"], {"since": since, "remote": s["remote"], "lease": s["lease"], "rate_rx": 0, "rate_tx": 0})
            if since >= m["since"]:
                m["remote"], m["lease"] = s["remote"], s["lease"]
            m["since"] = min(m["since"], since)
            first = "t" not in prev
            m["rate_rx"] += 0 if first else drx / dt
            m["rate_tx"] += 0 if first else dtx / dt
        state["counters"] = counters
        live.update(ok=True, updated=now, sessions=merged)
    history.tick(now)
    for n in drop:
        kick(n)
    if now - prev.get("refused_at", 0) > 10:
        prev["refused_at"] = now
        n = read_refused()
        if n is not None:
            # Remembered across a restart of this page, but not of the VPN, which counts from zero again
            vpn, before = socket_id(), state.get("refused") or ["", 0]
            if before[0] == vpn and n > before[1]:
                history.event("refused", n=n - before[1], merge=3600)
            with lock:
                state["refused"] = [vpn, n]
    if refresh_due and now - prev.get("refresh", 0) > 10:
        prev["refresh"] = now
        with nss_lock:
            refresh_vpn()
    prev["t"] = now
    if now - prev.get("saved", 0) > 60:
        prev["saved"] = now
        if prev.pop("dirty", False):    # nothing to write while nobody is connected, so disks can sleep
            save()
            history.flush()
    return prev


# ---------------------------------------------------------------- where connections come from

# Off until the administrator turns it on. Then a free database is downloaded, and addresses are
# looked up in it on this server: they are never sent to anybody.
GEO_DIR = os.path.join(DATA, "geo")
GEO_FROM = "https://download.db-ip.com/free/dbip-%s-lite-%s.mmdb.gz"     # by DB-IP, CC BY 4.0: the page links back
GEO_MAX = {"city": 600 * 2**20, "asn": 80 * 2**20}                       # unpacked
LOCAL = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8", "169.254.0.0/16", "fc00::/7", "fe80::/10", "::1/128")]
geo = {"busy": False, "error": "", "got": 0, "size": 0, "again": 0}
geo_files = {}          # "city" and "asn" -> Mmdb
geo_seen = {}           # address -> answer


class Mmdb:
    """Reads one address from a file in the MaxMind DB format (maxmind.github.io/MaxMind-DB)."""
    MARK = b"\xab\xcd\xefMaxMind.com"

    def __init__(self, path):
        with open(path, "rb") as f:
            self.b = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        at = self.b.rfind(self.MARK)
        if at < 0:
            raise ValueError("not a location database")
        self.base = at + len(self.MARK)
        meta = self.value(self.base)[0]
        self.nodes, self.bits, self.v6 = meta["node_count"], meta["record_size"], meta["ip_version"] == 6
        if self.bits not in (24, 28, 32):
            raise ValueError("unknown record size")
        self.tree = self.nodes * self.bits // 4
        self.base = self.tree + 16

    def number(self, pos, n):
        return int.from_bytes(self.b[pos:pos + n], "big")

    def value(self, pos):
        """The value at this position, and the position after it."""
        ctrl = self.b[pos]
        pos, kind, n = pos + 1, ctrl >> 5, ctrl & 31
        if kind == 1:
            size = (n >> 3) + 1
            at = self.number(pos, size)
            if size < 4:
                at += ((n & 7) << (8 * size)) + (0, 2048, 526336)[size - 1]
            return self.value(self.base + at)[0], pos + size
        if kind == 0:
            kind, pos = 7 + self.b[pos], pos + 1
        if n > 28:
            size = n - 28
            n, pos = (29, 285, 65821)[size - 1] + self.number(pos, size), pos + size
        if kind == 7:
            out = {}
            for _ in range(n):
                k, pos = self.value(pos)
                out[k], pos = self.value(pos)
            return out, pos
        if kind == 11:
            out = []
            for _ in range(n):
                v, pos = self.value(pos)
                out.append(v)
            return out, pos
        if kind == 14:
            return bool(n), pos
        raw = self.b[pos:pos + n]
        if kind == 2:
            return raw.decode(errors="replace"), pos + n
        if kind in (3, 15):
            return struct.unpack(">d" if kind == 3 else ">f", raw)[0], pos + n
        if kind in (5, 6, 8, 9, 10):
            return int.from_bytes(raw, "big"), pos + n
        return raw, pos + n

    def find(self, ip):
        if ip.version == 6 and not self.v6:
            return None
        width, node, step = 128 if self.v6 else 32, 0, self.bits // 4
        for i in range(width - 1, -1, -1):
            right, at = int(ip) >> i & 1, node * step
            if self.bits == 28:
                mid = self.b[at + 3]
                node = ((mid & 15 if right else mid >> 4) << 24) | self.number(at + 4 * right, 3)
            else:
                node = self.number(at + right * step // 2, step // 2)
            if node >= self.nodes:
                break
        return self.value(self.tree + node - self.nodes)[0] if node > self.nodes else None


def geo_on():
    return bool((state.get("geo") or {}).get("on"))


def where(address):
    """{"country": "IT", "city": "Milan", "region": "Lombardy", "net": "Example Telecom", "asn": 64500}, as far as known."""
    if not address or not geo_on():
        return None
    if address not in geo_seen:
        if len(geo_seen) > 5000:
            geo_seen.clear()
        files, out = dict(geo_files), {}
        try:
            ip = ipaddress.ip_address(address)
            ip = getattr(ip, "ipv4_mapped", None) or ip
            if any(ip in n for n in LOCAL if n.version == ip.version):
                out = {"local": True}
            elif not files:
                return None
            else:
                name = lambda x: str(((x or {}).get("names") or {}).get("en") or "")
                a = files["city"].find(ip) or {}
                b = files["asn"].find(ip) or {}
                code = str((a.get("country") or {}).get("iso_code") or "")
                out = {"country": code if re.fullmatch("[A-Z]{2}", code) and code != "ZZ" else "", "city": name(a.get("city")), "region": name((a.get("subdivisions") or [{}])[0]),
                       "net": str(b.get("autonomous_system_organization") or ""), "asn": b.get("autonomous_system_number")}
        except Exception as e:      # a lookup must never stop the list of clients
            log("location:", repr(e)[:200])
        geo_seen[address] = {k: v for k, v in out.items() if v} or None
    return geo_seen[address]


def geo_open():
    """Uses the files on disk, if they are there."""
    fresh = {k: Mmdb(os.path.join(GEO_DIR, k + ".mmdb")) for k in GEO_MAX}
    geo_files.update(fresh)
    geo_seen.clear()


def geo_fetch(kind, month, path):
    with urllib.request.urlopen(urllib.request.Request(GEO_FROM % (kind, month), headers={"User-Agent": "ikev2-easy"}), timeout=30) as r, open(path, "wb") as f:
        if urlsplit(r.url).scheme != urlsplit(GEO_FROM).scheme:
            raise ValueError("sent to an address that is not encrypted")
        geo["size"] += int(r.headers.get("Content-Length") or 0)
        z, left = zlib.decompressobj(31), GEO_MAX[kind]
        while True:
            part = r.read(256 * 1024)
            if not part:
                break
            geo["got"] += len(part)
            while part:
                out = z.decompress(part, 4 * 2**20)
                part, left = z.unconsumed_tail, left - len(out)
                if left < 0:
                    raise ValueError("larger than expected")
                f.write(out)
        if not z.eof:
            raise ValueError("the download stopped early")
    if not Mmdb(path).find(ipaddress.ip_address("8.8.8.8")):
        raise ValueError("the file does not have the expected content")


def geo_download():
    try:
        os.makedirs(GEO_DIR, exist_ok=True)
        if shutil.disk_usage(GEO_DIR).free < 500 * 2**20:
            raise ValueError("less than 500 MB of disk space is free")
        t = time.gmtime()
        months = ["%d-%02d" % (t.tm_year, t.tm_mon), "%d-%02d" % ((t.tm_year, t.tm_mon - 1) if t.tm_mon > 1 else (t.tm_year - 1, 12))]
        for month in months:
            try:
                geo.update(got=0, size=0)
                for kind in ("asn", "city"):
                    geo_fetch(kind, month, os.path.join(GEO_DIR, kind + ".new"))
                break
            except urllib.error.HTTPError as e:
                if e.code != 404 or month == months[-1]:      # early in a month, the new one may not be there yet
                    raise
        with lock:
            if not geo_on():        # turned off meanwhile
                return
            for kind in GEO_MAX:
                os.replace(os.path.join(GEO_DIR, kind + ".new"), os.path.join(GEO_DIR, kind + ".mmdb"))
            geo_open()
            state["geo"]["month"], geo["error"] = month, ""
        save()
        log("location database of", month, "is ready")
    except Exception as e:
        geo["error"] = "The location database could not be downloaded: %s." % (str(getattr(e, "reason", "") or e)[:150] or type(e).__name__)
        geo["again"] = time.time() + 6 * 3600
        log(geo["error"])
    finally:
        with lock:
            for kind in GEO_MAX:
                try:
                    os.remove(os.path.join(GEO_DIR, kind + ".new"))
                except FileNotFoundError:
                    pass
            geo["busy"] = False


def geo_start():
    with lock:
        if geo["busy"]:
            return
        geo.update(busy=True, error="", got=0, size=0)
    threading.Thread(target=geo_download, daemon=True).start()


def geo_renew():
    """Once a month, or when the files are missing, for example after a restore."""
    if not geo_on() or geo["busy"] or time.time() < geo["again"]:
        return
    if not geo_files:
        try:
            return geo_open()
        except Exception:
            return geo_start()
    if time.gmtime().tm_mday > 1 and state["geo"].get("month", "") < time.strftime("%Y-%m", time.gmtime()):
        geo["again"] = time.time() + 86400      # last month's again? then look tomorrow
        geo_start()


def geo_switch(on):
    with lock:
        state["geo"] = {"on": on, "month": (state.get("geo") or {}).get("month", "") if on else ""}
        geo.update(error="", again=0)
        geo_seen.clear()
        if not on:
            geo_files.clear()
            for kind in GEO_MAX:
                try:
                    os.remove(os.path.join(GEO_DIR, kind + ".mmdb"))
                except FileNotFoundError:
                    pass
    save()
    if on:
        geo_renew()


def geo_view():
    return {"on": geo_on(), "ready": geo_on() and bool(geo_files), "busy": geo["busy"], "error": geo["error"], "month": (state.get("geo") or {}).get("month", ""), "got": geo["got"], "size": geo["size"]}


def poll_wait():
    """Slower while there is nothing to watch: each poll starts a program. A new session is still seen within seconds."""
    busy = live["sessions"] or time.time() - live["watched"] < WATCHED or block_due or home_due or refresh_due
    return POLL if busy else POLL_IDLE


def poller():
    prev = {}
    while True:
        try:
            prev = poll_once(prev)
            geo_renew()
        except Exception:
            log("poll failed:", traceback.format_exc(limit=3))
        time.sleep(poll_wait())


# ---------------------------------------------------------------- clients

def clean_name(v, what="name"):
    v = re.sub(r"[\x00-\x1f\x7f]", "", str(v or "")).strip()
    if not v or len(v) > 64:
        raise Problem(400, "Enter a %s of 1 to 64 characters." % what)
    return v


def clean_expiry(v, must_be_future=True):
    if v in (None, "", 0):
        return None
    try:
        v = int(v)
    except (TypeError, ValueError):
        raise Problem(400, "That expiry date is not valid.")
    if must_be_future and v <= time.time():
        raise Problem(400, "The expiry date must be in the future.")
    return v


def people():
    """Pictures for the admin's account (Fluent Emoji, see NOTICE.md)."""
    try:
        return sorted(n[:-4] for n in os.listdir(os.path.join(WWW, "people")) if re.fullmatch(r"[a-z0-9-]+\.jpg", n))
    except FileNotFoundError:
        return []


def tidy_devices():
    """Kinds of device that this version no longer has (also in an older backup) become "other"."""
    with lock:
        for c in state["clients"].values():
            if c.get("device", "") not in DEVICES:
                c["device"] = "other"
            if c.get("avatar", "").startswith("art:") and c["avatar"][4:] not in (*DEVICES, *MORE_ART):
                c["avatar"] = ""
        u = state["user"]
        if u and u.get("avatar", "") and not u["avatar"].startswith("photo:") and u["avatar"][7:] not in people():
            u["avatar"] = ""


def clean_options(body, c):
    """Device, what goes through the VPN, and automatic connection; what a device cannot do is switched off."""
    o = {"device": c.get("device", ""), "traffic": c.get("traffic", "all"), "reach": c.get("reach", []), "auto": c.get("auto", False), "wifi": c.get("wifi", [])}
    o.update({k: body[k] for k in o if k in body})
    if not isinstance(o["device"], str) or o["device"] not in DEVICES or o["traffic"] not in ("all", "home", "some") or not isinstance(o["wifi"], list):
        raise Problem(400, "Not valid.")
    o["wifi"] = list(dict.fromkeys(w for w in (re.sub(r"[\x00-\x1f\x7f]", "", str(w)).strip() for w in o["wifi"]) if w))
    if len(o["wifi"]) > 10 or any(len(w.encode()) > 32 for w in o["wifi"]):
        raise Problem(400, "A Wi-Fi name has at most 32 characters.")
    o["auto"] = bool(o["auto"]) and o["device"] in ("iphone", "ipad", "mac")
    if o["device"] == "windows":
        o["traffic"] = "all"        # Windows decides this itself
    o["reach"] = clean_reach(o["reach"]) if o["traffic"] == "some" else []
    if o["traffic"] == "some" and not o["reach"]:
        raise Problem(400, "Enter at least one address this device may reach.")
    if o["auto"] and not o["wifi"]:
        raise Problem(400, "Enter the name of your home Wi-Fi.")
    return o


def client_or_404(cid):
    c = state["clients"].get(cid)
    if not c:
        raise Problem(404, "This client no longer exists.")
    return c


def add_client(body):
    name, vpn = clean_name(body.get("name")), clean_name(body.get("vpnName"), "VPN name")
    expires, options = clean_expiry(body.get("expiresAt")), clean_options(body, {})
    with lock:
        if any(c["name"].lower() == name.lower() for c in state["clients"].values()):
            raise Problem(409, "There is already a client with this name.")
    import unicodedata
    slug = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^A-Za-z0-9_]+", "-", re.sub(r"['’]", "", slug)).strip("-_")[:48] or "client"
    taken = {n.lower() for n in cert_names()} | {c["cert"].lower() for c in state["clients"].values()}
    cert, n = slug, 2
    while cert.lower() in taken:
        cert, n = "%s-%d" % (slug, n), n + 1
    reserved.add(cert)
    try:
        serial = create_cert(cert)
        cid = uuid.uuid4().hex[:12]
        with lock:
            state["clients"][cid] = new_client(cid, name, cert, serial, int(time.time()), expires, vpn=vpn)
            state["clients"][cid].update(options)
            state["vpn_name"] = vpn     # suggested for the next client
            state["wifi"] = options["wifi"] or state.get("wifi", [])
    finally:
        reserved.discard(cert)
    save()
    if options["traffic"] != "all":
        try:
            apply_home()
        except Exception:
            remove_clients([cid])
            raise
    log("client created:", name)
    history.event("client.created", state["clients"][cid])
    return cid


def set_enabled(ids, enabled):
    changed = []
    with lock:
        picked = [client_or_404(i) for i in ids]
        if enabled and any(c["expires"] and c["expires"] <= time.time() for c in picked):
            raise Problem(400, "This client has expired. Change its expiry date first.")
        for c in picked:
            if c["enabled"] != enabled:
                c["enabled"] = enabled
                changed.append(c)
                for t in [t for t, l in links.items() if l["client"] == c["id"] and not enabled]:
                    del links[t]
    if not changed:
        return
    save()
    try:
        apply_blocklist()
    except Exception:
        with lock:
            for c in changed:
                c["enabled"] = not enabled
        save()
        raise
    if not enabled:
        drop_sessions({c["cert"] for c in changed})
    log("client %s:" % ("enabled" if enabled else "disabled"), ", ".join(c["name"] for c in changed))
    for c in changed:
        history.event("client.enabled" if enabled else "client.disabled", c)


def drop_sessions(certs):
    for s in read_sessions() or []:
        if s["cert"] in certs:
            kicked.pop(s["state"], None)
            kick(s["state"])


def edit_client(cid, body):
    with lock:
        c = client_or_404(cid)
        name = clean_name(body["name"]) if "name" in body else c["name"]
        if any(o["id"] != cid and o["name"].lower() == name.lower() for o in state["clients"].values()):
            raise Problem(409, "There is already a client with this name.")
        vpn = clean_name(body["vpnName"], "VPN name") if "vpnName" in body else c.get("vpn", "")
        expires = c["expires"]
        if "expiresAt" in body:
            expires = clean_expiry(body["expiresAt"], must_be_future=False)
            if expires != c["expires"] and expires and expires <= time.time():
                raise Problem(400, "The expiry date must be in the future.")
        options = clean_options(body, c)
        before = c.get("traffic", "all"), c.get("reach", [])
        c.update(options, name=name, vpn=vpn, expires=expires)
        state["wifi"] = options["wifi"] or state.get("wifi", [])
        state["vpn_name"] = vpn or state.get("vpn_name", "")
    save()
    if (c["traffic"], c["reach"]) != before:
        try:
            apply_home()
        except Exception:
            c["traffic"], c["reach"] = before
            save()
            raise
        drop_sessions({c["cert"]})      # it gets the new rule when it connects again
    if "enabled" in body:
        set_enabled([cid], bool(body["enabled"]))


def remove_clients(ids):
    with lock:
        gone = [client_or_404(i) for i in ids]
        for c in gone:
            state["revoked"].append(c["serial"])    # on the list for good, before anything is removed
            del state["clients"][c["id"]]
            for t in [t for t, l in links.items() if l["client"] == c["id"]]:
                del links[t]
    save()
    apply_blocklist()
    drop_sessions({c["cert"] for c in gone})
    if any(c.get("traffic", "all") != "all" for c in gone):
        apply_home()
    for c in gone:
        history.photo(c["id"], remove=True)
        delete_cert(c["cert"])
        log("client deleted:", c["name"])
        history.event("client.deleted", c)


def clean_view(c):
    return {"device": c.get("device", ""), "traffic": c.get("traffic", "all"), "reach": c.get("reach", []), "auto": c.get("auto", False), "wifi": c.get("wifi", [])}


def client_view(c):
    s = live["sessions"].get(c["id"]) if c["enabled"] else None
    link = next(({"token": t, "expires": l["expires"]} for t, l in links.items()
                 if l["client"] == c["id"] and l["expires"] > time.time() and l.get("shown")), None)
    return {"id": c["id"], "name": c["name"], "vpnName": c.get("vpn", ""), **clean_view(c), "avatar": c.get("avatar", ""), "identity": c["cert"], "serial": "%X" % c["serial"], "enabled": c["enabled"],
            "createdAt": c["created"], "expiresAt": c["expires"], "online": bool(s),
            "address": (s or {}).get("lease") or c["last_lease"], "endpoint": (s or {}).get("remote") or c["last_ip"], "where": where((s or {}).get("remote") or c["last_ip"]),
            "since": (s or {}).get("since"), "lastSeen": c["last_seen"], "tx": c["tx"], "rx": c["rx"],
            "txRate": round((s or {}).get("rate_tx", 0)), "rxRate": round((s or {}).get("rate_rx", 0)), "link": link}


def set_avatar(owner, who, body):
    """A photo, a picture from the page (a device for a client, an emoji for the admin), or the default."""
    if "photo" in body:
        try:
            data = base64.b64decode(str(body["photo"]), validate=True)
        except ValueError:
            data = b""
        # The page sends a small JPEG it has drawn itself; nothing else is stored or served
        if not (data[:3] == b"\xff\xd8\xff" and data[-2:] == b"\xff\xd9" and len(data) <= MAX_PHOTO):
            raise Problem(400, "This picture cannot be used.")
        history.photo(who, data)
        value = "photo:" + hashlib.sha256(data).hexdigest()[:12]
    else:
        prefix, offered = ("person", people()) if who == "me" else ("art", (*DEVICES, *MORE_ART))
        kind = body.get(prefix)
        if not isinstance(kind, str) or (kind and kind not in offered):
            raise Problem(400, "Not valid.")
        history.photo(who, remove=True)
        value = prefix + ":" + kind if kind else ""
    with lock:
        owner["avatar"] = value
    save()


def make_link(cid, shown):
    with lock:
        c = client_or_404(cid)
        if not c["enabled"]:
            raise Problem(400, "Enable this client first.")
        if not c.get("vpn"):
            raise Problem(400, "Give this client a VPN name first.")
        now = time.time()
        for t in [t for t, l in links.items() if l["expires"] <= now or (l["client"] == cid and bool(l.get("shown")) == shown)]:
            del links[t]
        token = secrets.token_urlsafe(18)
        links[token] = {"client": cid, "expires": now + LINK_TTL, "used": False, "shown": shown}
        return token, links[token]["expires"]


def qr_svg(text):
    svg = run(["qrencode", "-t", "SVG", "-l", "M", "-m", "2", "-o", "-", text]).stdout
    return svg[svg.index("<svg"):]


# ---------------------------------------------------------------- backup

SETUP = os.environ.get("SETUP_DIR", "/app")
IPSEC = "/etc/ipsec.d"
MAX_BACKUP = 32 * 2**20
LOCK = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "600000", "-md", "sha256", "-pass", "env:PB"]     # with a password
KEY_LOCK = [*LOCK[:5], "1000", *LOCK[6:]]                                                                       # with a random key
README = """ikev2-easy backup of %s

To use it: open ikev2-easy and choose Backup > Restore a backup in the account menu, or
"Restore from a backup" on the Welcome screen of a new installation.
%s
On a new server: install ikev2-easy (the version that made this backup is in setup/ikev2-easy), then
restore this file on the Welcome screen.

Keep it private: it holds the keys of your VPN and of every device.
"""
BY_HAND = """
To open it by hand (it asks for the admin password from the day of the backup):
  openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -md sha256 -in key.enc -out key.txt
  openssl enc -d -aes-256-cbc -pbkdf2 -iter 1000 -md sha256 -pass file:key.txt -in data.enc -out backup.tar.gz
"""


def crypt(how, data, secret, undo=False):
    """openssl's own format, so a backup can be opened without this program. None if the secret is wrong."""
    p = subprocess.run(how + ["-d" if undo else "-salt"], input=data, capture_output=True, timeout=60, env={**os.environ, "PB": secret})
    if p.returncode and not undo:
        raise RuntimeError("the backup could not be locked: %s" % p.stderr.decode()[:200])
    return None if p.returncode else p.stdout


def key_id(key):
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def new_backup_key(password):
    """Called whenever the admin password is known and new.

    Backups are locked with a random key, and each file carries that key locked with the password. So making
    one asks for nothing, and this installation, which remembers its keys, opens its older files too after
    the password has changed. Only elsewhere does a file need the password it was made with.
    """
    key = secrets.token_hex(32)
    wrapped = base64.b64encode(crypt(LOCK, key.encode(), password)).decode()
    with lock:
        state["backup_keys"] = [*state.get("backup_keys", []), key][-50:]
        state["backup_lock"] = wrapped


def sqlite_bytes(path, db=None):
    """A consistent copy of a database that others may be using."""
    with tempfile.TemporaryDirectory() as d:
        src, dst = db or sqlite3.connect("file:%s?mode=ro" % quote(path), uri=True, timeout=15), sqlite3.connect(d + "/copy")
        try:
            src.backup(dst)
        finally:
            dst.close()
            if not db:
                src.close()
        with open(d + "/copy", "rb") as f:
            return f.read()


def collect():
    """Everything a working VPN consists of, as {name: bytes}."""
    files = {}
    with nss_lock, lock:
        for name in ("cert9.db", "key4.db"):
            files["ipsec.d/" + name] = sqlite_bytes(os.path.join(IPSEC, name))
        for name in ("ikev2.conf", "revoked.crl"):
            try:
                with open(os.path.join(IPSEC, name), "rb") as f:
                    files["ipsec.d/" + name] = f.read()
            except FileNotFoundError:
                pass
        kept = {k: v for k, v in state.items() if k not in ("sessions", "counters", "restart", "refused", "backup", "backup_keys", "backup_lock")}
        files["data/manager.json"] = json.dumps(kept).encode()
    history.flush()
    with history.lock:
        files["data/history.db"] = sqlite_bytes(None, history.db)
    return files


def pack(files, mode="w:gz"):
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode=mode) as tar:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(data), 0o600, int(time.time())
            tar.addfile(info, io.BytesIO(data))
    return out.getvalue()


# What this program consists of. Anyone can download these files without signing in, so they are named one by
# one: a key or a backup left in the folder must never be among them. Add your own files here and in the Dockerfile.
PROGRAM = ("manager.py", "install.sh", "Dockerfile", ".dockerignore", "compose.dashboard.yml", "compose.full.yml", "compose.build.yml", "ikev2-easy.service",
           "LICENSE", "NOTICE.md", "README.md", "SECURITY.md")
PROGRAM_DIRS = {"www": (".js", ".css", ".html", ".woff2"), "www/people": (".jpg",), "licenses": (".txt",)}


def program_files():
    names = list(PROGRAM)
    for d, kinds in PROGRAM_DIRS.items():
        if os.path.isdir(os.path.join(SETUP, d)):
            names += [d + "/" + n for n in sorted(os.listdir(os.path.join(SETUP, d))) if n.endswith(kinds) and not n.startswith(".")]
    files = {}
    for n in names:
        path = os.path.join(SETUP, n)
        if os.path.isfile(path) and not os.path.islink(path):
            with open(path, "rb") as f:
                files[n] = f.read()
    return files


def make_backup(plain):
    files = collect()
    with lock:
        keys = list(state.get("backup_keys", []))
    if not plain:
        files["data/keys.json"] = json.dumps(keys).encode()     # for older files; never in an open backup
    files.update({"setup/ikev2-easy/" + n: d for n, d in program_files().items()})      # what it takes to build this page again
    try:
        with open(os.path.join(SETUP, "docker-compose.yml"), "rb") as f:     # this installation's own settings, if it is mounted there
            files["setup/docker-compose.yml"] = f.read()
    except FileNotFoundError:
        pass
    files["manifest.json"] = json.dumps({"format": 2, "created": int(time.time()), "server": server_name(),
                                         "sha256": {n: hashlib.sha256(d).hexdigest() for n, d in files.items()}}).encode()
    day = time.strftime("%F %T UTC", time.gmtime())
    files["README.txt"] = (README % (day, "")).encode()
    data = pack(files)
    return data if plain else lock_up(data, day)


def lock_up(data, day):
    """A backup locked with the newest key, which is in there too, locked with the admin password."""
    with lock:
        keys, wrapped = state["backup_keys"], state["backup_lock"]
    return pack({"README.txt": (README % (day, BY_HAND)).encode(), "key.id": key_id(keys[-1]).encode(),
                 "key.enc": base64.b64decode(wrapped), "data.enc": crypt(KEY_LOCK, data, keys[-1])}, "w")


def unpack(data, mode):
    files, total = {}, 0
    with tarfile.open(fileobj=io.BytesIO(data), mode=mode) as tar:
        for info in tar:
            total += info.size
            if total > 256 * 2**20 or not info.isreg():
                raise ValueError("odd content")
            files[info.name] = tar.extractfile(info).read()
    return files


# The VPN settings a backup may bring along: what hwdsl2's set-up writes, and harmless relatives. Some others
# name a program that the VPN runs as root (leftupdown, statsbin), so what is not listed here is refused.
CONF_KEYS = set("""left leftcert leftsendcert leftsubnet leftrsasigkey leftid leftauth right rightid rightaddresspool rightca
    rightrsasigkey rightauth authby narrowing dpddelay dpdtimeout dpdaction retransmit-timeout retransmit-interval auto ikev2 keyexchange
    rekey reauth pfs ike esp phase2 phase2alg ikelifetime salifetime encapsulation fragmentation mobike esn mtu modecfgdns modecfgdomains
    ms-dh-downgrade""".split())
# Devices sign in with a certificate and nothing else: no shared secret, no raw key, no unauthenticated peers
SIGNATURE = r"rsasig|ecdsa|rsa(-sha1|-sha2(_256|_384|_512)?)?|ecdsa(-sha2(_256|_384|_512)?)?"
CONF_VALUES = {"authby": r"(%s)(,(%s))*" % (SIGNATURE, SIGNATURE), "leftauth": SIGNATURE, "rightauth": SIGNATURE,
               "leftrsasigkey": "%cert", "rightrsasigkey": "%cert"}


def check_conf(conf):
    """Refuses VPN settings that could do more than describe the connection of the clients."""
    try:
        with open(CONF) as f:
            if conf == f.read():        # what this server uses already, also if its owner changed it by hand
                return
    except FileNotFoundError:
        pass
    if re.search(r"[^\t\n\x20-\x7e]", conf):
        raise ValueError("odd characters in the VPN settings")
    if not re.search(r"(?m)^conn ikev2-cp$", conf):
        raise ValueError("no VPN settings")
    refused = "This backup has a VPN setting that is not accepted: “%s”. Nothing was changed."
    sections = 0
    for line in conf.split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        # Only the connection this page knows: another one would let devices in that the page never shows
        if line.startswith("conn"):
            sections += 1
            if not re.fullmatch(r"conn ikev2-cp[ \t]*", line) or sections > 1:
                raise Problem(400, refused % line.strip()[:60])
            continue
        m = re.fullmatch(r"[ \t]+([A-Za-z0-9-]+)[ \t]*=[ \t]*(.*?)[ \t]*", line)
        key = m and m.group(1).lower()
        if not m or key not in CONF_KEYS or (key in CONF_VALUES and not re.fullmatch(CONF_VALUES[key], m.group(2).strip('"').lower())):
            raise Problem(400, refused % line.strip()[:60])


def check_history(data):
    """A history file from a backup holds this program's tables and nothing that runs by itself (triggers, views)."""
    want = sqlite3.connect(":memory:")
    want.executescript(SCHEMA)
    columns = lambda db, t: [x[1] for x in db.execute("PRAGMA table_info(%s)" % t)]
    tables = {t: columns(want, t) for (t,) in want.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    want.close()
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "h"), "wb") as f:
            f.write(data)
        db = sqlite3.connect("file:%s?mode=ro" % quote(os.path.join(d, "h")), uri=True)
        try:
            if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("damaged history")
            for kind, name, table in db.execute("SELECT type, name, tbl_name FROM sqlite_master"):
                if kind not in ("table", "index") or table not in tables:
                    raise ValueError("odd history: %s %s" % (kind, name[:40]))
                if kind == "table" and name != "sqlite_sequence" and columns(db, name) != tables[name]:
                    raise ValueError("odd history table " + name)
        except sqlite3.DatabaseError as e:
            raise ValueError("damaged history: %s" % e)
        finally:
            db.close()


def check_saved(saved):
    """The saved state from a backup, rebuilt from what is known and valid. These values end up in the VPN's
    settings and in file names, so a backup gets no more trust than somebody typing into the page."""
    def need(ok, what):
        if not ok:
            raise ValueError("odd " + what)

    def whole(v):
        return type(v) is int and 0 <= v

    def text(v, size=64):
        return isinstance(v, str) and len(v) <= size and not re.search(r"[\x00-\x1f\x7f]", v)

    def wifi(v):
        return isinstance(v, list) and len(v) <= 10 and all(text(w, 32) for w in v)

    u = saved["user"]
    need(text(u["name"]) and u["name"] and re.fullmatch(r"[A-Za-z0-9._@-]{2,64}", u["username"]), "account")
    need(re.fullmatch(r"[0-9a-f]{32}:[0-9a-f]{64}", u["password"]), "password")
    need(u.get("totp") is None or re.fullmatch(r"[A-Z2-7]{32}", u["totp"]), "two-factor key")
    need(whole(u.get("totp_step", 0)), "two-factor step")
    picture = r"|(art|person|photo):[a-z0-9-]{0,64}"
    need(re.fullmatch(picture, u.get("avatar", "")), "picture")
    out = {"user": {k: u[k] for k in ("name", "username", "password", "totp", "totp_step", "avatar") if k in u}, "sessions": {}, "counters": {}, "clients": {}}
    for cid, c in saved["clients"].items():
        c = {**new_client(cid, c["name"], c["cert"], c["serial"], 0, c["expires"], c["enabled"]), **c}
        c = {k: c[k] for k in new_client("", "", "", 0, 0, None)}
        need(re.fullmatch(r"[0-9a-f]{12}", cid) and c["id"] == cid, "client id")
        need(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", c["cert"]), "certificate name")
        need(text(c["name"]) and c["name"] and text(c["vpn"]) and text(c["device"]), "client name")
        need(all(whole(c[k]) for k in ("serial", "created", "rx", "tx", "last_seen")) and (c["expires"] is None or whole(c["expires"])), "client number")
        need(type(c["enabled"]) is bool and type(c["auto"]) is bool and wifi(c["wifi"]), "client option")
        need(re.fullmatch(picture, c["avatar"]), "picture")
        need(all(re.fullmatch(r"[0-9A-Fa-f.:]{0,45}", c[k]) for k in ("last_ip", "last_lease")), "client address")
        try:
            c["reach"] = clean_reach(c["reach"])
        except Problem as e:
            raise ValueError(e.message)
        need(c["traffic"] in ("all", "home", "some") and (c["traffic"] != "some" or c["reach"]), "client networks")
        out["clients"][cid] = c
    need(len({c["cert"] for c in out["clients"].values()}) == len(out["clients"]), "certificate used twice")
    out["revoked"] = saved.get("revoked", [])
    need(isinstance(out["revoked"], list) and all(whole(s) for s in out["revoked"]), "block list")
    if "vpn_name" in saved:
        need(text(saved["vpn_name"]), "VPN name")
        out["vpn_name"] = saved["vpn_name"]
    if "wifi" in saved:
        need(wifi(saved["wifi"]), "Wi-Fi names")
        out["wifi"] = saved["wifi"]
    if "password_at" in saved:
        need(whole(saved["password_at"]), "date")
        out["password_at"] = saved["password_at"]
    if saved.get("geo"):
        g = saved["geo"]
        need(type(g["on"]) is bool and re.fullmatch(r"|\d{4}-\d\d", g.get("month", "")), "location setting")
        out["geo"] = {"on": g["on"], "month": g.get("month", "")}
    return out


def open_backup(blob, passwords, keys=()):
    """The files in a backup. Nothing is written to disk, and nothing is used before all of it is checked.

    Opens with one of this installation's own keys, else with a password. Returns the key it was locked with too.
    """
    damaged = Problem(400, "This backup is damaged and cannot be used. Nothing was changed.")
    used = None
    try:
        if blob[:2] == b"\x1f\x8b":         # not locked
            data = blob
        elif blob[:8] == b"Salted__":       # the first version: locked with the password itself
            data = next((d for d in (crypt(LOCK, blob, p, True) for p in passwords) if d and d[:2] == b"\x1f\x8b"), None)
        elif blob[257:262] == b"ustar":
            outer = unpack(blob, "r:")
            known = outer["key.id"].decode()
            key = next((k for k in keys if key_id(k) == known), None)
            for p in passwords if key is None else ():
                got = crypt(LOCK, outer["key.enc"], p, True)
                if got and key_id(got.decode("latin-1")) == known:
                    key = got.decode()
                    break
            data = key and crypt(KEY_LOCK, outer["data.enc"], key, True)
            if key and not data:
                raise ValueError("does not open with its own key")
            used = key and {"key": key, "lock": base64.b64encode(outer["key.enc"]).decode()}
        else:
            raise Problem(400, "This is not an ikev2-easy backup.")
        if data is None:
            raise Problem(403, "The password does not open this backup.")
        files = unpack(data, "r|gz")
        manifest = json.loads(files["manifest.json"])
        names = ("ipsec.d/cert9.db", "ipsec.d/key4.db", "ipsec.d/ikev2.conf", "data/manager.json", "data/history.db", "ipsec.d/revoked.crl", "data/keys.json")
        # Every file counts, also the ones not used here: damage anywhere means the file cannot be trusted
        if manifest["format"] not in (1, 2) or {n: hashlib.sha256(d).hexdigest() for n, d in files.items()
                                                if n not in ("manifest.json", "README.txt")} != manifest["sha256"]:
            raise ValueError("does not match its own list")
        files = {n: files[n] for n in names if n in files or n not in names[-2:]}
        saved = check_saved(json.loads(files["data/manager.json"]))
        if used:
            older = json.loads(files.get("data/keys.json", b"[]"))
            used["older"] = [k for k in older if isinstance(k, str) and k != used["key"]]
        check_conf(files["ipsec.d/ikev2.conf"].decode())
        check_history(files["data/history.db"])
    except (ValueError, KeyError, TypeError, AttributeError, EOFError, OSError, zlib.error, tarfile.TarError) as e:
        log("backup refused:", repr(e)[:200])
        raise damaged
    return files, saved, used


def ca_of(files):
    """The VPN authority in a backup, after checking that its certificate store can be read."""
    with tempfile.TemporaryDirectory() as d:
        for n in ("cert9.db", "key4.db"):
            with open(os.path.join(d, n), "wb") as f:
                f.write(files["ipsec.d/" + n])
        return subprocess.run(["certutil", "-L", "-d", "sql:" + d, "-n", CA, "-r"], capture_output=True, timeout=15, check=True).stdout


def socket_id():
    """Changes every time the VPN starts."""
    try:
        s = os.stat(SOCK)
        return "%d.%d" % (s.st_ino, s.st_ctime_ns)
    except FileNotFoundError:
        return ""


def put(files, saved):
    """Write into the files that are already there, because the running VPN has them open."""
    with nss_lock, lock:
        with tempfile.TemporaryDirectory() as d:
            for n in ("cert9.db", "key4.db"):
                with open(os.path.join(d, n), "wb") as f:
                    f.write(files["ipsec.d/" + n])
                src, dst = sqlite3.connect(os.path.join(d, n)), sqlite3.connect(os.path.join(IPSEC, n), timeout=15)
                src.backup(dst)
                src.close()
                dst.close()
            with open(os.path.join(d, "h"), "wb") as f:
                f.write(files["data/history.db"])
            history.replace(os.path.join(d, "h"))
        for path, data in ((CONF, files["ipsec.d/ikev2.conf"]), (CRL_FILE, files.get("ipsec.d/revoked.crl"))):
            if data is not None:
                with open(path + ".new", "wb") as f:
                    f.write(data)
                os.replace(path + ".new", path)
        state.clear()
        state.update(saved)
        tidy_devices()


BEFORE = os.path.join(DATA, "before-restore")       # what was there before the last restore, in case that goes wrong


def write_file(path, data):
    fd = os.open(path + ".new", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(path + ".new", path)


def lock_old_copy():
    """Earlier versions left the copy open, with every key of the VPN in it. Lock it like any backup."""
    if state.get("backup_lock") and state.get("backup_keys") and os.path.exists(BEFORE + ".tar.gz"):
        with open(BEFORE + ".tar.gz", "rb") as f:
            data = f.read()
        write_file(BEFORE + ("-old" if os.path.exists(BEFORE + ".backup") else "") + ".backup", lock_up(data, time.strftime("%F", time.gmtime(os.path.getmtime(BEFORE + ".tar.gz")))))
        os.remove(BEFORE + ".tar.gz")


def restore_backup(blob, passwords):
    with lock:
        mine = list(state.get("backup_keys", []))
    files, saved, used = open_backup(blob, passwords, mine)
    try:
        new_ca = ca_of(files)
    except subprocess.CalledProcessError:
        raise Problem(400, "This backup is damaged and cannot be used. Nothing was changed.")
    before = collect()
    if state.get("backup_lock"):
        write_file(BEFORE + ".backup", make_backup(False))
    else:       # a new installation has nothing to lock it with, so there it is only kept until this is done
        write_file(BEFORE + ".tar.gz", pack(before))
    with lock:
        old = json.loads(json.dumps(state))
    same = new_ca == ca_der()
    saved = {**saved, "sessions": {}, "counters": old["counters"], "refused": old.get("refused")}
    if old["user"]:
        # The sign-in stays what it is now: the backup may hold a password nobody remembers
        saved.update({k: old[k] for k in ("user", "sessions", "backup_keys", "backup_lock", "backup", "password_at") if k in old})
        if used and used["key"] not in mine:
            saved["backup_keys"] = [*used["older"], used["key"], *mine][-50:] if mine else []
    elif used:
        saved.update(backup_keys=[*used["older"], used["key"]], backup_lock=used["lock"])
    if same:
        # Devices added since the backup would still be let in, without being on the list: block them.
        # Devices deleted since then are in the backup, so they come back.
        back = {c["serial"] for c in saved["clients"].values()}
        since = set(old["revoked"]) | {c["serial"] for c in old["clients"].values()}
        saved["revoked"] = sorted(set(saved.get("revoked", [])) | (since - back))
    restart = not same or files["ipsec.d/ikev2.conf"] != before["ipsec.d/ikev2.conf"]
    if restart:
        saved["restart"] = socket_id()      # the running VPN only reads these when it starts
    my_photo = history.photo("me")
    try:
        put(files, saved)
        if old["user"]:
            history.photo("me", my_photo, remove=not my_photo)
        apply_blocklist(fresh=True)
        apply_home(running=not restart)
    except Exception:
        log("restore failed, going back:", traceback.format_exc(limit=4))
        put(before, old)
        apply_blocklist(fresh=True)
        apply_home()
        if not old["user"]:
            os.remove(BEFORE + ".tar.gz")
        raise
    with lock:
        links.clear()
        live["sessions"] = {}
    save()
    if same:
        drop_sessions({s["cert"] for s in read_sessions() or []} - {c["cert"] for c in state["clients"].values() if c["enabled"]})
    if not old["user"]:
        os.remove(BEFORE + ".tar.gz")
    log("backup restored")
    return restart


# ---------------------------------------------------------------- signing in

def hash_password(pw, salt=None):
    salt = salt or secrets.token_bytes(16)
    with scrypt_slots:
        h = hashlib.scrypt(pw.encode(), salt=salt, n=2**15, r=8, p=1, maxmem=64 * 2**20, dklen=32)
    return salt.hex() + ":" + h.hex()


def check_password(pw, stored):
    return hmac.compare_digest(hash_password(pw, bytes.fromhex(stored.split(":")[0])), stored)


def new_password(body):
    pw = str(body.get("password") or "")
    if len(pw) < 12 or len(pw) > 256:
        raise Problem(400, "The password must have at least 12 characters.")
    if pw != body.get("confirmPassword"):
        raise Problem(400, "The two passwords are not the same.")
    return pw


def totp_ok(secret, code):
    """Checks a 6-digit code; returns its time step so that it cannot be used twice."""
    code = re.sub(r"\s", "", str(code or ""))
    key, step = base64.b32decode(secret), int(time.time() // 30)
    for t in (step, step - 1, step + 1):
        h = hmac.new(key, struct.pack(">Q", t), "sha1").digest()
        o = h[-1] & 15
        if hmac.compare_digest("%06d" % ((struct.unpack(">I", h[o:o + 4])[0] & 0x7FFFFFFF) % 10**6), code):
            return t
    return None


def visitor(ip):
    """An address as one visitor: a home or server has a whole IPv6 /64."""
    try:
        who = ipaddress.ip_address(ip)
        return str(ipaddress.ip_network((who, 64), strict=False) if who.version == 6 else who)
    except ValueError:
        return ip


@contextlib.contextmanager
def attempt(ip):
    """Around every check of a password or code. It counts as failed from the start, because many sent at the
    same moment would otherwise all be checked before the first one is counted. Taken back if nothing was wrong."""
    who = visitor(ip)
    with lock:
        n, last = fails.get(who, (0, 0))
        if n >= 5 and time.time() - last < min(900, 15 * 2 ** min(n - 5, 10)):
            raise Problem(429, "Too many attempts. Wait a little and try again.")
        fails.pop(who, None)        # so that the oldest are always first
        fails[who] = (n + 1, time.time())
        while len(fails) > 10000:
            del fails[next(iter(fails))]
    wrong = False
    try:
        yield lambda: fails.pop(who, None)      # call it once somebody has proved who they are
    except Problem as e:
        wrong = e.code in (401, 403)
        raise
    finally:
        with lock:
            if not wrong and who in fails:
                n, last = fails[who]
                fails[who] = (max(0, n - 1), last)


def parse_proxies(v):
    try:
        return [ipaddress.ip_network(x) for x in re.split(r"[\s,]+", v) if x]
    except ValueError as e:
        sys.exit("TRUSTED_PROXY is not valid: %s" % e)


PROXIES = parse_proxies(os.environ.get("TRUSTED_PROXY", ""))


def is_proxy(ip):
    try:
        ip = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(ip in n for n in PROXIES if n.version == ip.version)


def session_cookie(value, https, age=None):
    """Over HTTPS the browser never sends it unencrypted, and other names under the same domain cannot set it."""
    return "%ssession=%s; Path=/; HttpOnly; SameSite=Strict%s%s" % ("__Host-" if https else "", value, "; Secure" if https else "", "" if age is None else "; Max-Age=%d" % age)


def open_session(remember, https):
    token = secrets.token_urlsafe(32)
    ttl = LONG_SESSION if remember else SHORT_SESSION
    with lock:
        now = time.time()
        state["sessions"] = {k: v for k, v in state["sessions"].items() if v > now}
        state["sessions"][hashlib.sha256(token.encode()).hexdigest()] = now + ttl
    save()
    return session_cookie(token, https, ttl if remember else None)


def public_user():
    u = state["user"]
    return u and {"name": u["name"], "username": u["username"], "totp": bool(u.get("totp")), "avatar": u.get("avatar", "")}


# ---------------------------------------------------------------- about and first steps

def source():
    """This very version, also if somebody changed it: the AGPL promises it to everyone who uses the page."""
    return pack({"ikev2-easy/" + n: d for n, d in program_files().items()})


def guide():
    """What the set-up guide on the page shows."""
    host, address = server_name(), ""
    try:
        address = socket.getaddrinfo(host, None, socket.AF_INET)[0][4][0]
    except OSError:
        pass
    return {"server": host, "address": address, "lan": LAN_IP, "mode": MODE}


def check_setup_code(code):
    if SETUP_CODE and not hmac.compare_digest(str(code or "").strip().encode(), SETUP_CODE.encode()):
        raise Problem(403, "The setup code is not right. The installer showed it, and it is in the settings file (SETUP_CODE).")


# ---------------------------------------------------------------- HTTPS

# Off unless TLS or TLS_CERT is set, because the installer keeps the page on the server itself by default.
# The certificate made here is not signed by the VPN's authority: then it would also open the VPN.
TLS_DAYS = 800          # browsers refuse server certificates valid for longer than 825 days
TLS_RENEW = 30 * 86400


def tls_names():
    """The addresses a browser may open the page under, as subjectAltName entries."""
    names = ["DNS:localhost", "IP:127.0.0.1"]
    if clean_lan(LAN_IP):
        names.append("IP:" + LAN_IP)
    try:
        host = server_name()
    except (OSError, RuntimeError):
        host = ""
    try:
        names.append("IP:" + str(ipaddress.ip_address(host)))
    except ValueError:
        if re.fullmatch(r"[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?", host):
            names.append("DNS:" + host)
    return [n for n in dict.fromkeys(names) if re.fullmatch(r"(DNS|IP):[A-Za-z0-9.:-]{1,253}", n)]


def tls_cert_ok(cert, names):
    """Whether the certificate made here is still good for a month and names every address."""
    p = run(["openssl", "x509", "-in", cert, "-noout", "-checkend", str(TLS_RENEW), "-ext", "subjectAltName"], check=False)
    have = {x.strip().replace("IP Address:", "IP:") for x in re.split(r"[,\n]", p.stdout)}
    return p.returncode == 0 and set(names) <= have


def make_tls_cert(cert, key, names):
    with tempfile.TemporaryDirectory() as d:
        cfg = os.path.join(d, "openssl.cnf")
        with open(cfg, "w") as f:
            f.write("[req]\ndistinguished_name = dn\nprompt = no\nx509_extensions = ext\n[dn]\nCN = %s\n[ext]\n"
                    "basicConstraints = critical, CA:FALSE\nkeyUsage = critical, digitalSignature\nextendedKeyUsage = serverAuth\n"
                    "subjectKeyIdentifier = hash\nsubjectAltName = %s\n" % (re.sub(r"[^A-Za-z0-9 ._-]", "", TITLE)[:64] or "ikev2-easy", ", ".join(names)))
        run(["openssl", "req", "-x509", "-new", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes",
             "-days", str(TLS_DAYS), "-config", cfg, "-keyout", key + ".new", "-out", cert + ".new"])
    os.chmod(key + ".new", 0o600)
    os.replace(key + ".new", key)
    os.replace(cert + ".new", cert)
    log("made a new HTTPS certificate for", ", ".join(n.split(":", 1)[1] for n in names))


def tls_fingerprint(cert):
    with open(cert) as f:
        pem = re.search(r"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", f.read(), re.S).group(0)
    return ":".join("%02X" % b for b in hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).digest())


def tls_context():
    """None for plain HTTP."""
    if TLS not in ("", "off", "self-signed"):
        sys.exit("TLS is not valid: use self-signed, or set TLS_CERT and TLS_KEY to your own files.")
    if TLS_CERT or TLS_KEY:
        if not (TLS_CERT and TLS_KEY):
            sys.exit("Set both TLS_CERT and TLS_KEY.")
        cert, key, own = TLS_CERT, TLS_KEY, True
    elif TLS == "self-signed":
        cert, key, own = os.path.join(DATA, "tls.crt"), os.path.join(DATA, "tls.key"), False
        names = tls_names()
        if not (os.path.exists(key) and os.path.exists(cert) and tls_cert_ok(cert, names)):
            make_tls_cert(cert, key, names)
    else:
        return None
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    try:
        ctx.load_cert_chain(cert, key)
    except (OSError, ssl.SSLError) as e:
        if own:
            sys.exit("The HTTPS certificate or key cannot be used: %s" % e)
        make_tls_cert(cert, key, names)       # a key and certificate that do not belong together
        ctx.load_cert_chain(cert, key)
    log("HTTPS certificate SHA-256 fingerprint:", tls_fingerprint(cert))
    return ctx


# ---------------------------------------------------------------- web server

STATIC = {"/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"),
          "/app.css": ("app.css", "text/css; charset=utf-8"), "/fraunces-italic.woff2": ("fraunces-italic.woff2", "font/woff2")}


HEAD_TIME = 20              # seconds for the request line and headers, from their first byte
BODY_RATE = 32 * 1024       # bytes a second, the slowest a body may arrive


class Deadline(io.RawIOBase):
    """Reads a connection until a moment set for each request. The timeout of the socket alone counts from one
    byte to the next, so a client sending a byte now and then could hold one of the server's threads forever."""

    def __init__(self, sock, idle):
        self.sock, self.idle, self.until = sock, idle, None     # None: waiting for a request to start

    def readable(self):
        return True

    def readinto(self, b):
        if self.until is not None:
            left = self.until - time.monotonic()
            if left <= 0:
                raise socket.timeout("the request took too long")
            self.sock.settimeout(min(self.idle, left))
        try:
            n = self.sock.recv_into(b)
        finally:
            self.sock.settimeout(self.idle)     # writing the answer may take its time
        if self.until is None and n:
            self.until = time.monotonic() + HEAD_TIME
        return n


class Handler(http.server.BaseHTTPRequestHandler):
    server_version, sys_version, protocol_version, timeout = "vpn", "", "HTTP/1.1", 20

    def setup(self):
        super().setup()
        self.rfile.close()
        self.reader = Deadline(self.connection, self.timeout)
        self.rfile = io.BufferedReader(self.reader)

    def handle_one_request(self):
        self.reader.until = None
        super().handle_one_request()

    def log_message(self, *a):
        pass

    def send(self, code, body=b"", ctype="application/json", headers=(), cache="no-store"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        for k, v in [("Content-Type", ctype), ("Content-Length", str(len(body))), ("Cache-Control", cache),
                     ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer"),
                     ("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                      "img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"),
                     *([("Connection", "close")] if self.close_connection or self.unread else []), *headers]:
            self.send_header(k, v)      # "Connection: close" also makes this server close it
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def token(self):
        cookies = self.headers.get("Cookie") or ""
        m = re.search(r"(?:^|;\s*)__Host-session=([A-Za-z0-9_-]+)", cookies) or re.search(r"(?:^|;\s*)session=([A-Za-z0-9_-]+)", cookies)
        return m and hashlib.sha256(m.group(1).encode()).hexdigest()

    def signed_in(self):
        return bool(state["user"]) and state["sessions"].get(self.token() or "", 0) > time.time()

    def body(self):
        n = self.length
        # Only a restore or a picture is big, and only from somebody who may send one
        path, limit = urlsplit(self.path).path, 16384
        if path == "/api/restore" and (self.signed_in() or not state["user"]):
            limit = MAX_BACKUP * 4 // 3 + 4096
        elif path.endswith("/avatar") and self.signed_in():
            limit = MAX_PHOTO * 4 // 3 + 4096
        if n > limit:
            raise Problem(413, "Too large.")
        self.reader.until = time.monotonic() + HEAD_TIME + n / BODY_RATE
        raw = self.rfile.read(n)
        self.unread = False
        # A header another website cannot add, so it cannot act in your name
        if self.headers.get("X-Requested-With") != "vpn":
            raise Problem(403, "Refused.")
        try:
            data = json.loads(raw or b"{}")
        except ValueError:
            raise Problem(400, "Not valid.")
        if not isinstance(data, dict):
            raise Problem(400, "Not valid.")
        return data

    def host(self):
        host = self.headers.get("Host") or ""
        if not re.fullmatch(r"[A-Za-z0-9.\-]+(:\d{1,5})?|\[[0-9a-fA-F:]+\](:\d{1,5})?", host):
            raise Problem(400, "Not valid.")
        return host

    def base_url(self):
        return ("https" if self.https() else "http") + "://" + self.host()

    def https(self):
        """Whether the browser came with HTTPS, to this server or through a proxy. Whoever makes the header up only misleads himself."""
        return isinstance(self.connection, ssl.SSLSocket) or (self.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower() == "https"

    def to_https(self):
        """Plain HTTP to a page that has HTTPS: nothing but the way there."""
        self.close_connection = True
        path = self.path if self.path.startswith("/") else "/"
        self.send(301, b"Use HTTPS.", "text/plain", [("Location", "https://%s%s" % (self.host(), path))])

    def client_ip(self):
        """Who is asking. Behind a proxy named in TRUSTED_PROXY, the last address in its header that is not a proxy itself."""
        ip = self.client_address[0]
        if is_proxy(ip):
            for x in reversed(",".join(self.headers.get_all("X-Forwarded-For") or []).split(",")):
                try:
                    ip = str(ipaddress.ip_address(x.strip()))
                except ValueError:
                    break
                if not is_proxy(ip):
                    break
        return ip

    def measure(self):
        """How long the body is. Until it has been read, the connection may not be used again: what is left of it
        would pass for the next request, which another website could use to act in your name."""
        self.unread, self.length = True, 0
        sizes = self.headers.get_all("Content-Length") or []
        if self.headers.defects or self.headers.get_payload() or "Transfer-Encoding" in self.headers or len(sizes) > 1 \
                or not all(re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+", k) for k in self.headers.keys()) \
                or not all(re.fullmatch(r"[0-9]{1,15}", v.strip()) for v in sizes):
            raise Problem(400, "Not valid.")
        self.length = int(sizes[0]) if sizes else 0
        self.unread = self.length > 0

    def handle_any(self):
        try:
            self.measure()
            if self.server.tls and not isinstance(self.connection, ssl.SSLSocket):
                return self.to_https()
            path = urlsplit(self.path)
            self.route(self.command, path.path, parse_qs(path.query))
        except Problem as e:
            self.send(e.code, {"error": e.message})
        except (BrokenPipeError, ConnectionResetError, TimeoutError, socket.timeout):
            self.close_connection = True
        except Exception:
            log("error:", self.command, traceback.format_exc(limit=4))
            self.send(500, {"error": "Something went wrong on the server. The log of ikev2-easy has the details."})

    do_GET = do_HEAD = do_POST = do_DELETE = handle_any

    def route(self, method, path, query):
        get = method in ("GET", "HEAD")
        if get and path in STATIC:
            name, ctype = STATIC[path]
            with open(os.path.join(WWW, name), "rb") as f:
                return self.send(200, f.read(), ctype, cache="public, max-age=604800" if ctype == "font/woff2" else "no-store")
        if get and path == "/source.tar.gz":
            return self.send(200, source(), "application/gzip", [("Content-Disposition", 'attachment; filename="ikev2-easy-%s.tar.gz"' % VERSION)])
        m = re.fullmatch(r"/cnf/([A-Za-z0-9_-]{10,64})", path)
        if m and get:
            return self.one_time(m.group(1), query)
        if not path.startswith("/api/"):
            return self.send(404, b"Not found", "text/plain")
        ip = self.client_ip()
        data = {} if get else self.body()

        if path == "/api/session" and get:
            ok = self.signed_in()
            return self.send(200, {"title": TITLE, "version": VERSION, "needsSetup": not state["user"], "needsCode": bool(SETUP_CODE) and not state["user"],
                                   "user": public_user() if ok else None})
        if not state["user"] and path in ("/api/setup", "/api/restore") and method == "POST":
            with attempt(ip):
                check_setup_code(data.get("code"))
        if path == "/api/setup" and method == "POST":
            # Before the password is hashed, which anybody could otherwise make this server do again and again
            if state["user"]:
                raise Problem(403, "The administrator account already exists.")
            username = str(data.get("username") or "").strip()
            if not re.fullmatch(r"[A-Za-z0-9._@-]{2,64}", username):
                raise Problem(400, "Choose a username of at least 2 letters or digits.")
            pw = hash_password(new_password(data))
            with lock:
                if state["user"]:
                    raise Problem(403, "The administrator account already exists.")
                state["user"] = {"name": username, "username": username, "password": pw, "totp": None}
            new_backup_key(data["password"])
            log("administrator account created")
            history.event("admin.created", ip=ip)
            return self.send(200, {"user": public_user(), "guide": MODE == "full"}, headers=[("Set-Cookie", open_session(False, self.https()))])
        if path == "/api/login" and method == "POST":
            with attempt(ip) as proved:
                u = state["user"]
                good = u and check_password(str(data.get("password") or "")[:256], u["password"]) \
                    and hmac.compare_digest(str(data.get("username") or "").strip().lower().encode(), u["username"].lower().encode())
                if not good:
                    history.event("signin.failed", ip=ip, merge=900)
                    raise Problem(401, "Wrong username or password.")
                if u.get("totp"):
                    if not data.get("code"):
                        return self.send(200, {"totpRequired": True})
                    with lock:      # each code works once, also when sent twice at the same moment
                        step = totp_ok(u["totp"], data["code"])
                        right = step is not None and step > u.get("totp_step", 0)
                        if right:
                            u["totp_step"] = step
                    if not right:
                        history.event("signin.failed", ip=ip, merge=900)
                        raise Problem(401, "Two Factor Authentication is wrong")
                proved()
            if not state.get("backup_lock"):
                new_backup_key(data["password"])
            history.event("signin", ip=ip)
            return self.send(200, {"user": public_user()}, headers=[("Set-Cookie", open_session(bool(data.get("remember")), self.https()))])

        first_run = not state["user"]
        if not self.signed_in() and not (first_run and path == "/api/restore"):
            raise Problem(401, "Sign in first.")

        def admin_password():
            with attempt(ip) as proved:
                pw = str(data.get("password") or "")[:256]
                if not check_password(pw, state["user"]["password"]):
                    raise Problem(403, "The password is wrong.")
                proved()
                return pw

        if path == "/api/backup" and method == "POST":
            plain = data.get("unencrypted") is True
            # An account from before this existed gives its password once, so that there is a key
            if plain or not state.get("backup_lock"):
                pw = admin_password()
                if not state.get("backup_lock"):
                    new_backup_key(pw)
            with change_lock:
                blob = make_backup(plain)
            state["backup"] = int(time.time())
            save()
            history.event("backup.saved", detail="open" if plain else "", ip=ip)
            name = "ikev2-easy-%s%s" % (time.strftime("%F"), "-unencrypted.tar.gz" if plain else ".backup")
            return self.send(200, blob, "application/octet-stream", [("Content-Disposition", 'attachment; filename="%s"' % name)])
        if path == "/api/restore" and method == "POST":
            try:
                blob = base64.b64decode(str(data.get("file") or ""), validate=True)
            except ValueError:
                raise Problem(400, "Not valid.")
            if first_run:
                passwords = [str(data.get("password") or "")[:256]]
            else:
                passwords = [admin_password()]
                if not state.get("backup_lock"):        # an account from before there were keys
                    new_backup_key(passwords[0])
            if data.get("filePassword"):
                passwords.append(str(data["filePassword"])[:256])
            with attempt(ip), change_lock:
                if first_run and state["user"]:
                    raise Problem(403, "The administrator account already exists.")
                try:
                    restart = restore_backup(blob, passwords)
                except Problem as e:
                    if e.code == 403 and not first_run and len(passwords) == 1:
                        raise Problem(409, "This file was locked somewhere else. Enter the password it was made with as well.")
                    raise
            history.event("backup.restored", ip=ip)
            return self.send(200, {"restart": restart})
        if path == "/api/logout" and method == "POST":
            with lock:
                state["sessions"].pop(self.token(), None)
            save()
            return self.send(200, {}, headers=[("Set-Cookie", session_cookie("", https, 0)) for https in ((False, True) if self.https() else (False,))])
        if path == "/api/clients" and get:
            with lock:
                live["watched"] = time.time()
                return self.send(200, {"ok": live["ok"] and time.time() - live["updated"] < 15, "now": time.time(), "server": server_name(), "vpnName": state.get("vpn_name", ""), "wifi": state.get("wifi", []), "homeNet": HOME_NET, "lan": LAN_IP if clean_lan(LAN_IP) else "", "geo": geo_view(), "backupAt": state.get("backup"), "backupReady": bool(state.get("backup_lock")), "backupOld": state.get("password_at", 0) > (state.get("backup") or 2**53), "restart": bool(state.get("restart")) and state["restart"] == socket_id(),
                                       "clients": [client_view(c) for c in state["clients"].values()]})
        if path == "/api/clients" and method == "POST":
            with change_lock:
                return self.send(200, {"id": add_client(data)})
        if path == "/api/guide" and get:
            return self.send(200, guide())
        if path == "/api/people" and get:
            return self.send(200, {"people": people()})
        m = re.fullmatch(r"/api/people/([a-z0-9-]+)", path)
        if m and get:
            if m.group(1) not in people():
                raise Problem(404, "Not found.")
            with open(os.path.join(WWW, "people", m.group(1) + ".jpg"), "rb") as f:
                return self.send(200, f.read(), "image/jpeg", cache="private, max-age=604800")
        m = re.fullmatch(r"/api/avatar/([0-9a-f]{12}|me)", path)
        if m and get:
            photo = history.photo(m.group(1))
            if not photo:
                raise Problem(404, "Not found.")
            return self.send(200, photo, "image/jpeg", cache="private, max-age=604800")     # its address changes with it
        if path in ("/api/stats", "/api/connections", "/api/events") and get:
            def number(key, low, high, default):
                v = query.get(key, [""])[0]
                return min(high, max(low, int(v))) if re.fullmatch(r"\d{1,15}", v) else default
            who = query.get("client", [""])[0]
            if path == "/api/stats":
                now = int(time.time())
                return self.send(200, history.stats(number("since", now - KEEP, now, now - 86400), who))
            find = history.connections if path == "/api/connections" else history.events
            found = find(who, number("before", 0, 2**53, 2**53), number("limit", 1, 100, 20))
            for x in found["items"]:
                x["where"] = where(x.get("remote") or x.get("ip"))
            return self.send(200, found)
        if path == "/api/history" and method == "DELETE":
            history.clear()
            history.event("history.cleared", ip=ip)
            return self.send(200, {})
        if path == "/api/geo" and method == "POST":
            if not isinstance(data.get("on"), bool):
                raise Problem(400, "Not valid.")
            if data["on"] != geo_on():
                history.event("geo.on" if data["on"] else "geo.off", ip=ip)
            geo_switch(data["on"])
            return self.send(200, geo_view())
        if path == "/api/bulk" and method == "POST":
            ids = data.get("ids")
            if not isinstance(ids, list) or not ids or not all(isinstance(i, str) for i in ids):
                raise Problem(400, "Select at least one client.")
            ids = list(dict.fromkeys(ids))
            with change_lock:
                if data.get("action") == "delete":
                    remove_clients(ids)
                elif data.get("action") in ("enable", "disable"):
                    set_enabled(ids, data["action"] == "enable")
                else:
                    raise Problem(400, "Not valid.")
            return self.send(200, {})
        m = re.fullmatch(r"/api/clients/([0-9a-f]{12})(/configuration|/link|/qrcode|/avatar)?", path)
        if m:
            cid, sub = m.groups()
            client_or_404(cid)
            if sub is None and method == "POST":
                with change_lock:
                    edit_client(cid, data)
                return self.send(200, {})
            if sub is None and method == "DELETE":
                with change_lock:
                    remove_clients([cid])
                return self.send(200, {})
            if sub == "/configuration" and get:
                kind = query.get("os", [DEVICES[state["clients"][cid].get("device", "")] or "apple"])[0]
                self.profile(state["clients"][cid], kind, attachment=True)
                return history.event("profile", state["clients"].get(cid), kind, ip)
            if sub == "/avatar" and method == "POST":
                set_avatar(client_or_404(cid), cid, data)
                return self.send(200, {})
            if sub in ("/link", "/qrcode") and method == "POST":
                token, expires = make_link(cid, shown=sub == "/link")
                url = "%s/cnf/%s" % (self.base_url(), token)
                return self.send(200, {"url": url, "expires": expires, **({"svg": qr_svg(url)} if sub == "/qrcode" else {})})
        if path.startswith("/api/me") and method == "POST":
            return self.account(path, data)
        raise Problem(404, "Not found.")

    def account(self, path, data):
        u, ip = state["user"], self.client_ip()

        def confirm(code=False):
            with attempt(ip) as proved:
                if not check_password(str(data.get("currentPassword") or "")[:256], u["password"]):
                    raise Problem(403, "The current password is wrong.")
                if code:
                    with lock:      # each code works once, as at sign-in
                        step = totp_ok(u["totp"], data.get("code"))
                        right = step is not None and step > u.get("totp_step", 0)
                        if right:
                            u["totp_step"] = step
                    if not right:
                        raise Problem(403, "Two Factor Authentication is wrong")
                proved()

        if path == "/api/me":
            u["name"] = clean_name(data.get("name"))
        elif path == "/api/me/avatar":
            set_avatar(u, "me", data)
        elif path == "/api/me/password":
            confirm()
            fresh = hash_password(new_password(data))
            new_backup_key(data["password"])
            u["password"], state["password_at"] = fresh, int(time.time())
            with lock:      # sign out everywhere else
                mine = self.token()
                state["sessions"] = {k: v for k, v in state["sessions"].items() if k == mine}
            history.event("password", ip=ip)
        elif path == "/api/me/totp":
            step = data.get("step")
            if step == "start" and not u.get("totp"):
                confirm()       # or somebody at an open page could lock its owner out
                u["totp_new"] = base64.b32encode(secrets.token_bytes(20)).decode()
                uri = "otpauth://totp/%s:%s?secret=%s&issuer=%s" % (quote(TITLE), quote(u["username"]), u["totp_new"], quote(TITLE))
                save()
                return self.send(200, {"key": u["totp_new"], "svg": qr_svg(uri)})
            if step == "confirm" and u.get("totp_new"):
                t = totp_ok(u["totp_new"], data.get("code"))
                if t is None:
                    raise Problem(400, "Two Factor Authentication is wrong")
                u["totp"], u["totp_step"] = u.pop("totp_new"), t
                history.event("totp.on", ip=ip)
            elif step == "disable" and u.get("totp"):
                confirm(code=True)      # a stolen password alone must not undo the second factor
                u["totp"] = None
                history.event("totp.off", ip=ip)
            else:
                raise Problem(400, "Not valid.")
        else:
            raise Problem(404, "Not found.")
        save()
        self.send(200, {"user": public_user()})

    def profile(self, c, kind, attachment):
        if kind not in PROFILES:
            raise Problem(400, "Not valid.")
        if not c.get("vpn"):
            raise Problem(400, "Give this client a VPN name first.")
        make, ext, ctype = PROFILES[kind]
        self.send(200, make(c), ctype, [("Content-Disposition", '%s; filename="%s.%s"' % ("attachment" if attachment else "inline", c["cert"], ext))])

    def one_time(self, token, query):
        with lock:
            l = links.get(token)
            c = l and l["expires"] > time.time() and state["clients"].get(l["client"])
            if not c or not c["enabled"]:
                return self.send(404, b"This link has expired. Create a new one.", "text/plain; charset=utf-8")
            first = self.command == "GET" and not l["used"]
            if first:
                l["used"] = True
                l["expires"] = min(l["expires"], time.time() + LINK_GRACE)
        ua = self.headers.get("User-Agent") or ""
        kind = query.get("os", [DEVICES[c.get("device", "")] or ("android" if "Android" in ua else "windows" if "Windows" in ua else "apple")])[0]
        # Apple QR links stay inline so an iPhone or iPad can install them.
        # A computer client gets a file the Mac or PC can save.
        computer = c.get("device") in ("mac", "windows", "linux", "other")
        self.profile(c, kind, attachment=kind != "apple" or computer)
        if first:
            history.event("link", c, kind, self.client_ip())


class Server(http.server.ThreadingHTTPServer):
    """One thread per connection, so there is a limit: in total, and for one address, which may be a whole home."""
    daemon_threads, request_queue_size = True, 32
    MOST, MOST_EACH = 200, 50

    def __init__(self, address, handler, tls=None):
        self.count, self.count_lock, self.tls = {}, threading.Lock(), tls
        super().__init__(address, handler)

    def finish_request(self, request, client_address):
        """With HTTPS, the first byte tells a TLS handshake from plain HTTP, which is only sent the way to HTTPS."""
        if self.tls:
            request.settimeout(Handler.timeout)     # for the handshake as a whole, not per byte
            try:
                if request.recv(1, socket.MSG_PEEK) == b"\x16":
                    request = self.tls.wrap_socket(request, server_side=True)
            except (OSError, ValueError):
                return
        try:
            self.RequestHandlerClass(request, client_address, self)
        finally:
            if isinstance(request, ssl.SSLSocket):
                with contextlib.suppress(OSError):
                    request.shutdown(socket.SHUT_WR)
                request.close()

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, ssl.SSLError, socket.timeout)):     # a visitor that went away
            super().handle_error(request, client_address)

    def process_request(self, request, client_address):
        ip, who = client_address[0], visitor(client_address[0])
        with self.count_lock:
            full = sum(self.count.values()) >= self.MOST or (self.count.get(who, 0) >= self.MOST_EACH and not is_proxy(ip))
            if not full:
                self.count[who] = self.count.get(who, 0) + 1
        if full:
            return self.shutdown_request(request)
        try:
            super().process_request(request, client_address)
        except Exception:       # no thread could be started
            self.leave(who)
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.leave(visitor(client_address[0]))

    def leave(self, who):
        with self.count_lock:
            self.count[who] -= 1
            if not self.count[who]:
                del self.count[who]


def main():
    os.umask(0o077)
    global history
    os.makedirs(DATA, exist_ok=True)
    history = History(os.path.join(DATA, "history.db"))
    tidy_devices()
    try:
        lock_old_copy()
    except Exception as e:
        log("the copy from before the last restore could not be locked:", e)
    for tool in ("certutil", "crlutil", "pk12util", "openssl", "qrencode", "ipsec"):
        if not shutil.which(tool):
            sys.exit("missing tool: " + tool)
    for _ in range(60):
        if os.path.exists(CONF) and os.path.exists(SOCK):
            break
        time.sleep(2)
    if not os.path.exists(CONF):
        sys.exit("No IKEv2 set-up found (%s is missing). With Docker, the VPN needs a volume at /etc/ipsec.d; "
                 "without it, run the VPN's own script ikev2.sh first." % CONF)
    tls = tls_context()
    if not state["user"] and not SETUP_CODE:
        log("warning: SETUP_CODE is empty, so whoever opens the page first can create the admin account")
    with nss_lock:
        sync_certs()
    try:
        apply_blocklist()
    except Exception as e:
        log("block list:", e)
    try:
        apply_home()
    except Exception as e:
        log("rules of what each client may reach:", e)
    threading.Thread(target=poller, daemon=True).start()

    def stop(*_):           # keep the traffic totals when the container stops
        threading.Thread(target=lambda: (save(), history.flush(), os._exit(0))).start()
    signal.signal(signal.SIGTERM, stop)
    log("ready on port", PORT, "with HTTPS" if tls else "(plain HTTP)", "for", server_name())
    Server((BIND, PORT), Handler, tls).serve_forever()


if __name__ == "__main__":
    main()
