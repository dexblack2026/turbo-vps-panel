#!/usr/bin/env python3
"""TURBO Web Panel: signup/login, bot hosting, file editor, resource stats, admin."""
import shutil
import hmac, json, os, secrets, subprocess, sys, threading, time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse

import runner, scanner, ui, users

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("VPSPANEL_PORT", "8787"))
SESSION_TTL = 8 * 3600
MAX_FAILS, LOCK_SECS = 5, 300
MAX_BODY = 7_000_000  # 2 MB ဖိုင် + encoding
MB = 1024 * 1024
ALLOWED = scanner.load_allowlist(os.path.join(HERE, "allowed_packages.txt"))

SESSIONS, FAILS = {}, {}
S_LOCK = threading.Lock()
INSTALL_LOCK = threading.Lock()
STATS, STAT_LOCK = {}, threading.Lock()
SEC = {"X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff",
       "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"}


# ---------- sessions ----------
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


def cookie(sid):
    return f"sid={sid}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age={SESSION_TTL}"


# ---------- resource sampling ----------
def fmt_size(b):
    return f"{b / (10 * 1024 * MB):.1f} GB" if b >= 10 * 1024 * MB else f"{b / MB:.0f} MB"


def host_caps():
    mem = 0
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    mem = int(line.split()[1]) * 1024
                    break
    except OSError:
        pass
    st = os.statvfs("/")
    return {"mem": mem or 1, "cores": os.cpu_count() or 1, "disk": st.f_blocks * st.f_frsize}


def sample_once():
    now = time.time()
    caps = host_caps()
    usage = runner.all_usage()
    for base in list(users.list_users().values()):
      for rec in (users.slot(base, n) for n in users.BOTS):
        uid = rec["uid"]
        unlimited = users.is_unlimited(rec)
        u = usage.get(uid, {"mem": 0, "cores": 0.0})
        with STAT_LOCK:
            prev = dict(STATS.get(uid, {}))
        cap = caps["cores"] if unlimited else runner.CPU_CORES
        cpu_pct = min(100.0, u["cores"] / cap * 100)
        if unlimited:
            if now - prev.get("disk_t", 0) >= 60:
                used, disk_t = runner.disk_used(uid), now
            else:
                used, disk_t = prev.get("disk_used", 0), prev.get("disk_t", 0)
            total = caps["disk"]
        else:
            dk = runner.disk(uid)
            used, total, disk_t = dk["used"], dk["total"], now
        with STAT_LOCK:
            STATS[uid] = {"cpu_pct": cpu_pct, "mem": u["mem"],
                          "disk_used": used, "disk_total": total, "disk_t": disk_t,
                          "running": runner.state(uid) == "active"}


def sampler():
    while True:
        try:
            sample_once()
        except Exception:
            pass
        time.sleep(5)


def people():
    """account စုစုပေါင်း နဲ့ နောက်ဆုံး ၅ မိနစ်အတွင်း သုံးနေသူ"""
    with S_LOCK:
        online = {x["user"] for x in SESSIONS.values() if time.time() - x.get("seen", 0) < 300}
    return {"total": len(users.list_users()), "online": len(online)}


def health():
    """VPS တစ်ခုလုံးရဲ့ အသုံးပြုနှုန်း %"""
    cpu = min(100, round(os.getloadavg()[0] / (os.cpu_count() or 1) * 100))
    try:
        with open("/proc/meminfo") as f:
            m = {l.split(":")[0]: int(l.split()[1]) for l in f}
        ram = round((1 - m["MemAvailable"] / m["MemTotal"]) * 100)
    except (OSError, KeyError):
        ram = 0
    d = shutil.disk_usage("/")
    return {"cpu": cpu, "ram": ram, "disk": round(d.used / d.total * 100)}


def allowed():
    return ALLOWED | {scanner.norm(x) for x in users.settings().get("extra_packages", "").split()}


