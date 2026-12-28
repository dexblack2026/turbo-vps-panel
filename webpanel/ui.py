"""HTML/CSS/JS only. Logic မပါ။ UI ပြင်ချင်ရင် ဒီဖိုင်ကိုသာ ပြင်ပါ။"""
import html


def esc(s):
    return html.escape(str(s), quote=True)


CSS = """
:root{color-scheme:dark;--bg:#070b14;--card:#0d1424;--line:#1c2840;--txt:#e8eefc;--mut:#8796b4;--a1:#22d3ee;--a2:#8b5cf6;--ok:#34d399;--bad:#f87171}
*{box-sizing:border-box}
body{margin:0;font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--txt);min-height:100vh;
background:radial-gradient(900px 480px at 90% -10%,rgba(139,92,246,.2),transparent 60%),var(--bg)}
main{max-width:860px;margin:0 auto;padding:16px 14px 40px}
.top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
.logo{font-weight:900;letter-spacing:.2em;font-size:22px;background:linear-gradient(90deg,var(--a1),var(--a2));-webkit-background-clip:text;background-clip:text;color:transparent}
nav{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
nav a{color:var(--mut);text-decoration:none;padding:6px 12px;border-radius:999px;font-weight:600;font-size:14px}
nav a.on{color:#fff;background:rgba(139,92,246,.22)}
h1{font-size:20px;margin:14px 0 4px}
h2{font-size:12px;color:var(--mut);letter-spacing:.14em;text-transform:uppercase;margin:22px 0 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px;margin:10px 0}
.pill{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:700;border:1px solid var(--line)}
.pill.ok{color:var(--ok);border-color:rgba(52,211,153,.4)}
.pill.bad{color:var(--bad);border-color:rgba(248,113,113,.4)}
input,select{font:inherit;width:100%;padding:10px 12px;margin:4px 0 12px;border-radius:10px;border:1px solid var(--line);background:#0a1020;color:var(--txt)}
label{display:block;font-size:13px;color:var(--mut);font-weight:600}
button{font:inherit;font-weight:600;padding:9px 16px;border-radius:10px;border:1px solid var(--line);background:#16203a;color:var(--txt);cursor:pointer}
button:disabled{opacity:.5;cursor:wait}
.pri{border:0;color:#06101c;background:linear-gradient(90deg,var(--a1),var(--a2))}
.dng{background:#3a1620;color:#fecaca;border-color:#7a2a38}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
form{margin:0}
.flash{padding:10px 14px;border-radius:12px;border:1px solid;margin:12px 0;font-weight:600}
.flash.ok{color:var(--ok);border-color:rgba(52,211,153,.4)}
.flash.bad{color:var(--bad);border-color:rgba(248,113,113,.4)}
pre{white-space:pre-wrap;word-break:break-all;background:#060a14;border:1px solid var(--line);padding:12px;border-radius:12px;font-size:12px;max-height:50vh;overflow:auto}
table{width:100%;border-collapse:collapse}
td,th{text-align:left;padding:8px;border-bottom:1px solid var(--line);font-size:14px}
.mut{color:var(--mut)}
.auth{margin:12vh auto;max-width:380px}
"""

JS = """
(function () {
  var btn = document.getElementById('up');
  if (!btn) return;
  var out = document.getElementById('msg');
  btn.addEventListener('click', async function () {
    var f = document.getElementById('file').files[0];
    if (!f) { out.textContent = '.py ဖိုင် ရွေးပါ'; return; }
    btn.disabled = true;
    out.textContent = 'စစ်ဆေးပြီး install လုပ်နေပါတယ်… ခဏစောင့်ပါ';
    try {
      var body = {
        csrf: document.getElementById('csrf').value,
        filename: f.name,
        source: await f.text(),
        token: document.getElementById('token').value,
        chat_id: document.getElementById('chat').value
      };
      var r = await fetch('/api/upload', {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
      var j = await r.json();
      out.textContent = j.message;
      if (j.ok) setTimeout(function () { location.reload(); }, 1000);
    } catch (e) {
      out.textContent = 'Error: ' + e;
    } finally {
      btn.disabled = false;
    }
  });
})();
"""


def page(title, body, nonce):
    return ("<!doctype html><html lang=my><head><meta charset=utf-8>"
            "<meta name=viewport content='width=device-width,initial-scale=1'>"
            "<meta name=robots content='noindex,nofollow'>"
            "<title>" + esc(title) + "</title><style>" + CSS + "</style></head>"
            "<body><main>" + body + "</main><script nonce='" + nonce + "'>" + JS + "</script></body></html>")


