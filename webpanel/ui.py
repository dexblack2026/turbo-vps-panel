"""UI only (HTML / CSS / JS). ဒီဖိုင်ကိုပြင်ရင် design ပြောင်းမယ်။ Logic မပါ။"""
import html

CHANNEL = "https://t.me/arsar2027"
C = 326.73          # ring circumference (r=52)


def esc(s):
    return html.escape(str(s), quote=True)


CSS = r"""
:root{color-scheme:dark;--bg:#05070d;--panel:rgba(255,255,255,.045);--line:rgba(255,255,255,.09);
--txt:#eef2ff;--mut:#8b96b3;--c1:#22d3ee;--c2:#8b5cf6;--c3:#f472b6;--ok:#34d399;--bad:#fb7185}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;color:var(--txt);background:var(--bg);
font:15px/1.6 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
background-image:radial-gradient(1000px 600px at 8% -12%,rgba(139,92,246,.24),transparent 60%),
radial-gradient(800px 500px at 100% 0%,rgba(34,211,238,.14),transparent 60%);background-attachment:fixed}
input[type=hidden]{display:none}
[id]{scroll-margin-top:80px}
.wrap{max-width:1180px;margin:0 auto;padding:18px 16px 28px}
header.bar{position:sticky;top:0;z-index:5;
background:rgba(5,7,13,.95);border-bottom:1px solid var(--line)}
.bar-in{max-width:1180px;margin:0 auto;padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:.02em;font-size:16px}
.mark{width:32px;height:32px;border-radius:10px;display:grid;place-items:center;color:#06101c;font-size:16px;
background:linear-gradient(135deg,var(--c1),var(--c2) 60%,var(--c3));box-shadow:0 6px 24px rgba(139,92,246,.35)}
nav{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.tabs{position:fixed;left:0;right:0;bottom:0;z-index:6;display:flex;justify-content:space-around;background:#0d1018;border-top:1px solid var(--line);padding:8px 4px calc(8px + env(safe-area-inset-bottom))}
.tabs a{flex:1;text-align:center;text-decoration:none;color:var(--mut);font-size:11px;font-weight:700}
.tabs a i{display:block;font-style:normal;font-size:20px;line-height:28px;width:54px;margin:0 auto;border-radius:999px}
.tabs a.on{color:var(--c1)}.tabs a.on i{background:rgba(34,211,238,.14)}
body{padding-bottom:80px}
.botc{display:block;text-decoration:none;color:var(--txt);margin-bottom:12px}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.tiles div{background:rgba(0,0,0,.3);border-radius:12px;padding:8px 10px;font-size:12px}.tiles b{display:block;font-size:14px}
.acts{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0}
.acts .btn{width:100%;text-align:center;text-decoration:none;font-size:13px;padding:12px 4px}
.pill.ok i{width:12px;height:12px;background:transparent!important;border:2px solid rgba(52,211,153,.25);border-top-color:#34d399;border-radius:50%;box-shadow:0 0 8px #34d399;animation:spin 1s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.term{background:#000;color:#4ade80;min-height:240px;max-height:55vh;overflow:auto;border-radius:12px;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere}
.svc{display:block;text-decoration:none;color:var(--txt);font-weight:700}.svc b{font-size:30px}
.card{transition:border-color .2s,transform .2s}a.card:active{transform:scale(.98);border-color:var(--c1)}
.card{border-radius:20px;backdrop-filter:blur(10px)}
.btn{border-radius:14px;transition:transform .15s,filter .15s}.btn:active{transform:scale(.96);filter:brightness(1.2)}
.ilog{margin:0;max-height:220px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}
.hello{margin:0 0 14px;font-size:24px}
.hero{border-radius:22px;padding:20px;margin-bottom:14px;background:linear-gradient(135deg,#1e1b4b,#5b21b6 55%,#0e7490);color:#fff}
.hero b{display:block;font-size:32px;margin:12px 0 4px}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px;text-align:center}
.stats b{display:block;font-size:24px}
.cta{display:block;text-align:center;text-decoration:none;margin:14px 0}
details.menu{margin-left:auto;position:relative}
details.menu summary{list-style:none;cursor:pointer;font-size:24px;padding:4px 12px;border:1px solid var(--line);border-radius:12px}
details.menu summary::-webkit-details-marker{display:none}
details.menu nav{position:absolute;right:0;top:calc(100% + 8px);width:240px;max-height:75vh;overflow-y:auto;display:flex;flex-direction:column;align-items:stretch;gap:4px;margin:0;padding:10px;background:#11141c;border:1px solid var(--line);border-radius:16px}
nav a{color:var(--mut);text-decoration:none;padding:7px 13px;border-radius:999px;font-weight:600;font-size:14px;transition:.2s}
nav a:hover{color:var(--txt);background:rgba(255,255,255,.05)}
nav a.on{color:#fff;background:linear-gradient(90deg,rgba(34,211,238,.18),rgba(139,92,246,.24));box-shadow:inset 0 0 0 1px rgba(139,92,246,.4)}
nav a.dev{color:var(--c1);border:1px solid rgba(34,211,238,.35)}
.logout{margin:0}
h1{font-size:24px;margin:8px 0 2px;letter-spacing:-.01em}
.sub{color:var(--mut);margin:0 0 14px}
.eyebrow{font-size:11px;color:var(--mut);letter-spacing:.18em;text-transform:uppercase;margin:24px 0 10px;font-weight:700}
.card{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:18px;
backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 10px 40px rgba(0,0,0,.28)}
.grid2{display:grid;gap:16px}
@media(min-width:900px){.grid2{grid-template-columns:1.2fr .8fr;align-items:start}}
.rings{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.ring{text-align:center;padding:6px 2px}
.gauge{position:relative;width:118px;height:118px;margin:0 auto}
.gauge svg{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.gauge .trk{fill:none;stroke:rgba(255,255,255,.07);stroke-width:10}
.gauge .val{fill:none;stroke-width:10;stroke-linecap:round;transition:stroke-dashoffset .9s ease;filter:drop-shadow(0 0 6px currentColor)}
.ring.cpu .val{stroke:var(--c1);color:var(--c1)}
.ring.mem .val{stroke:var(--c2);color:var(--c2)}
.ring.disk .val{stroke:var(--c3);color:var(--c3)}
.gauge .c{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.gauge .c b{font-size:20px;font-weight:800;letter-spacing:-.01em}
.ring .lbl{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);margin-top:10px;font-weight:700}
.ring .sm{font-size:12px;color:var(--mut);margin-top:2px;min-height:18px}
.kv{display:flex;justify-content:space-between;gap:12px;padding:11px 0;border-bottom:1px solid var(--line);font-size:14px}
.kv:last-child{border:0}
.kv span{color:var(--mut)}
.kv b{font-weight:600;text-align:right}
.pill{display:inline-flex;align-items:center;gap:7px;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:700;
background:rgba(255,255,255,.05);border:1px solid var(--line);color:var(--mut)}
.pill i{width:7px;height:7px;border-radius:50%;background:var(--mut)}
.pill.ok{color:var(--ok);border-color:rgba(52,211,153,.35)}
.pill.ok i{background:var(--ok);box-shadow:0 0 10px var(--ok)}
.pill.bad{color:var(--bad);border-color:rgba(251,113,133,.35)}
.pill.bad i{background:var(--bad)}
.tag{font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:rgba(255,255,255,.06);color:var(--mut);text-transform:uppercase;letter-spacing:.06em}
.tag.admin{color:var(--c3)} .tag.user{color:var(--c1)} .tag.developer{color:var(--c2)}
.btn{font:inherit;font-weight:700;font-size:14px;padding:10px 16px;border-radius:12px;border:1px solid var(--line);
background:rgba(255,255,255,.05);color:var(--txt);cursor:pointer;transition:.2s;text-decoration:none;display:inline-block}
.btn:hover{background:rgba(255,255,255,.09)}
.btn.pri{border:0;color:#06101c;background:linear-gradient(90deg,var(--c1),var(--c2));box-shadow:0 8px 24px rgba(34,211,238,.22)}
.btn.pri:hover{filter:brightness(1.08)}
.btn.dng{color:#fecdd3;background:rgba(251,113,133,.12);border-color:rgba(251,113,133,.3)}
.btn.sm{padding:7px 12px;font-size:13px}
.btn:disabled{opacity:.5;cursor:wait}
.btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
form{margin:0}
input,select,textarea{font:inherit;width:100%;padding:11px 13px;margin:6px 0 14px;border-radius:12px;border:1px solid var(--line);
background:rgba(3,5,10,.6);color:var(--txt);outline:none;transition:.2s}
input:focus,select:focus,textarea:focus{border-color:rgba(139,92,246,.6);box-shadow:0 0 0 3px rgba(139,92,246,.15)}
label{display:block;font-size:12px;color:var(--mut);font-weight:700;letter-spacing:.04em}
.chk{display:flex;align-items:center;gap:10px;font-size:14px;margin:6px 0 14px}
.chk input{width:auto;margin:0}
textarea.code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;min-height:60vh;line-height:1.55;white-space:pre;tab-size:4;margin-top:0}
pre.log{white-space:pre-wrap;word-break:break-word;background:rgba(3,5,10,.7);border:1px solid var(--line);padding:14px;border-radius:14px;
font:12px/1.55 ui-monospace,Menlo,Consolas,monospace;max-height:44vh;overflow:auto;color:#c7d2fe;margin:0}
.flash{padding:12px 15px;border-radius:14px;border:1px solid;margin:0 0 14px;font-weight:600;font-size:14px}
.flash.ok{color:var(--ok);border-color:rgba(52,211,153,.35);background:rgba(52,211,153,.07)}
.flash.bad{color:var(--bad);border-color:rgba(251,113,133,.35);background:rgba(251,113,133,.07)}
.tbl{width:100%;overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:14px}
th{font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--mut);text-align:left;padding:10px 8px;border-bottom:1px solid var(--line)}
td{padding:12px 8px;border-bottom:1px solid var(--line);vertical-align:middle}
tr:last-child td{border:0}
.mut{color:var(--mut)}
.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.spacer{flex:1}
.auth{min-height:84vh;display:grid;place-items:center}
.auth .card{width:100%;max-width:400px;padding:30px}
.auth .brand{justify-content:center;margin-bottom:6px}
.auth .sub{text-align:center}
.auth .sep{height:1px;background:var(--line);margin:18px 0}
.auth .lnk{text-align:center;font-size:14px;color:var(--mut)}
.auth .lnk a,.link{color:var(--c1);font-weight:700;text-decoration:none}
.foot{margin-top:34px;text-align:center;color:var(--mut);font-size:13px}
.foot a{color:var(--c1);font-weight:700;text-decoration:none}
@media(max-width:560px){.gauge{width:98px;height:98px}.gauge .c b{font-size:17px}.ring .lbl{font-size:10px}h1{font-size:21px}}
"""

