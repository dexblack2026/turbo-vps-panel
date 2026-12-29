"""venv, pip, systemd units, file I/O. User bots are limited; admin bots are unlimited."""
import os, re, shutil, subprocess
import users

LOG_DIR = "/var/log/vps-webpanel"
TOKEN_RE = re.compile(r"^\d{5,12}:[A-Za-z0-9_-]{30,}$")
CHAT_RE = re.compile(r"^-?\d{1,20}$")
FILE_RE = re.compile(r"^[A-Za-z0-9_.-]{1,60}$")
EXTS = (".py", ".txt", ".json", ".md", ".csv")
MEM_BYTES = 512 * 1024 * 1024
CPU_CORES = 0.5
TASKS = 64
U64_MAX = 2 ** 63


class RunError(Exception):
    pass


def unit(uid):      return f"tgbot-{uid}"
def bot_file(uid):  return os.path.join(users.user_dir(uid), "bot.py")
def venv_py(uid):   return os.path.join(users.user_dir(uid), "venv", "bin", "python3")
def env_file(uid):  return os.path.join(users.DATA_ROOT, uid + ".env")
def log_file(uid):  return os.path.join(LOG_DIR, uid + ".log")


def ready(uid):
    return all(os.path.isfile(p) for p in (bot_file(uid), venv_py(uid), env_file(uid)))


# ---------- files (user can edit inside own disk only) ----------
def safe_name(name):
    name = os.path.basename(str(name or "").strip())
    if not FILE_RE.match(name) or name.startswith(".") or not name.endswith(EXTS):
        raise RunError("ဖိုင်နာမည် / အမျိုးအစား မမှန်ပါ (.py .txt .json .md .csv)")
    return name


def _path(uid, name):
    return os.path.join(users.user_dir(uid), safe_name(name))


def list_files(uid):
    d = users.user_dir(uid)
    out = []
    try:
        names = sorted(os.listdir(d))
    except FileNotFoundError:
        return out
    for n in names:
        p = os.path.join(d, n)
        if FILE_RE.match(n) and n.endswith(EXTS) and os.path.isfile(p):
            out.append((n, os.path.getsize(p)))
    return out


def exists(uid, name):
    return os.path.isfile(_path(uid, name))


def read_file(uid, name):
    with open(_path(uid, name), encoding="utf-8", errors="replace") as f:
        return f.read()


def write_file(uid, sysuser, name, data: bytes):
    p = _path(uid, name)
    tmp = p + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    shutil.chown(tmp, user=sysuser, group=sysuser)
    os.replace(tmp, p)


def delete_file(uid, name):
    os.remove(_path(uid, name))


# ---------- env (token/chat, root-only, outside user disk) ----------
def write_env(uid, token, chat):
    if not TOKEN_RE.match(token):
        raise RunError("Bot token format မမှန်ပါ")
    if chat and not CHAT_RE.match(chat):
        raise RunError("Chat ID format မမှန်ပါ")
    os.makedirs(users.DATA_ROOT, mode=0o700, exist_ok=True)
    tmp = env_file(uid) + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(f"BOT_TOKEN={token}\nCHAT_ID={chat}\n")
    os.replace(tmp, env_file(uid))


# ---------- install ----------
def _as_user(sysuser, d, cmd, log, timeout):
    full = ["runuser", "-u", sysuser, "--", "env", f"HOME={d}", *cmd]
    try:
        subprocess.run(full, cwd=d, stdout=log, stderr=subprocess.STDOUT, timeout=timeout, check=True)
    except subprocess.TimeoutExpired:
        raise RunError("Install timeout — log ကြည့်ပါ")
    except subprocess.CalledProcessError:
        raise RunError("Install မအောင်မြင်ပါ — Logs ကြည့်ပါ")


def _log_tail(uid, n=3):
    try:
        with open(log_file(uid), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 4096))
            lines = [l for l in f.read().decode("utf-8", "replace").splitlines() if l.strip()]
        return " | ".join(lines[-n:])[-300:]
    except OSError:
        return ""