def _flash(f):
    if not f:
        return ""
    return "<div class='flash %s'>%s</div>" % (esc(f[0]), esc(f[1]))


def _nav(role, active, csrf):
    links = [("/", "Dashboard", "dash")]
    if role == "admin":
        links.append(("/admin", "Admin", "admin"))
    items = "".join("<a href='%s'%s>%s</a>" % (h, " class=on" if k == active else "", n)
                    for h, n, k in links)
    return ("<div class=top><div class=logo>⚡ TURBO</div><nav>" + items +
            "<form method=post action=/logout><input type=hidden name=csrf value='%s'>"
            "<button>Logout</button></form></nav></div>") % esc(csrf)


MSG = {"bad": "Username / password မှားနေပါတယ်",
       "locked": "ကြိုးစားမှု များနေလို့ ၅ မိနစ် ခဏစောင့်ပါ"}


def login_page(err, nonce):
    m = MSG.get(err, "")
    alert = "<div class='flash bad'>%s</div>" % esc(m) if m else ""
    body = ("<div class=auth><div class=card><div class=logo>⚡ TURBO</div><h1>Sign in</h1>"
            + alert +
            "<form method=post action=/login>"
            "<label>Username</label><input name=user autocomplete=username required>"
            "<label>Password</label><input type=password name=pw autocomplete=current-password required>"
            "<button class=pri style='width:100%'>Login</button></form></div></div>")
    return page("TURBO · Login", body, nonce)


def dashboard(user, role, bot, state, logs, flash, csrf, nonce):
    pill = "ok" if state == "active" else "bad"
    pk = ", ".join(bot.get("packages", [])) or "—"
    tok = "Token သိမ်းပြီး" if bot.get("has_token") else "Token မရှိသေး"
    acts = "".join(
        "<form method=post action=/action><input type=hidden name=csrf value='%s'>"
        "<button name=act value=%s class='%s'>%s</button></form>" % (esc(csrf), a, c, t)
        for a, c, t in [("start", "pri", "▶ Start"), ("restart", "", "↻ Restart"), ("stop", "dng", "■ Stop")])
    body = (_nav(role, "dash", csrf) + _flash(flash) +
            "<div class=card><span class='pill %s'>%s</span> <span class=mut>%s · %s</span>"
            "<p class=mut>Packages: %s</p><div class=acts>%s</div></div>" %
            (pill, esc(state), esc(user), esc(tok), esc(pk), acts) +
            "<h2>Bot ကုတ် တင်ရန်</h2><div class=card>"
            "<input type=hidden id=csrf value='%s'>" % esc(csrf) +
            "<label>.py ဖိုင်</label><input type=file id=file accept=.py>"
            "<label>Bot token</label><input id=token type=password autocomplete=off "
            "placeholder='ပြောင်းချင်မှသာ ထည့်ပါ'>"
            "<label>Chat ID (optional)</label><input id=chat>"
            "<button id=up class=pri>Scan · Install · Run</button><p id=msg class=mut></p></div>"
            "<h2>Logs</h2><pre>%s</pre>" % esc("\n".join(logs) or "(log မရှိသေး)"))
    return page("TURBO · Dashboard", body, nonce)


def admin_page(rows, user, role, flash, csrf, nonce):
    trs = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" %
                  (esc(r["name"]), esc(r["role"]), esc(r["state"]), "yes" if r["enabled"] else "no")
                  for r in rows)
    form = ("<div class=card><form method=post action=/admin/create>"
            "<input type=hidden name=csrf value='%s'>" % esc(csrf) +
            "<label>Username</label><input name=user required>"
            "<label>Password (၁၀ လုံးနှင့်အထက်)</label><input type=password name=pw required>"
            "<label>Role</label><select name=role>"
            "<option value=user>user</option><option value=developer>developer</option>"
            "<option value=admin>admin</option></select>"
            "<button class=pri>ဖန်တီးမယ်</button></form></div>")
    body = (_nav(role, "admin", csrf) + _flash(flash) +
            "<h2>Users</h2><div class=card><table><tr><th>Name</th><th>Role</th><th>Bot</th><th>Enabled</th></tr>"
            + trs + "</table></div><h2>User အသစ်</h2>" + form)
    return page("TURBO · Admin", body, nonce)


def msg_page(text, nonce):
    return page("TURBO", "<div class=auth><div class=card>%s</div></div>" % esc(text), nonce)