JS = r"""
(function () {
  var btn = document.getElementById('up');
  if (btn) {
    var out = document.getElementById('msg');
    btn.addEventListener('click', async function () {
      var f = document.getElementById('file').files[0];
      if (!f) { out.textContent = 'ဖိုင် ရွေးပါ'; return; }
      if (f.size > 2 * 1024 * 1024) { out.textContent = 'ဖိုင် 2 MB ထက် မကြီးရပါ'; return; }
      btn.disabled = true;
      out.textContent = 'တင်နေပါတယ်…';
      try {
        var body = {csrf: document.getElementById('csrf').value, filename: f.name, source: await f.text()};
        var r = await fetch('/api/upload', {method: 'POST',
          headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
        var j = await r.json();
        out.textContent = j.message;
        if (j.ok) location.href = '/files';
      } catch (e) {
        out.textContent = 'Error: ' + e;
      } finally {
        btn.disabled = false;
      }
    });
  }
})();
(function () {
  var C = 326.73;
  function ring(k, pct, center, detail) {
    var r = document.getElementById(k + '-r');
    if (r) r.style.strokeDashoffset = C * (1 - Math.min(100, Math.max(0, pct)) / 100);
    var p = document.getElementById(k + '-p'); if (p) p.textContent = center;
    var d = document.getElementById(k + '-d'); if (d) d.textContent = detail;
  }
  function tick() {
    fetch('/api/stats', {cache: 'no-store'}).then(function (r) { return r.json(); }).then(function (d) {
      ring('cpu', d.cpu_pct, d.cpu_center, d.cpu_detail);
      ring('mem', d.mem_pct, d.mem_center, d.mem_detail);
      ring('disk', d.disk_pct, d.disk_center, d.disk_detail);
    }).catch(function () {});
  }
  if (document.getElementById('cpu-r')) { tick(); setInterval(tick, 5000); }
})();
"""