def install(uid, sysuser, packages):
    """venv + pip ကို root က ဆောက်/install လုပ်ပြီး ပိုင်ဆိုင်မှုကို bot user ကို လွှဲ။
    (bot user ကို path ဝင်ခွင့် မလိုတော့အောင် — permission error ကို ရှောင်)"""
    d = users.user_dir(uid)
    venv = os.path.join(d, "venv")
    os.makedirs(LOG_DIR, mode=0o700, exist_ok=True)
    env = {**os.environ, "HOME": "/root", "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
    try:
        with open(log_file(uid), "ab") as log:
            log.write(b"\n--- install ---\n")
            if not os.path.exists(venv_py(uid)):
                shutil.rmtree(venv, ignore_errors=True)
                subprocess.run(["/usr/bin/python3", "-m", "venv", venv], cwd="/",
                               stdout=log, stderr=subprocess.STDOUT, timeout=300, check=True)
            if packages:
                subprocess.run([venv_py(uid), "-m", "pip", "install", "--no-cache-dir",
                                "--only-binary=:all:", *packages], cwd="/", env=env,
                               stdout=log, stderr=subprocess.STDOUT, timeout=900, check=True)
        subprocess.run(["chown", "-R", f"{sysuser}:{sysuser}", venv], check=True)
    except subprocess.TimeoutExpired:
        raise RunError("Install timeout — log ကြည့်ပါ")
    except subprocess.CalledProcessError:
        raise RunError("Install မအောင်မြင်ပါ: " + _log_tail(uid))
    return venv_py(uid)


def prepare(uid, sysuser, source: bytes, packages):
    write_file(uid, sysuser, "bot.py", source)
    return install(uid, sysuser, packages)


# ---------- systemd ----------
def _props(uid, sysuser, unlimited):
    d = users.user_dir(uid)
    props = [
        "-p", f"User={sysuser}", "-p", f"Group={sysuser}",
        "-p", f"WorkingDirectory={d}", "-p", f"EnvironmentFile={env_file(uid)}",
        "-p", "Restart=always", "-p", "RestartSec=5",
        "-p", "NoNewPrivileges=yes", "-p", "PrivateTmp=yes",
        "-p", "ProtectSystem=strict", "-p", "ProtectHome=yes",
        "-p", "ProtectKernelTunables=yes", "-p", f"ReadWritePaths={d}",
        "-p", f"StandardOutput=append:{log_file(uid)}", "-p", "StandardError=inherit",
    ]
    if not unlimited:   # admin → RAM/CPU/process limit မရှိ
        props += ["-p", f"MemoryMax={MEM_BYTES}", "-p", "MemorySwapMax=0",
                  "-p", f"CPUQuota={int(CPU_CORES * 100)}%", "-p", f"TasksMax={TASKS}"]
    return props


def start(uid, sysuser, py, unlimited=False):
    stop(uid)
    cmd = ["systemd-run", f"--unit={unit(uid)}", "--collect", "--quiet",
           *_props(uid, sysuser, unlimited), "--", py, bot_file(uid)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RunError("Start မအောင်မြင်ပါ: " + r.stderr.strip()[-200:])


def stop(uid):
    subprocess.run(["systemctl", "stop", unit(uid)], capture_output=True)
    subprocess.run(["systemctl", "reset-failed", unit(uid)], capture_output=True)


def state(uid):
    r = subprocess.run(["systemctl", "is-active", unit(uid)], capture_output=True, text=True)
    return r.stdout.strip() or "inactive"


def usage(uid):
    r = subprocess.run(["systemctl", "show", unit(uid), "-p", "MemoryCurrent",
                        "-p", "CPUUsageNSec", "-p", "ActiveState"],
                       capture_output=True, text=True)
    vals = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)

    def num(k):
        v = vals.get(k, "")
        return int(v) if v.isdigit() and int(v) < U64_MAX else 0

    return {"mem": num("MemoryCurrent"), "cpu_ns": num("CPUUsageNSec"),
            "active": vals.get("ActiveState") == "active"}


def disk(uid):
    """loop disk (user) — statvfs"""
    d = users.user_dir(uid)
    if not os.path.ismount(d):
        return {"used": 0, "total": 0}
    s = os.statvfs(d)
    return {"used": (s.f_blocks - s.f_bfree) * s.f_frsize, "total": s.f_blocks * s.f_frsize}


def disk_used(uid):
    """admin plain folder — du (sampler က 60 စက္ကန့်တစ်ကြိမ်သာ ခေါ်)"""
    try:
        out = subprocess.run(["du", "-sb", users.user_dir(uid)], capture_output=True,
                             text=True, timeout=20).stdout
        return int(out.split()[0])
    except Exception:
        return 0


def clear_log(uid):
    os.makedirs(LOG_DIR, mode=0o700, exist_ok=True)
    open(log_file(uid), "w").close()


def tail_log(uid, n=60):
    try:
        with open(log_file(uid), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 32768))
            return f.read().decode("utf-8", "replace").splitlines()[-n:]
    except FileNotFoundError:
        return []
