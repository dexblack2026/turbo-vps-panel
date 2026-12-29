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
.wrap{max-width:1180px;margin:0 auto;padding:18px 16px 28px}
header.bar{position:sticky;top:0;z-index:5;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
background:rgba(5,7,13,.65);border-bottom:1px solid var(--line)}
.bar-in{max-width:1180px;margin:0 auto;padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:.22em;font-size:16px}
.mark{width:32px;height:32px;border-radius:10px;display:grid;place-items:center;color:#06101c;font-size:16px;
background:linear-gradient(135deg,var(--c1),var(--c2) 60%,var(--c3));box-shadow:0 6px 24px rgba(139,92,246,.35)}
nav{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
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
      document.getElementById('stime').textContent = d.server_time;
      document.getElementById('sup').textContent = d.server_up;
      document.getElementById('ntxt').textContent = d.notice;
      document.getElementById('nbox').hidden = !d.notice;
    }).catch(function () {});
  }
  if (document.getElementById('cpu-r')) { tick(); setInterval(tick, 5000); }
})();
"""


def layout(title, content, nonce, nav=""):
    foot = ('<div class=foot>Developer · <a href="%s" target=_blank rel=noopener>TURBO</a>'
            ' · t.me/arsar2027</div>') % CHANNEL
    header = ("<header class=bar><div class=bar-in>%s</div></header>" % nav) if nav else ""
    return ("<!doctype html><html lang=my><head><meta charset=utf-8>"
            "<meta name=viewport content='width=device-width,initial-scale=1'>"
            "<meta name=robots content='noindex,nofollow'>"
            "<title>" + esc(title) + "</title><style>" + CSS + "</style></head><body>"
            + header + "<main class=wrap>" + content + foot + "</main>"
            "<script nonce='" + nonce + "'>" + JS + "</script></body></html>")


def _brand():
    return "<div class=brand><span class=mark>⚡</span>TURBO</div>"


def nav(role, active, csrf):
    links = [("/", "Dashboard", "dash"), ("/files", "Files", "files")]
    if role == "admin":
        links.append(("/admin", "Admin", "admin"))
    items = "".join("<a href='%s'%s>%s</a>" % (h, " class=on" if k == active else "", n)
                    for h, n, k in links)
    dev = "<a class=dev href='%s' target=_blank rel=noopener>Developer TURBO</a>" % CHANNEL
    logout = ("<form class=logout method=post action=/logout>"
              "<input type=hidden name=csrf value='%s'>"
              "<button class='btn sm'>Logout</button></form>") % esc(csrf)
    if role == "admin":
        items += ("<div class=sep></div><a href='/admin#notice'>📢 အသိပေးစာ</a>"
                  "<a href='/admin#signup'>⚙ Signup settings</a>"
                  "<a href='/admin#manage'>👤 အကောင့် စီမံရန်</a>")
    return ("<div class=brand><span class=mark>⚡</span>TURBO</div><details class=menu>"
            "<summary aria-label=Menu>☰</summary><nav>" + items + "<div class=sep></div>" + dev + logout + "</nav></details>")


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
    return layout("TURBO · Login", body, nonce)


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
    return layout("TURBO · Sign up", body, nonce)


def dashboard(user, role, bot, state, logs, flash, csrf, nonce, v, plan):
    pill = "ok" if state == "active" else "bad"
    pk = ", ".join(bot.get("packages", [])) or "—"
    tok = "Token သိမ်းပြီး" if bot.get("has_token") else "Token မရှိသေး"
    acts = "".join(
        "<form method=post action=/action><input type=hidden name=csrf value='%s'>"
        "<button class='btn %s' name=act value=%s>%s</button></form>" % (esc(csrf), c, a, t)
        for a, c, t in [("start", "pri", "▶ Start"), ("restart", "", "↻ Restart"), ("stop", "dng", "■ Stop")])
    status = ("<div class=card><div class=row><span class='pill %s'><i></i>%s</span>"
              "<span class=tag %s>%s</span><span class=mut>%s · %s</span></div>"
              "<p class=mut style='margin:10px 0 0'>Packages: %s</p><div class=btns>%s</div></div>") % (
        pill, esc(state), esc(role), esc(role), esc(user), esc(tok), esc(pk), acts)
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
    plan_html = ("<div class=eyebrow>Plan</div><div class=card>"
                 + kv("Username", plan["username"]) + kv("Role", plan["role"])
                 + kv("RAM", plan["ram"]) + kv("CPU", plan["cpu"])
                 + kv("Disk", plan["disk"]) + kv("Process", plan["tasks"]) + "</div>")
    upload = ("<div class=eyebrow>Bot deploy</div><div class=card>"
              "<input type=hidden id=csrf value='%s'>"
              "<label>.py ဖိုင်</label><input type=file id=file accept=.py>"
              "<label>Bot token</label><input id=token type=password autocomplete=off "
              "placeholder='ပြောင်းချင်မှသာ ထည့်ပါ'>"
              "<label>Chat ID (optional)</label><input id=chat>"
              "<div class=btns><button id=up class='btn pri'>Scan · Install · Run</button></div>"
              "<p id=msg class=mut style='margin:10px 0 0'></p>"
              "<p class=mut style='margin:10px 0 0;font-size:13px'>ဖိုင်ကို edit ပြင်ချင်ရင် Files မှာ ပြင်နိုင်ပါတယ်။</p>"
              "</div>") % esc(csrf)
    notice = ("<div id=nbox class=card style='margin-bottom:14px'%s><b>📢 အသိပေးစာ</b>"
              "<p id=ntxt style='white-space:pre-wrap;overflow-wrap:anywhere;margin:8px 0 0'>%s</p></div>") % (
        "" if v["notice"] else " hidden", esc(v["notice"]))
    server = ("<div class=eyebrow>Server</div><div class=card>"
              "<div class=kv><span>Time (MMT)</span><b id=stime>%s</b></div>"
              "<div class=kv><span>Uptime</span><b id=sup>%s</b></div></div>") % (
        esc(v["server_time"]), esc(v["server_up"]))
    body = (_flash(flash) + notice + status +
            "<div class=grid2><div>" + rings + server + logs_html + "</div>"
            "<div>" + plan_html + upload + "</div></div>")
    return layout("TURBO · Dashboard", body, nonce, nav(role, "dash", csrf))


def files_page(rows, flash, csrf, nonce, role, user):
    trs = "".join("<tr><td><b>%s</b></td><td class=mut>%s</td><td style='text-align:right'>"
                  "<a class='btn sm' href='/edit?f=%s'>✎ Edit</a></td></tr>"
                  % (esc(n), _size(sz), esc(n)) for n, sz in rows)
    table = ("<div class=tbl><table><tr><th>File</th><th>Size</th><th></th></tr>%s</table></div>"
             % trs) if rows else "<p class=mut>ဖိုင် မရှိသေးပါ။ အောက်မှာ အသစ်ဖန်တီးပါ။</p>"
    new = ("<div class=eyebrow>ဖိုင်အသစ်</div><div class=card>"
           "<form method=post action=/newfile><input type=hidden name=csrf value='%s'>"
           "<label>ဖိုင်နာမည် (ဥပမာ bot.py, config.json)</label>"
           "<input name=name required placeholder='bot.py'>"
           "<div class=btns><button class='btn pri'>ဖန်တီးမယ်</button></div></form></div>") % esc(csrf)
    body = (_flash(flash) + "<h1>My files</h1><p class=sub>သင့် disk ထဲရှိ ဖိုင်များ — .py .txt .json .md .csv</p>"
            "<div class=card>" + table + "</div>" + new)
    return layout("TURBO · Files", body, nonce, nav(role, "files", csrf))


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
    return layout("TURBO · Edit " + name, body, nonce, nav(role, "files", csrf))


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
    body = (_flash(flash) + "<h1>Admin</h1><p class=sub>အကောင့်များ၊ role နှင့် signup ဆက်တင်</p>"
            "<div class=grid2><div><div class=eyebrow>Users</div><div class=card>" + table + "</div>" + manage + "</div>"
            "<div>" + note + settings_card + create + "</div></div>")
    return layout("TURBO · Admin", body, nonce, nav(role, "admin", csrf))


def msg_page(text, nonce):
    return layout("TURBO", "<div class=auth><div class=card>" + _brand() +
                  "<p class=sub>%s</p></div></div>" % esc(text), nonce)