def layout(title, content, nonce, nav=""):
    foot = ('<div class=foot>© 2027 Hosting Website<br>Developer · <a href="%s" target=_blank rel=noopener>TURBO</a>'
            ' · t.me/arsar2027</div>') % CHANNEL
    header = ("<header class=bar><div class=bar-in>%s</div></header>" % nav) if nav else ""
    return ("<!doctype html><html lang=my><head><meta charset=utf-8>"
            "<meta name=viewport content='width=device-width,initial-scale=1'>"
            "<meta name=robots content='noindex,nofollow'>"
            "<title>" + esc(title) + "</title><style>" + CSS + "</style></head><body>"
            + header + "<main class=wrap>" + content + foot + "</main>"
            "<script nonce='" + nonce + "'>" + JS + "</script></body></html>")


def _brand():
    return "<div class=brand><span class=mark>⚡</span>Hosting Website</div>"


def nav(role, active, csrf):
    links = [("/", "Dashboard", "dash"), ("/files", "Files", "files")]
    if role == "admin":
        links.append(("/admin", "Admin", "admin"))
    items = "".join("<a href='%s'%s>%s</a>" % (h, " class=on" if k and k == active else "", n)
                    for h, n, k in links)
    dev = "<a class=dev href='%s' target=_blank rel=noopener>Developer TURBO</a>" % CHANNEL
    logout = ("<form class=logout method=post action=/logout>"
              "<input type=hidden name=csrf value='%s'>"
              "<button class='btn sm'>Logout</button></form>") % esc(csrf)
    if role == "admin":
        items += ("<div class=sep></div><a href='/admin#notice'>📢 အသိပေးစာ</a>"
                  "<a href='/admin#signup'>⚙ Signup settings</a>"
                  "<a href='/admin#manage'>👤 အကောင့် စီမံရန်</a>")
    return ("<div class=brand><span class=mark>⚡</span>Hosting Website</div><details class=menu>"
            "<summary aria-label=Menu>☰</summary><nav>" + items + "<div class=sep></div>" + dev + logout + "</nav></details>"
            + _tabs(role, active))


