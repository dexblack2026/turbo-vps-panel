#!/usr/bin/env python3
"""TURBO Web Panel: login, per-user bot hosting (upload → scan → install → run)."""
import json, os, secrets, subprocess, sys, threading, time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import runner, scanner, ui, users

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("VPSPANEL_PORT", "8787"))
SESSION_TTL = 8 * 3600
MAX_FAILS, LOCK_SECS = 5, 300
MAX_BODY = 400_000
ALLOWED = scanner.load_allowlist(os.path.join(HERE, "allowed_packages.txt"))

SESSIONS, FAILS = {}, {}
S_LOCK = threading.Lock()
INSTALL_LOCK = threading.Lock()
MB = 1024 * 1024
STATS, STAT_LOCK = {}, threading.Lock()
SEC = {"X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff",
       "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"}


def csp(nonce):
    script = f"'nonce-{nonce}'" if nonce else "'none'"
    return (f"default-src 'none'; style-src 'unsafe-inline'; script-src {script}; "
            "connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")


def new_session(username):
    sid = secrets.token_urlsafe(32)
    with S_LOCK:
        SESSIONS[sid] = {"user": username, "csrf": secrets.token_urlsafe(24),
                         "exp": time.time() + SESSION_TTL, "flash": None}
    return sid


def get_session(sid):
    with S_LOCK:
        s = SESSIONS.get(sid)
        if s and s["exp"] > time.time():
            return s
        SESSIONS.pop(sid, None)
        return None


def set_flash(s, kind, msg):
    with S_LOCK:
        s["flash"] = (kind, msg)


def pop_flash(s):
    with S_LOCK:
        f, s["flash"] = s["flash"], None
    return f


def sample_once():
    now = time.time()
    for rec in users.list_users().values():
        uid = rec["uid"]
        u = runner.usage(uid)
        dk = runner.disk(uid)
        with STAT_LOCK:
            prev = dict(STATS.get(uid, {}))
        cpu_pct = 0.0
        if prev.get("t") and u["cpu_ns"] > 0 and u["cpu_ns"] >= prev.get("cpu_ns", 0):
            dt = now - prev["t"]
            if dt > 0:
                cores = (u["cpu_ns"] - prev["cpu_ns"]) / 1e9 / dt
                cpu_pct = min(100.0, cores / runner.CPU_CORES * 100)
        with STAT_LOCK:
            STATS[uid] = {"t": now, "cpu_ns": u["cpu_ns"], "cpu_pct": cpu_pct,
                          "mem": u["mem"], "disk_used": dk["used"],
                          "disk_total": dk["total"], "running": u["active"]}


def sampler():
    while True:
        try:
            sample_once()
        except Exception:
            pass
        time.sleep(5)


