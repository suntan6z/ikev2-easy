"""Loads manager.py against a throwaway data folder and runs its web server on a free local port."""
import http.client, json, os, sys, tempfile, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="ikev2-easy-test-")
os.environ["WWW_DIR"] = os.path.join(ROOT, "www")
os.environ.setdefault("SETUP_CODE", "")
sys.path.insert(0, ROOT)

import manager  # noqa: E402

manager.history = manager.History(os.path.join(os.environ["DATA_DIR"], "history.db"))


def reset_state(user=None):
    manager.state.clear()
    manager.state.update({"user": user, "sessions": {}, "clients": {}, "revoked": [], "counters": {}})
    manager.fails.clear()


class LiveServer:
    def __init__(self, tls=None):
        self.server = manager.Server(("127.0.0.1", 0), manager.Handler, *([tls] if tls else []))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def request(self, method, path, body=None, headers=None, context=None):
        conn = (http.client.HTTPSConnection("127.0.0.1", self.port, context=context, timeout=10) if context
                else http.client.HTTPConnection("127.0.0.1", self.port, timeout=10))
        h = {"X-Requested-With": "vpn", **(headers or {})}
        data = None if body is None else json.dumps(body).encode()
        if data is not None:
            h["Content-Type"] = "application/json"
        try:
            conn.request(method, path, data, h)
            r = conn.getresponse()
            raw = r.read()
            try:
                payload = json.loads(raw)
            except ValueError:
                payload = raw
            return r.status, payload, r
        finally:
            conn.close()