def _tabs(role, active):
    tabs = [("/", "⌂", "Home", "dash"), ("/manage#deploy", "＋", "Create", ""), ("/files", "▤", "Files", "files"),
            ("/manage#plan", "◉", "Profile", "")]
    if role == "admin":
        tabs.append(("/admin", "⚙", "Admin", "admin"))
    return "<div class=tabs>" + "".join(
        "<a href='%s'%s><i>%s</i>%s</a>" % (h, " class=on" if k and k == active else "", i, n)
        for h, i, n, k in tabs) + "</div>"


def _flash(f):
    if not f:
        return ""
    return "<div class='flash %s'>%s</div>" % (esc(f[0]), esc(f[1]))


def ring(key, label, cls, pct, center, detail):
    off = C * (1 - min(100, max(0, pct)) / 100)
    return ('<div class="ring %s"><div class=gauge><svg viewBox="0 0 120 120">'
            '<circle class=trk cx=60 cy=60 r=52></circle>'
            '<circle class=val id="%s-r" cx=60 cy=60 r=52 stroke-dasharray="%s" stroke-dashoffset="%.1f"></circle>'
            '</svg><div class=c><b id="%s-p">%s</b></div></div>'
            '<div class=lbl>%s</div><div class=sm id="%s-d">%s</div></div>') % (
        cls, key, C, off, key, esc(center), esc(label), key, esc(detail))


def kv(k, v):
    return "<div class=kv><span>%s</span><b>%s</b></div>" % (esc(k), esc(v))


def _size(b):
    return "%.1f KB" % (b / 1024) if b < 1048576 else "%.1f MB" % (b / 1048576)


MSG = {"bad": "Username / password မှားနေပါတယ်",
       "locked": "ကြိုးစားမှု များနေလို့ ၅ မိနစ် ခဏစောင့်ပါ"}


def login_page(err, nonce, signup_open):
    m = MSG.get(err, "")
    alert = "<div class='flash bad'>%s</div>" % esc(m) if m else ""
    lnk = ("<div class=sep></div><div class=lnk>အကောင့်မရှိသေးဘူးလား? "
           "<a href=/signup>အကောင့်ဖွင့်မယ်</a></div>") if signup_open else ""
    body = ("<div class=auth><div class=card>" + _brand() +
            "<p class=sub>Bot hosting panel သို့ ဝင်ရန်</p>" + alert +
            "<form method=post action=/login>"
            "<label>Username</label><input name=user autocomplete=username required>"
            "<label>Password</label><input type=password name=pw autocomplete=current-password required>"
            "<button class='btn pri' style='width:100%;margin-top:6px'>Login</button></form>"
            + lnk + "</div></div>")
    return layout("Hosting Website · Login", body, nonce)


def signup_page(err, nonce, need_invite, prefill=""):
    alert = "<div class='flash bad'>%s</div>" % esc(err) if err else ""
    inv = ("<label>Invite code</label><input name=invite required>") if need_invite else ""
    body = ("<div class=auth><div class=card>" + _brand() +
            "<p class=sub>အကောင့်အသစ် ဖွင့်ရန်</p>" + alert +
            "<form method=post action=/signup>"
            "<label>Username (a-z 0-9 _ , 3-20 လုံး)</label>"
            "<input name=user value='%s' autocomplete=username required>"
            "<label>Password (၁၀ လုံးနှင့်အထက်)</label>"
            "<input type=password name=pw autocomplete=new-password required>"
            "<label>Password ထပ်ရိုက်ပါ</label>"
            "<input type=password name=pw2 autocomplete=new-password required>"
            "%s"
            "<button class='btn pri' style='width:100%%;margin-top:6px'>အကောင့်ဖွင့်မယ်</button></form>"
            "<div class=sep></div><div class=lnk>အကောင့်ရှိပြီးသားလား? <a href=/login>Login</a></div>"
            "</div></div>") % (esc(prefill), inv)
    return layout("Hosting Website · Sign up", body, nonce)