def note_install(uid, text):
    os.makedirs(runner.log_dir(uid), mode=0o700, exist_ok=True)
    with open(runner.install_log(uid), "a", encoding="utf-8") as f:
        f.write(time.strftime("[%H:%M:%S] ", time.gmtime(time.time() + 6.5 * 3600)) + text + "\n")


def install_text(uid):
    try:
        with open(runner.install_log(uid), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 8000))
            return f.read().decode("utf-8", "replace")
    except OSError:
        return ""


def server_info():
    now = time.gmtime(time.time() + 6.5 * 3600)  # Myanmar time (UTC+6:30)
    try:
        with open("/proc/uptime") as f:
            sec = int(float(f.read().split()[0]))
    except OSError:
        sec = 0
    return {"server_time": time.strftime("%Y-%m-%d %H:%M", now),
            "server_up": f"{sec // 86400}d {sec % 86400 // 3600}h {sec % 3600 // 60}m"}


def view(rec):
    uid = rec["uid"]
    unlimited = users.is_unlimited(rec)
    caps = host_caps()
    with STAT_LOCK:
        st = dict(STATS.get(uid, {}))
    cpu, mem, used = st.get("cpu_pct", 0.0), st.get("mem", 0), st.get("disk_used", 0)
    mem_cap = caps["mem"] if unlimited else runner.MEM_BYTES
    disk_cap = caps["disk"] if unlimited else users.DISK_MB * MB
    mem_pct = min(100.0, mem / mem_cap * 100)
    disk_pct = min(100.0, used / disk_cap * 100) if disk_cap else 0.0
    return {
        **server_info(), **people(), "install_log": install_text(uid), "health": health(), "domain": users.settings().get("site_domain", ""), "notice": users.settings()["notice"],
        "unlimited": unlimited, "running": st.get("running", False),
        "cpu_pct": round(cpu, 1), "cpu_center": f"{cpu:.0f}%",
        "cpu_detail": "of host" if unlimited else f"{cpu:.1f}% of 0.5 core",
        "mem_pct": round(mem_pct, 1), "mem_center": f"{mem_pct:.0f}%",
        "mem_detail": f"{fmt_size(mem)} / {'Unlimited' if unlimited else '512 MB'}",
        "disk_pct": round(disk_pct, 1), "disk_center": f"{disk_pct:.0f}%",
        "disk_detail": f"{fmt_size(used)} / {'Unlimited' if unlimited else fmt_size(disk_cap)}",
    }


def plan_of(s, rec):
    if users.is_unlimited(rec):
        return {"username": s["user"], "role": rec["role"], "ram": "Unlimited",
                "cpu": "Unlimited", "disk": "Unlimited", "tasks": "Unlimited"}
    return {"username": s["user"], "role": rec["role"], "ram": "1 GB",
            "cpu": "0.5 core", "disk": f"{users.DISK_MB} MB", "tasks": str(runner.TASKS)}