def view(uid):
    with STAT_LOCK:
        st = dict(STATS.get(uid, {}))
    mem, used = st.get("mem", 0), st.get("disk_used", 0)
    total = st.get("disk_total") or users.DISK_MB * MB
    cpu = st.get("cpu_pct", 0.0)
    return {
        "cpu_pct": round(cpu, 1), "cpu_text": "%.1f%% of 0.5 core" % cpu,
        "mem_pct": min(100.0, mem / runner.MEM_BYTES * 100),
        "mem_text": "%.0f / 512 MB" % (mem / MB),
        "disk_pct": min(100.0, used / total * 100) if total else 0.0,
        "disk_text": "%.0f / %d MB" % (used / MB, total // MB),
        "running": st.get("running", False),
    }


class H(BaseHTTPRequestHandler):
    server_version = "TURBO"
    sys_version = ""

    def log_message(self, *a):
        pass

    def sid(self):
        c = SimpleCookie(self.headers.get("Cookie", ""))
        return c["sid"].value if "sid" in c else ""

    def current(self):
        s = get_session(self.sid())
        rec = users.get(s["user"]) if s else None
        return (s, rec) if rec else (None, None)

    def out(self, code, body, ctype="text/html; charset=utf-8", nonce=None, extra=()):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", csp(nonce))
        for k, v in list(SEC.items()) + list(extra):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def go(self, loc, extra=()):
        self.send_response(303)
        self.send_header("Location", loc)
        self.send_header("Content-Length", "0")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()

    def _raw(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            return b""
        return self.rfile.read(n)

    def form(self):
        raw = self._raw().decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

    def json_body(self):
        try:
            obj = json.loads(self._raw() or b"null")
        except ValueError:
            return None
        return obj if isinstance(obj, dict) else None

    def do_GET(self):
        url = urlparse(self.path)
        nonce = secrets.token_urlsafe(16)
        if url.path == "/login":
            err = parse_qs(url.query).get("e", [""])[0]
            return self.out(200, ui.login_page(err, nonce), nonce=nonce)
        s, rec = self.current()
        if not s:
            return self.go("/login")
        if url.path == "/api/stats":
            return self.out(200, json.dumps(view(rec["uid"])), "application/json")
        if url.path == "/":
            uid = rec["uid"]
            plan = {"username": s["user"], "role": rec["role"],
                    "ram": "%d MB" % (runner.MEM_BYTES // MB),
                    "cpu": "%s core" % runner.CPU_CORES,
                    "disk": "%d MB" % users.DISK_MB,
                    "tasks": str(runner.TASKS)}
            return self.out(200, ui.dashboard(s["user"], rec["role"], rec.get("bot", {}),
                                              runner.state(uid), runner.tail_log(uid),
                                              pop_flash(s), s["csrf"], nonce,
                                              view(uid), plan), nonce=nonce)
        if url.path == "/admin":
            if rec["role"] != "admin":
                return self.out(403, ui.msg_page("ခွင့်မရှိပါ", nonce), nonce=nonce)
            rows = [{"name": n, "role": r["role"], "state": runner.state(r["uid"]),
                     "enabled": r.get("bot", {}).get("enabled", False)}
                    for n, r in sorted(users.list_users().items())]
            return self.out(200, ui.admin_page(rows, s["user"], rec["role"], pop_flash(s),
                                               s["csrf"], nonce), nonce=nonce)
        self.out(404, "not found", ctype="text/plain")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/login":
            return self.login()
        if path == "/logout":
            with S_LOCK:
                SESSIONS.pop(self.sid(), None)
            return self.go("/login", extra=[("Set-Cookie",
                           "sid=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict")])
        s, rec = self.current()
        if not s:
            if path.startswith("/api/"):
                return self.out(401, '{"ok": false, "message": "login လိုပါတယ်"}', "application/json")
            return self.go("/login")
        if path == "/api/upload":
            return self.api_upload(s, rec)
        if path == "/action":
            return self.action(s, rec)
        if path == "/admin/create":
            return self.admin_create(s, rec)
        self.out(404, "not found", ctype="text/plain")

    def login(self):
        f = self.form()
        ip = self.client_address[0]
        with S_LOCK:
            fails, locked = FAILS.get(ip, (0, 0))
        if locked > time.time():
            return self.go("/login?e=locked")
        if not users.verify(f.get("user", ""), f.get("pw", "")):
            with S_LOCK:
                fails += 1
                FAILS[ip] = (0, time.time() + LOCK_SECS) if fails >= MAX_FAILS else (fails, 0)
            return self.go("/login?e=bad")
        with S_LOCK:
            FAILS.pop(ip, None)
        sid = new_session(f.get("user", ""))
        self.go("/", extra=[("Set-Cookie", f"sid={sid}; Path=/; HttpOnly; Secure; "
                                           f"SameSite=Strict; Max-Age={SESSION_TTL}")])

    def api_upload(self, s, rec):
        def reply(code, ok, msg):
            self.out(code, json.dumps({"ok": ok, "message": msg}, ensure_ascii=False),
                     "application/json")

        body = self.json_body()
        if body is None:
            return reply(400, False, "request မမှန်ပါ")
        if body.get("csrf") != s["csrf"]:
            return reply(403, False, "Session expired — refresh လုပ်ပါ")
        fname = os.path.basename(str(body.get("filename", "")))
        if not fname.endswith(".py") or len(fname) > 100:
            return reply(400, False, "`.py` ဖိုင်သာ လက်ခံပါတယ်")

        source = str(body.get("source", "")).encode("utf-8")
        token = str(body.get("token", "")).strip()
        chat = str(body.get("chat_id", "")).strip()
        try:
            packages = scanner.scan(source, ALLOWED)
        except scanner.ScanError as e:
            return reply(400, False, str(e))
        if not token and not rec.get("bot", {}).get("has_token"):
            return reply(400, False, "Bot token ထည့်ပါ")

        uid, sysuser = rec["uid"], rec["sysuser"]
        with INSTALL_LOCK:
            try:
                if token:
                    runner.write_env(uid, token, chat)
                py = runner.prepare(uid, sysuser, source, packages)
                runner.start(uid, sysuser, py)
            except runner.RunError as e:
                return reply(500, False, str(e))
        users.update_bot(s["user"], packages=packages, enabled=True,
                         has_token=bool(token) or rec.get("bot", {}).get("has_token", False))
        reply(200, True, f"Scan OK · package {len(packages)} ခု install ပြီး bot run နေပါပြီ")

    def action(self, s, rec):
        f = self.form()
        if f.get("csrf") != s["csrf"]:
            return self.out(403, "CSRF", ctype="text/plain")
        act, uid, sysuser = f.get("act", ""), rec["uid"], rec["sysuser"]
        with INSTALL_LOCK:
            try:
                if act == "stop":
                    runner.stop(uid)
                    users.update_bot(s["user"], enabled=False)
                    set_flash(s, "ok", "ရပ်လိုက်ပါပြီ")
                elif act in ("start", "restart"):
                    if not runner.ready(uid):
                        set_flash(s, "bad", "Bot ဖိုင် သို့မဟုတ် token မရှိသေးပါ — အရင်တင်ပါ")
                    else:
                        runner.start(uid, sysuser, runner.venv_py(uid))
                        users.update_bot(s["user"], enabled=True)
                        set_flash(s, "ok", "Run လိုက်ပါပြီ")
                else:
                    set_flash(s, "bad", "Action မမှန်ပါ")
            except runner.RunError as e:
                set_flash(s, "bad", str(e))
        self.go("/")

    def admin_create(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or f.get("csrf") != s["csrf"]:
            return self.out(403, "forbidden", ctype="text/plain")
        try:
            users.create_user(f.get("user", ""), f.get("pw", ""), f.get("role", "user"))
            set_flash(s, "ok", "User ဖန်တီးပြီးပါပြီ")
        except ValueError as e:
            set_flash(s, "bad", str(e))
        except subprocess.CalledProcessError:
            set_flash(s, "bad", "User ဖန်တီးမရပါ (useradd / mount ကို စစ်ပါ)")
        self.go("/admin")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--create-admin":
        pw = sys.stdin.readline().rstrip("\n")
        try:
            users.create_user(sys.argv[2], pw, "admin")
        except ValueError as e:
            print("error:", e, file=sys.stderr)
            sys.exit(1)
        print("admin created:", sys.argv[2])
        return
    users.mount_all()
    threading.Thread(target=sampler, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