def dashboard(n, role, bot, state, logs, flash, csrf, nonce, v, plan):
    pill = "ok" if state == "active" else "bad"
    pk = ", ".join(bot.get("packages", [])) or "—"
    tok = "Token သိမ်းပြီး" if bot.get("has_token") else "Token မရှိသေး"
    acts = "".join(
        "<form method=post action=/action><input type=hidden name=csrf value='%s'>"
        "<button class='btn %s' name=act value=%s>%s</button></form>" % (esc(csrf), c, a, t)
        for a, c, t in [("start", "pri", "▶ Start"), ("restart", "", "↻ Restart"), ("stop", "dng", "■ Stop")])
    head = ("<div class=row style='margin-bottom:14px'><a class='btn sm' href='/'>←</a><h1 style='margin:0'>Manage bot</h1>"
            "<span class=spacer></span><a class='btn sm' href='/manage'>↻</a></div>")
    tiles = "".join("<div><span class=mut>%s</span><b>%s</b></div>" % (k, esc(x)) for k, x in
                    [("Token", "Saved" if bot.get("has_token") else "—"),
                     ("Packages", len(bot.get("packages", []))), ("RAM limit", plan["ram"])])
    grid = acts + ("<a class=btn href='/edit?f=bot.py'>✎ Edit code</a><a class=btn href='/files'>▤ Files</a>"
                   "<a class=btn href='#deploy'>⇪ Upload</a>")
    status = (head + "<div class=card><div class=row><b>🤖 Bot %d</b><span class=spacer></span>"
              "<span class='pill %s'><i></i>%s</span></div><div class=tiles>%s</div>"
              "<p class=mut style='margin:10px 0 0'>Packages: %s</p></div>"
              "<div class='card acts'>%s</div>") % (n, pill, esc(state), tiles, esc(pk), grid)
    rings = ("<div class=eyebrow>Resources</div><div class=card><div class=rings>"
             + ring("cpu", "CPU", "cpu", v["cpu_pct"], v["cpu_center"], v["cpu_detail"])
             + ring("mem", "RAM", "mem", v["mem_pct"], v["mem_center"], v["mem_detail"])
             + ring("disk", "Disk", "disk", v["disk_pct"], v["disk_center"], v["disk_detail"])
             + "</div></div>")
    logs_html = ("<div class=eyebrow>Logs</div><div class=card>"
                 "<div class=row style='margin-bottom:10px'><span class=mut>နောက်ဆုံး log</span>"
                 "<span class=spacer></span>"
                 "<form method=post action=/logs/clear><input type=hidden name=csrf value='%s'>"
                 "<button class='btn sm'>🧹 Clear logs</button></form></div>"
                 "<pre class=log>%s</pre></div>") % (esc(csrf), esc("\n".join(logs) or "(log မရှိသေး)"))
    plan_html = ("<div class=eyebrow id=plan>Plan</div><div class=card>"
                 + kv("Username", plan["username"]) + kv("Role", plan["role"])
                 + kv("RAM", plan["ram"]) + kv("CPU", plan["cpu"])
                 + kv("Disk", plan["disk"]) + kv("Process", plan["tasks"]) + "</div>")
    upload = ("<div class=eyebrow id=deploy>① ဖိုင်တင်ရန်</div><div class=card>"
              "<input type=hidden id=csrf value='%s'>"
              "<input type=file id=file accept='.py,.txt,.json,.html,.css,.js'>"
              "<div class=btns><button id=up class='btn pri'>ဖိုင်တင်မယ်</button></div>"
              "<p id=msg class=mut style='margin:10px 0 0'></p>"
              "<p class=mut>② တင်ပြီးရင် Files ထဲမှာ စစ်၊ ပြင်ပြီး Run ပါ</p></div>") % esc(csrf)
    body = (_flash(flash) + status +
            "<div class=grid2><div>" + ("<div class=eyebrow>Install log</div><div class=card><pre class=ilog>%s</pre></div>" % esc(v["install_log"] or "(မရှိသေး)")) + logs_html + rings + "</div>"
            "<div>" + upload + plan_html + "</div></div>")
    return layout("Hosting Website · Bot %d" % n, body, nonce, nav(role, "", csrf))