# ---------- HTTP ----------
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
        if s and rec:
            s["seen"] = time.time()
        return (s, users.slot(rec, s.get("slot", 1))) if rec and not rec.get("banned") else (None, None)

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
        path, q = url.path, parse_qs(url.query)
        cfg = users.settings()
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        dom = cfg.get("site_domain", "")
        if dom and host != cfg.get("panel_host") and host.endswith("." + dom):
            name = host[:-len(dom) - 1]
            if name not in ("www", "panel"):
                # username ထဲက _ ကို domain မှာ - နဲ့ရေးတယ်
                return self.site("/site/%s/%s" % (name.replace("-", "_"), path.lstrip("/")))
        if path.startswith("/site/"):
            return self.site(path)
        nonce = secrets.token_urlsafe(16)
        if path == "/login":
            return self.out(200, ui.login_page(q.get("e", [""])[0], nonce,
                                               users.settings()["signup_open"]), nonce=nonce)
        if path == "/signup":
            cfg = users.settings()
            if not cfg["signup_open"]:
                return self.out(200, ui.msg_page("အကောင့်ဖွင့်ခြင်း လောလောဆယ် ပိတ်ထားပါတယ်", nonce), nonce=nonce)
            return self.out(200, ui.signup_page("", nonce, bool(cfg["invite_code"])), nonce=nonce)

        s, rec = self.current()
        if not s:
            if path.startswith("/api/"):
                return self.out(401, '{"ok": false, "message": "login လိုပါတယ်"}', "application/json")
            return self.go("/login")
        uid = rec["uid"]

        if path == "/api/stats":
            return self.out(200, json.dumps(view(rec)), "application/json")
        if path == "/":
            base = users.get(s["user"])
            bots = [(n, users.slot(base, n).get("bot", {}), runner.state(users.slot(base, n)["uid"]))
                    for n in users.BOTS]
            return self.out(200, ui.home_page(s["user"], rec["role"], bots, pop_flash(s), s["csrf"],
                                              nonce, view(rec)), nonce=nonce)
        if path == "/bot":
            n = 2 if q.get("n") == ["2"] else 1
            b = users.slot(users.get(s["user"]), n)
            try:
                users.mount_disk(b["uid"], b["sysuser"], b["role"])
            except (subprocess.CalledProcessError, OSError):
                set_flash(s, "bad", "Bot disk ဖန်တီးမရပါ (VPS disk စစ်ပါ)")
                return self.go("/")
            s["slot"] = n
            return self.go("/manage")
        if path in ("/website", "/website/edit"):
            base = users.get(s["user"])  # website ဖိုင်တွေက Bot 1 folder ထဲမှာ
            names = str(runner.list_files(base["uid"]))
            if path == "/website/edit":
                f = q.get("f", [""])[0]
                starter = {"index.html": "<!doctype html>\n<meta charset=utf-8>\n<meta name=viewport content=\"width=device-width,initial-scale=1\">\n<link rel=stylesheet href=style.css>\n<h1>Hello</h1>\n<script src=script.js></script>\n",
                           "style.css": "body{font-family:sans-serif;padding:20px}\n", "script.js": "\n"}
                if f not in starter:
                    return self.go("/website")
                if f not in names:
                    runner.write_file(base["uid"], base["sysuser"], f, starter[f].encode("utf-8"))
                s["slot"] = 1
                return self.go("/edit?f=" + f)
            s["slot"] = 1  # ဒီ page ကနေ ဖန်တီး/ပြင်တာ website folder ထဲ ဝင်ရမယ်
            files = [x for x in runner.list_files(base["uid"]) if x[0].endswith((".html", ".css", ".js", ".svg"))]
            dom = users.settings().get("site_domain", "")
            url = ("https://%s.%s/" % (s["user"].replace("_", "-"), dom)) if dom else (
                "https://%s/site/%s/" % (self.headers.get("Host", ""), s["user"]))
            return self.out(200, ui.website_page(rec["role"], url, "index.html" in names, s["csrf"], nonce, files), nonce=nonce)
        if path == "/manage":
            return self.out(200, ui.dashboard(rec.get("slot", 1), rec["role"], rec.get("bot", {}),
                                              runner.state(uid), runner.tail_log(uid),
                                              pop_flash(s), s["csrf"], nonce, view(rec),
                                              plan_of(s, rec)), nonce=nonce)
        if path == "/logs/clear":          # GET ဖြင့် ဝင်ရင် dashboard သို့ ပြန်ပို့
            return self.go("/")
        if path == "/files":
            return self.out(200, ui.files_page(runner.list_files(uid), pop_flash(s), s["csrf"],
                                               nonce, rec["role"], s["user"]), nonce=nonce)
        if path == "/edit":
            name = q.get("f", [""])[0]
            try:
                name = runner.safe_name(name)
                content = runner.read_file(uid, name)
            except (runner.RunError, OSError):
                set_flash(s, "bad", "ဖိုင်ကို မဖွင့်နိုင်ပါ")
                return self.go("/files")
            return self.out(200, ui.edit_page(name, content, pop_flash(s), s["csrf"], nonce,
                                              rec["role"], runner.state(uid) == "active"), nonce=nonce)
        if path == "/admin":
            if rec["role"] != "admin":
                return self.out(403, ui.msg_page("ခွင့်မရှိပါ", nonce), nonce=nonce)
            rows = [{"name": n, "banned": r.get("banned", False), "role": r["role"], "state": "active" if any(runner.state(users.slot(r, b)["uid"]) == "active" for b in users.BOTS) else "inactive"}
                    for n, r in sorted(users.list_users().items())]
            return self.out(200, ui.admin_page(rows, users.settings(), pop_flash(s),
                                               s["csrf"], nonce, rec["role"]), nonce=nonce)
        self.out(404, "not found", ctype="text/plain")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/login":
            return self.login()
        if path == "/signup":
            return self.signup()
        if path == "/logout":
            with S_LOCK:
                SESSIONS.pop(self.sid(), None)
            return self.go("/login", extra=[("Set-Cookie", "sid=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict")])
        s, rec = self.current()
        if not s:
            if path.startswith("/api/"):
                return self.out(401, '{"ok": false, "message": "login လိုပါတယ်"}', "application/json")
            return self.go("/login")
        routes = {"/api/upload": self.api_upload, "/run": self.run_file, "/action": self.action, "/save": self.save_file,
                  "/newfile": self.new_file, "/delete": self.delete_file,
                  "/admin/create": self.admin_create, "/admin/role": self.admin_role,
                  "/admin/settings": self.admin_settings, "/logs/clear": self.clear_logs,
                  "/admin/manage": self.admin_manage,
                  "/admin/notice": self.admin_notice,
                  "/admin/domain": self.admin_domain,
                  "/admin/packages": self.admin_packages}
        fn = routes.get(path)
        if not fn:
            return self.out(404, "not found", ctype="text/plain")
        fn(s, rec)

    # ----- auth -----
    def login(self):
        f = self.form()
        ip = self.headers.get("CF-Connecting-IP") or self.client_address[0]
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
        self.go("/", extra=[("Set-Cookie", cookie(new_session(f.get("user", ""))))])

    def signup(self):
        cfg = users.settings()
        if not cfg["signup_open"]:
            return self.out(200, ui.msg_page("အကောင့်ဖွင့်ခြင်း ပိတ်ထားပါတယ်", secrets.token_urlsafe(8)))
        nonce = secrets.token_urlsafe(16)
        f = self.form()
        need_inv = bool(cfg["invite_code"])
        err = None
        if need_inv and not hmac.compare_digest(f.get("invite", ""), cfg["invite_code"]):
            err = "Invite code မှားနေပါတယ်"
        elif f.get("pw", "") != f.get("pw2", ""):
            err = "Password နှစ်ခု မတူပါ"
        if not err:
            try:
                users.create_user(f.get("user", ""), f.get("pw", ""), "user")
            except ValueError as e:
                err = str(e)
            except subprocess.CalledProcessError:
                err = "အကောင့်ဖန်တီးမရပါ (server log ကြည့်ပါ)"
        if err:
            return self.out(200, ui.signup_page(err, nonce, need_inv, f.get("user", "")), nonce=nonce)
        self.go("/", extra=[("Set-Cookie", cookie(new_session(f.get("user", ""))))])

    # ----- bots -----
    def _start(self, rec):
        runner.start(rec["uid"], rec["sysuser"], runner.venv_py(rec["uid"]),
                     unlimited=users.is_unlimited(rec))

    def api_upload(self, s, rec):
        def reply(code, ok, msg):
            self.out(code, json.dumps({"ok": ok, "message": msg}, ensure_ascii=False), "application/json")

        body = self.json_body()
        if body is None:
            return reply(400, False, "request မမှန်ပါ")
        if not hmac.compare_digest(str(body.get("csrf", "")), s["csrf"]):
            return reply(403, False, "Session expired — refresh လုပ်ပါ")
        source = str(body.get("source", "")).encode("utf-8")
        if len(source) > scanner.MAX_BYTES:
            return reply(400, False, "ဖိုင် 2 MB ထက်ကြီးနေတယ်")
        try:
            name = runner.safe_name(os.path.basename(str(body.get("filename", ""))))
            with INSTALL_LOCK:
                runner.write_file(rec["uid"], rec["sysuser"], name, source)
        except (runner.RunError, OSError):
            return reply(400, False, "ဖိုင်နာမည်မှာ space/အထူးစာလုံး မပါရပါ")
        reply(200, True, name + " တင်ပြီးပါပြီ")

    def run_file(self, s, rec):
        f = self.form()
        if not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "CSRF", ctype="text/plain")
        token = f.get("token", "").strip()
        has_token = bool(token) or rec.get("bot", {}).get("has_token", False)
        uid, sysuser = rec["uid"], rec["sysuser"]
        try:
            name = runner.safe_name(f.get("name", ""))
            if not name.endswith(".py"):
                raise runner.RunError(".py ဖိုင်သာ run လို့ရပါတယ်")
            note_install(uid, name + " စစ်ဆေးနေသည်")
            source = runner.read_file(uid, name).encode("utf-8")
            packages = scanner.scan(source, allowed())
            if not has_token:
                raise runner.RunError("Bot token ထည့်ပါ")
            with INSTALL_LOCK:
                if token:
                    runner.write_env(uid, token, f.get("chat_id", "").strip())
                note_install(uid, "Scan OK · install: " + (", ".join(packages) or "package မလို"))
                runner.prepare(uid, sysuser, source, packages)
                self._start(rec)
                note_install(uid, "✔ Install ပြီး · bot run နေပါပြီ")
        except (runner.RunError, scanner.ScanError, OSError) as e:
            note_install(uid, "✖ " + str(e))
            set_flash(s, "bad", str(e))
            return self.go("/manage")
        users.update_bot(s["user"], n=rec.get("slot", 1), packages=packages, enabled=True, has_token=has_token)
        set_flash(s, "ok", name + " run နေပါပြီ")
        self.go("/manage")

    def action(self, s, rec):
        f = self.form()
        if not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "CSRF", ctype="text/plain")
        act, uid = f.get("act", ""), rec["uid"]
        with INSTALL_LOCK:
            try:
                if act == "stop":
                    runner.stop(uid)
                    users.update_bot(s["user"], n=rec.get("slot", 1), enabled=False)
                    set_flash(s, "ok", "ရပ်လိုက်ပါပြီ")
                elif act in ("start", "restart"):
                    if not runner.ready(uid):
                        set_flash(s, "bad", "Bot ဖိုင် သို့မဟုတ် token မရှိသေးပါ — အရင်တင်ပါ")
                    else:
                        self._start(rec)
                        users.update_bot(s["user"], n=rec.get("slot", 1), enabled=True)
                        set_flash(s, "ok", "Run လိုက်ပါပြီ")
                else:
                    set_flash(s, "bad", "Action မမှန်ပါ")
            except runner.RunError as e:
                set_flash(s, "bad", str(e))
        self.go("/manage")

    # ----- files -----
    def save_file(self, s, rec):
        f = self.form()
        if not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "CSRF", ctype="text/plain")
        name = ""
        try:
            name = runner.safe_name(f.get("name", ""))
            data = f.get("content", "").replace("\r\n", "\n").encode("utf-8")
            if len(data) > scanner.MAX_BYTES:
                raise runner.RunError("ဖိုင် 2 MB ထက်ကြီးနေတယ်")
            restarted = False
            uid, sysuser = rec["uid"], rec["sysuser"]
            with INSTALL_LOCK:
                if name.endswith(".py"):
                    packages = scanner.scan(data, allowed())
                    if name == "bot.py":
                        runner.prepare(uid, sysuser, data, packages)
                        users.update_bot(s["user"], n=rec.get("slot", 1), packages=packages)
                        if runner.state(uid) == "active":
                            self._start(rec)
                            restarted = True
                    else:
                        runner.write_file(uid, sysuser, name, data)
                        if packages:
                            runner.install(uid, sysuser, packages)
                else:
                    runner.write_file(uid, sysuser, name, data)
            set_flash(s, "ok", "သိမ်းပြီးပါပြီ" + (" · bot ပြန် run ပြီးပါပြီ" if restarted else ""))
        except (scanner.ScanError, runner.RunError) as e:
            set_flash(s, "bad", str(e))
        except OSError:
            set_flash(s, "bad", "သိမ်းလို့ မရပါ")
        self.go("/edit?f=" + quote(name) if name else "/files")

    def new_file(self, s, rec):
        f = self.form()
        if not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "CSRF", ctype="text/plain")
        try:
            name = runner.safe_name(f.get("name", ""))
            if runner.exists(rec["uid"], name):
                raise runner.RunError("ဖိုင်နာမည် ရှိပြီးသား")
            runner.write_file(rec["uid"], rec["sysuser"], name, b"")
            return self.go("/edit?f=" + quote(name))
        except (runner.RunError, OSError) as e:
            set_flash(s, "bad", str(e) if isinstance(e, runner.RunError) else "ဖန်တီးမရပါ")
        self.go("/files")

    def delete_file(self, s, rec):
        f = self.form()
        if not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "CSRF", ctype="text/plain")
        try:
            name = runner.safe_name(f.get("name", ""))
            if f.get("confirm", "") != name:
                raise runner.RunError("အတည်ပြုစာသား မတူပါ")
            runner.delete_file(rec["uid"], name)
            set_flash(s, "ok", f"{name} ကို ဖျက်ပြီးပါပြီ")
        except (runner.RunError, OSError) as e:
            set_flash(s, "bad", str(e) if isinstance(e, runner.RunError) else "ဖျက်မရပါ")
        self.go("/files")

    # ----- admin -----
    def admin_create(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        try:
            users.create_user(f.get("user", ""), f.get("pw", ""), f.get("role", "user"))
            set_flash(s, "ok", "User ဖန်တီးပြီးပါပြီ")
        except ValueError as e:
            set_flash(s, "bad", str(e))
        except subprocess.CalledProcessError:
            set_flash(s, "bad", "User ဖန်တီးမရပါ (log ကြည့်ပါ)")
        self.go("/admin")

    def admin_role(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        try:
            users.set_role(f.get("user", ""), f.get("role", "user"), s["user"])
            set_flash(s, "ok", "Role ပြောင်းပြီးပါပြီ (admin ဖြစ်သွားရင် bot ကို ပြန် Start လုပ်ပါ)")
        except (ValueError, subprocess.CalledProcessError) as e:
            set_flash(s, "bad", str(e) if isinstance(e, ValueError) else "ပြောင်းမရပါ (log ကြည့်ပါ)")
        self.go("/admin")

    def clear_logs(self, s, rec):
        f = self.form()
        if not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "CSRF", ctype="text/plain")
        try:
            runner.clear_log(rec["uid"])
            set_flash(s, "ok", "Logs ရှင်းပြီးပါပြီ")
        except OSError:
            set_flash(s, "bad", "Logs ရှင်းလို့ မရပါ")
        self.go("/")

    def admin_manage(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        name, act = f.get("user", ""), f.get("act", "")
        target = users.get(name)
        if not target or users.is_unlimited(target) or f.get("confirm") != "1":
            set_flash(s, "bad", "User ရွေးပြီး အတည်ပြုပါ (admin ကို လုပ်မရပါ)")
            return self.go("/admin")
        try:
            if act in ("stop", "ban"):
                if act == "ban":
                    users.set_banned(name, True)
                for b in users.BOTS:
                    runner.stop(users.slot(target, b)["uid"])
                    users.update_bot(name, n=b, enabled=False)
            elif act == "unban":
                users.set_banned(name, False)
            elif act == "clear":
                clear_user(name)
            elif act == "delete":
                for b in (2, 1):
                    runner.delete_data(users.slot(target, b))
                users.remove(name)
                with S_LOCK:
                    for sid in [k for k, v in SESSIONS.items() if v["user"] == name]:
                        del SESSIONS[sid]
            else:
                raise ValueError(act)
            set_flash(s, "ok", f"{name}: {act} ပြီးပါပြီ")
        except (ValueError, OSError, subprocess.CalledProcessError):
            set_flash(s, "bad", "မအောင်မြင်ပါ (log ကြည့်ပါ)")
        self.go("/admin")

    def site(self, path):
        """user website: /site/<username>/<file>  (sandbox — panel cookie ကို မထိနိုင်)"""
        parts = path.split("/")
        types = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml"}
        name = "/".join(parts[3:])
        if not name or name.endswith("/"):
            name += "index.html"
        ext = os.path.splitext(name)[1]
        rec = users.get(parts[2]) if len(parts) > 2 else None
        if len(parts) == 3:  # relative link အလုပ်လုပ်ဖို့ / ထည့်
            return self.go(path + "/")
        try:
            if not rec or rec.get("banned") or ext not in types:
                raise OSError
            data = runner.read_file(rec["uid"], name).encode("utf-8")
        except (OSError, runner.RunError):
            return self.out(404, "not found", ctype="text/plain")
        self.send_response(200)
        self.send_header("Content-Type", types[ext] + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "sandbox allow-scripts allow-forms allow-popups")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def admin_packages(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        names = f.get("packages", "").split()[:50]
        if all(n[0].isalnum() and all(c.isalnum() or c in "._-" for c in n) for n in names):
            users.save_settings(extra_packages="\n".join(names))
            set_flash(s, "ok", "Package စာရင်း သိမ်းပြီးပါပြီ")
        else:
            set_flash(s, "bad", "Package နာမည် မမှန်ပါ")
        self.go("/admin")

    def admin_domain(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        dom = f.get("domain", "").strip().lower().strip(".")
        if dom and not all(c.isalnum() or c in ".-" for c in dom):
            set_flash(s, "bad", "Domain မမှန်ပါ")
        else:
            users.save_settings(site_domain=dom, panel_host=(self.headers.get("Host") or "").split(":")[0].lower())
            set_flash(s, "ok", "Domain သိမ်းပြီးပါပြီ")
        self.go("/admin")

    def admin_notice(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        users.save_settings(notice=f.get("notice", "").strip()[:1000])
        set_flash(s, "ok", "အသိပေးစာ သိမ်းပြီးပါပြီ")
        self.go("/admin")

    def admin_settings(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or not hmac.compare_digest(f.get("csrf", ""), s["csrf"]):
            return self.out(403, "forbidden", ctype="text/plain")
        users.save_settings(signup_open=f.get("signup_open") == "1",
                            invite_code=f.get("invite_code", "").strip())
        set_flash(s, "ok", "Settings သိမ်းပြီးပါပြီ")
        self.go("/admin")


def clear_user(name):
    rec = users.get(name)
    for b in users.BOTS:
        r = users.slot(rec, b)
        if b == 1 or os.path.isdir(users.user_dir(r["uid"])):
            runner.clear_data(r)
            users.update_bot(name, n=b, packages=[], enabled=False, has_token=False)


def main():
    if sys.argv[1:] == ["--list-users"]:
        for name, r in sorted(users.list_users().items()):
            print(f"  {name}  ({r['role']})")
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--clear-data":
        db = users.list_users()
        # --all = admin မဟုတ်တဲ့ user အားလုံး
        names = [n for n, r in db.items() if not users.is_unlimited(r)] if sys.argv[2] == "--all" else [sys.argv[2]]
        for name in names:
            if name not in db:
                print("error: user မရှိပါ", file=sys.stderr)
                sys.exit(1)
            clear_user(name)
            print("cleared:", name)
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--create-admin":
        pw = sys.stdin.readline().rstrip("\n")
        try:
            users.create_user(sys.argv[2], pw, "admin")
        except ValueError as e:
            print("error:", e, file=sys.stderr)
            sys.exit(1)
        print("admin created:", sys.argv[2])
        return
    users.ensure_dirs()
    users.mount_all()
    threading.Thread(target=sampler, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