def website_page(role, url, live, csrf, nonce, rows):
    files = "".join("<a class=btn href='/website/edit?f=%s'>✎ %s</a>" % (f, f) for f in ("index.html", "style.css", "script.js"))
    listing = "".join("<div class=row style='margin:8px 0'><span style='overflow-wrap:anywhere'>📄 %s</span>"
                      "<span class=spacer></span><a class='btn sm' href='/edit?f=%s'>✎ ပြင်မယ်</a></div>"
                      % (esc(n), esc(n)) for n, _ in rows) or "<p class=mut>ဖိုင် မရှိသေးပါ</p>"
    manager = ("<div class=eyebrow>📁 ကျွန်ုပ်၏ code ဖိုင်များ</div><div class=card>%s</div>"
               "<div class=card style='margin-top:12px'><form method=post action=/newfile><input type=hidden name=csrf value='%s'>"
               "<label>ဖိုင်အသစ် (ဥပမာ about.html, css/main.css)</label><input name=name required autocapitalize=off>"
               "<div class=btns><button class='btn pri'>＋ ဖန်တီးမယ်</button></div></form></div>") % (listing, esc(csrf))
    body = ("<div class=row><a class='btn sm' href='/'>←</a><h1 style='margin:0'>My website</h1></div>"
            "<div class=card style='margin-top:14px'><div class=row><b>🌐 Domain</b><span class=spacer></span>"
            "<span class='pill %s'><i></i>%s</span></div>"
            "<p style='overflow-wrap:anywhere'><a class=link href='%s' target=_blank rel=noopener>%s</a></p>"
            "<a class='btn pri cta' href='%s' target=_blank rel=noopener>Website ဖွင့်မယ် ↗</a></div>"
            "<div class=eyebrow>အမြန်ပြင်ရန်</div><div class='card acts'>%s</div>%s"
            "<p class=mut>ပြင်ပြီး Save နှိပ်ရင် website မှာ တန်းပြောင်းပါမယ်</p>") % (
        "ok" if live else "bad", "Running" if live else "index.html မရှိသေး",
        esc(url), esc(url), esc(url), files, manager)
    return layout("Hosting Website · My website", body, nonce, nav(role, "", csrf))


def _health(h):
    worst = max(h.values())
    label, cls = ("ကောင်းမွန်", "ok") if worst < 70 else (("သတိထား", "bad") if worst < 90 else ("အန္တရာယ်ရှိ", "bad"))
    bars = "".join(
        "<div class=kv><span>%s</span><b>%d%%</b></div><div style='height:8px;border-radius:9px;background:#222838'>"
        "<div style='height:8px;border-radius:9px;width:%d%%;background:%s'></div></div>" % (
            n, h[k], h[k], "#34d399" if h[k] < 70 else ("#fbbf24" if h[k] < 90 else "#fb7185"))
        for n, k in (("CPU", "cpu"), ("RAM", "ram"), ("Disk", "disk")))
    return ("<div class=eyebrow>Server ကျန်းမာရေး</div><div class=card style='margin-bottom:14px'>"
            "<span class='pill %s'><i></i>%s</span>%s</div>") % (cls, label, bars)


def home_page(user, role, bots, flash, csrf, nonce, v):
    cards = "".join(
        "<a class='card botc' href='/bot?n=%d'><div class=row><b>🤖 Bot %d</b><span class=spacer></span>"
        "<span class='pill %s'><i></i>%s</span></div><p class=mut>%s</p><span class=link>Manage →</span></a>" % (
            n, n, "ok" if st == "active" else "bad", esc(st),
            esc(", ".join(b.get("packages", [])) or "Bot မတင်ရသေးပါ"))
        for n, b, st in bots)
    run = sum(st == "active" for _, _, st in bots)
    notice = ("<div class=card style='margin-bottom:14px'><b>📢 အသိပေးစာ</b><p style='white-space:pre-wrap'>%s</p></div>"
              % esc(v["notice"])) if v["notice"] else ""
    body = (_flash(flash) + "<p class=mut style='margin:0'>WELCOME BACK</p><h1 class=hello>Hello, " + esc(user) + "</h1>"
            + notice +
            "<div class=hero>Hosting status<b>%d / %d Online</b>Uptime %s · %s</div>" % (
                run, len(bots), esc(v["server_up"]), esc(v["server_time"]))
            + "<div class=stats><div class=card><b>👥 %d</b><span class=mut>စုစုပေါင်း User</span></div>"
              "<div class=card><b>%d</b><span class=mut>အခု သုံးနေသူ</span></div></div>" % (v["total"], v["online"])
            + _health(v["health"])
            + "<div class=eyebrow>Services</div><div>"
              "<a class='card svc' href='/website'><b>🌐</b>My website</a>"
              "</div>"
              "<p class=mut>Files ထဲမှာ index.html ဖန်တီးရင် website လွှင့်ပြီးသား ဖြစ်ပါမယ်</p>" 
            + "<div class=eyebrow>Your bots</div>" + cards +
            "<div class=card>🎧 အကူအညီလိုပါသလား? <a class=link href='%s' target=_blank rel=noopener>Get help ↗</a></div>" % CHANNEL)
    return layout("Hosting Website · Home", body, nonce, nav(role, "dash", csrf))


def files_page(rows, flash, csrf, nonce, role, user):
    trs = "".join("<tr><td><b>%s</b></td><td class=mut>%s</td><td style='text-align:right'>"
                  "<a class='btn sm' href='/edit?f=%s'>✎ Edit</a></td></tr>"
                  % (esc(n), _size(sz), esc(n)) for n, sz in rows)
    table = ("<div class=tbl><table><tr><th>File</th><th>Size</th><th></th></tr>%s</table></div>"
             % trs) if rows else "<p class=mut>ဖိုင် မရှိသေးပါ။ အောက်မှာ အသစ်ဖန်တီးပါ။</p>"
    opts = "".join("<option>%s</option>" % esc(n) for n, _ in rows if n.endswith(".py"))
    run = ("<div class=eyebrow>② Bot run ရန်</div><div class=card><form method=post action=/run>"
           "<input type=hidden name=csrf value='%s'><label>ဖိုင်ရွေးပါ</label><select name=name required>%s</select>"
           "<label>Bot token</label><input name=token type=password autocomplete=off placeholder='ပထမအကြိမ် သို့ ပြောင်းချင်မှ'>"
           "<label>Chat ID (optional)</label><input name=chat_id>"
           "<div class=btns><button class='btn pri'>▶ Scan · Install · Run</button></div></form></div>") % (
        esc(csrf), opts) if opts else ""
    new = ("<div class=eyebrow>ဖိုင်အသစ်</div><div class=card>"
           "<form method=post action=/newfile><input type=hidden name=csrf value='%s'>"
           "<label>ဖိုင်နာမည် (folder ထဲဆိုရင် css/style.css)</label>"
           "<input name=name required placeholder='bot.py'>"
           "<div class=btns><button class='btn pri'>ဖန်တီးမယ်</button></div></form></div>") % esc(csrf)
    body = (_flash(flash) + "<h1>My files</h1><p class=sub>သင့် disk ထဲရှိ ဖိုင်များ — .py .txt .json .md .csv</p>"
            "<div class=card>" + table + "</div>" + run + new)
    return layout("Hosting Website · Files", body, nonce, nav(role, "files", csrf))


def edit_page(name, content, flash, csrf, nonce, role, running):
    pill = "ok" if running else "bad"
    note = ("<p class=mut style='margin:10px 0 0;font-size:13px'>bot.py ကို သိမ်းရင် packages အလိုအလျောက် "
            "install လုပ်ပြီး bot ကို ပြန် run ပါမယ်။ Bot run နေရင် ပြန် restart ဖြစ်ပါမယ်။</p>"
            if name.endswith(".py") else "")
    body = (_flash(flash) +
            "<div class=row><a class='btn sm' href=/files>← Files</a>"
            "<b>%s</b><span class='pill %s'><i></i>%s</span><span class=spacer></span></div>" % (
                esc(name), pill, "running" if running else "stopped") +
            "<div class=card style='margin-top:12px'><form method=post action=/save>"
            "<input type=hidden name=csrf value='%s'><input type=hidden name=name value='%s'>"
            "<textarea class=code name=content spellcheck=false>%s</textarea>"
            "<div class=btns><button class='btn pri'>Save & apply</button></div>%s</form></div>"
            "<div class=eyebrow>Delete</div><div class=card>"
            "<form method=post action=/delete><input type=hidden name=csrf value='%s'>"
            "<input type=hidden name=name value='%s'>"
            "<label>ဖိုင်နာမည်ကို ထပ်ရိုက်ပြီး အတည်ပြုပါ</label><input name=confirm required>"
            "<div class=btns><button class='btn dng'>ဖိုင်ဖျက်မယ်</button></div></form></div>") % (
        esc(csrf), esc(name), esc(content), note, esc(csrf), esc(name))
    return layout("Hosting Website · Edit " + name, body, nonce, nav(role, "files", csrf))


def admin_page(rows, cfg, flash, csrf, nonce, role):
    trs = "".join(
        "<tr><td><b>%s</b></td><td><span class='tag %s'>%s</span></td><td>%s</td><td>"
        "<form method=post action=/admin/role class=row><input type=hidden name=csrf value='%s'>"
        "<input type=hidden name=user value='%s'>"
        "<select name=role style='width:auto;margin:0'>%s</select>"
        "<button class='btn sm'>Set</button></form></td></tr>" % (
            esc(r["name"]) + (" 🚫" if r["banned"] else ""), esc(r["role"]), esc(r["role"]),
            "<span class='pill %s'><i></i>%s</span>" % ("ok" if r["state"] == "active" else "bad", esc(r["state"])),
            esc(csrf), esc(r["name"]),
            "".join("<option value=%s%s>%s</option>" % (o, " selected" if o == r["role"] else "", o)
                    for o in ("user", "developer", "admin")))
        for r in rows)
    table = ("<div class=tbl><table><tr><th>User</th><th>Role</th><th>Bot</th><th>Change role</th></tr>%s</table></div>" % trs)
    settings_card = ("<div class=eyebrow id=signup>Signup settings</div><div class=card>"
                     "<form method=post action=/admin/settings><input type=hidden name=csrf value='%s'>"
                     "<label class=chk><input type=checkbox name=signup_open value=1%s> User အကောင့်ဖွင့်ခွင့် ပြု</label>"
                     "<label>Invite code (ဗလာထားရင် မလိုပါ)</label>"
                     "<input name=invite_code value='%s'>"
                     "<div class=btns><button class='btn pri'>သိမ်းမယ်</button></div></form></div>") % (
        esc(csrf), " checked" if cfg["signup_open"] else "", esc(cfg["invite_code"]))
    create = ("<div class=eyebrow>User အသစ် ဖန်တီး</div><div class=card>"
              "<form method=post action=/admin/create><input type=hidden name=csrf value='%s'>"
              "<label>Username</label><input name=user required>"
              "<label>Password (၁၀ လုံးနှင့်အထက်)</label><input type=password name=pw required>"
              "<label>Role</label><select name=role><option value=user>user</option>"
              "<option value=developer>developer</option><option value=admin>admin (unlimited)</option></select>"
              "<div class=btns><button class='btn pri'>ဖန်တီးမယ်</button></div></form></div>") % esc(csrf)
    opts = "".join("<option value='%s'>%s%s</option>" % (esc(r["name"]), esc(r["name"]), " (banned)" if r["banned"] else "")
                   for r in rows if r["role"] != "admin")
    manage = ("<div class=eyebrow id=manage>အကောင့် စီမံရန်</div><div class=card>"
              "<form method=post action=/admin/manage><input type=hidden name=csrf value='%s'>"
              "<label>User</label><select name=user required>%s</select>"
              "<label class=chk><input type=checkbox name=confirm value=1 required> သေချာပါတယ် (ဖျက်ရင် ပြန်မရပါ)</label>"
              "<div class=btns><button class=btn name=act value=stop>⏹ Bot ပိတ်</button>"
              "<button class='btn dng' name=act value=ban>🚫 Ban</button>"
              "<button class=btn name=act value=unban>Unban</button>"
              "<button class='btn dng' name=act value=clear>🧹 Data ရှင်း</button>"
              "<button class='btn dng' name=act value=delete>🗑 Account ဖျက်</button></div></form></div>") % (esc(csrf), opts)
    note = ("<div class=eyebrow id=notice>User များသို့ အသိပေးစာ</div><div class=card>"
            "<form method=post action=/admin/notice><input type=hidden name=csrf value='%s'>"
            "<textarea name=notice rows=4 maxlength=1000 style='width:100%%;min-height:100px'>%s</textarea>"
            "<div class=btns><button class='btn pri'>ပို့မယ်</button></div></form>"
            "<p class=mut>ဗလာထားပြီး ပို့ရင် စာ ပျောက်ပါမယ်</p></div>") % (esc(csrf), esc(cfg["notice"]))
    note += ("<div class=eyebrow>Website domain</div><div class=card><form method=post action=/admin/domain>"
             "<input type=hidden name=csrf value='%s'><label>Domain (ဥပမာ arsar.de5.net)</label>"
             "<input name=domain value='%s'><div class=btns><button class='btn pri'>သိမ်းမယ်</button></div></form></div>") % (
        esc(csrf), esc(cfg.get("site_domain", "")))
    note += ("<div class=eyebrow>Package ထပ်ထည့်ရန်</div><div class=card><form method=post action=/admin/packages>"
             "<input type=hidden name=csrf value='%s'><label>တစ်ကြောင်း တစ်ခု (ဥပမာ pymongo)</label>"
             "<textarea name=packages rows=5 style='width:100%%;min-height:110px'>%s</textarea>"
             "<div class=btns><button class='btn pri'>သိမ်းမယ်</button></div></form></div>") % (
        esc(csrf), esc(cfg.get("extra_packages", "")))
    body = (_flash(flash) + "<h1>Admin</h1><p class=sub>အကောင့်များ၊ role နှင့် signup ဆက်တင်</p>"
            "<div class=grid2><div><div class=eyebrow>Users</div><div class=card>" + table + "</div>" + manage + "</div>"
            "<div>" + note + settings_card + create + "</div></div>")
    return layout("Hosting Website · Admin", body, nonce, nav(role, "admin", csrf))


def msg_page(text, nonce):
    return layout("Hosting Website", "<div class=auth><div class=card>" + _brand() +
                  "<p class=sub>%s</p></div></div>" % esc(text), nonce)
