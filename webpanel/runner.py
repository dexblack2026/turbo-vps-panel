"""Docker runner: each user's bot runs in its own container.
user  → --memory 512m --cpus 0.5 --pids-limit 64, 1 GB own disk
admin → no limits, plain folder"""
import os, pwd, re, shutil, subprocess
import users

PANEL_VERSION = "3.1.0"
IMAGE = "python:3.12-slim"
LOG_ROOT = "/var/log/vps-webpanel"
TOKEN_RE = re.compile(r"^\d{5,12}:[A-Za-z0-9_-]{30,}$")
CHAT_RE = re.compile(r"^-?\d{1,20}$")
FILE_RE = re.compile(r"^[A-Za-z0-9_.-]{1,60}$")
EXTS = (".py", ".txt", ".json", ".md", ".csv", ".html", ".css", ".js", ".svg")
MEM_BYTES = 1024 * 1024 * 1024
CPU_CORES = 0.5
TASKS = 64


class RunError(Exception):
    pass


# ---------- paths / names ----------
def unit(uid):      return f"tgbot-{uid}"           # container name
def bot_file(uid):  return os.path.join(users.user_dir(uid), "bot.py")
def venv_py(uid):   return bot_file(uid)            # compat: app.py ဒီ path ကို ခေါ်တယ် (Docker မှာ မသုံး)
def env_file(uid):  return os.path.join(users.DATA_ROOT, uid + ".env")
def log_dir(uid):   return os.path.join(LOG_ROOT, uid)
def log_file(uid):  return os.path.join(log_dir(uid), "bot.log")
def install_log(uid): return os.path.join(log_dir(uid), "install.log")


def ready(uid):
    return os.path.isfile(bot_file(uid)) and os.path.isfile(env_file(uid))


# ---------- files (user edits inside own disk only) ----------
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
    fd = os.open(_path(uid, name), os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, encoding="utf-8", errors="replace") as f:
        return f.read()


def write_file(uid, sysuser, name, data: bytes):
    p = _path(uid, name)
    tmp = p + ".tmp"
    if os.path.lexists(tmp):
        os.remove(tmp)
    with open(tmp, "xb") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    shutil.chown(tmp, user=sysuser, group=sysuser)
    os.replace(tmp, p)


def delete_file(uid, name):
    os.remove(_path(uid, name))


# ---------- env (token/chat) — root-only, outside user disk ----------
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


# ---------- docker helpers ----------
def _docker(args, timeout=120, log=None):
    """docker ခေါ်ရာမှာ error တွေကို exception မဖြစ်အောင် returncode နဲ့ ပြန်ပေး"""
    try:
        return subprocess.run(["docker", *args], stdout=log if log else subprocess.PIPE,
                              stderr=subprocess.STDOUT if log else subprocess.PIPE,
                              timeout=timeout, text=not log)
    except (OSError, subprocess.TimeoutExpired) as e:
        return subprocess.CompletedProcess(args, 127, "", f"docker error: {e}")


def ensure_image():
    if _docker(["image", "inspect", IMAGE], timeout=30).returncode == 0:
        return
    r = _docker(["pull", IMAGE], timeout=900)
    if r.returncode != 0:
        raise RunError("Docker image pull မအောင်မြင်ပါ: " + (r.stderr or "")[-200:])


def _limits(unlimited):
    if unlimited:
        return []
    return ["--memory", "1g", "--memory-swap", "1g",
            "--cpus", str(CPU_CORES), "--pids-limit", str(TASKS)]


def _tail(path, n=3):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 4096))
            lines = [l for l in f.read().decode("utf-8", "replace").splitlines() if l.strip()]
        return " | ".join(lines[-n:])[-300:]
    except OSError:
        return ""


def _as_user(sysuser):
    p = pwd.getpwnam(sysuser)
    return ["--user", f"{p.pw_uid}:{p.pw_gid}", "-e", "HOME=/tmp"]


# ---------- install (auto pip into user's disk, inside a throwaway container) ----------
def install(uid, sysuser, packages, unlimited=False):
    if not packages:
        return None
    ensure_image()
    d = users.user_dir(uid)
    os.makedirs(log_dir(uid), exist_ok=True)
    with open(install_log(uid), "ab") as log:
        log.write(b"\n--- install ---\n")
        log.flush()
        r = _docker(["run", "--rm", *_as_user(sysuser), *_limits(unlimited),
                     "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                     "-v", f"{d}:/app", "-w", "/app", IMAGE,
                     "pip", "install", "--no-cache-dir", "--disable-pip-version-check",
                     "--only-binary=:all:", "--upgrade", "--target", "/app/.pylib", *packages],
                    timeout=900, log=log)
    if r.returncode != 0:
        raise RunError("Install မအောင်မြင်ပါ: " + _tail(install_log(uid)))
    return None


def prepare(uid, sysuser, source: bytes, packages, unlimited=False):
    write_file(uid, sysuser, "bot.py", source)
    return install(uid, sysuser, packages, unlimited)


# ---------- run / stop / state ----------
def start(uid, sysuser, py=None, unlimited=False):
    if not ready(uid):
        raise RunError("Bot ဖိုင် သို့မဟုတ် token မရှိသေးပါ")
    ensure_image()
    stop(uid)
    d = users.user_dir(uid)
    os.makedirs(log_dir(uid), exist_ok=True)
    # only the log file belongs to the bot; its folder stays root-owned
    open(log_file(uid), "a").close()
    shutil.chown(log_file(uid), user=sysuser, group=sysuser)
    cmd = ["run", "-d", *_as_user(sysuser), "--name", unit(uid), "--restart", "unless-stopped",
           "--env-file", env_file(uid),
           "-e", "PYTHONUNBUFFERED=1", "-e", "PYTHONPATH=/app/.pylib",
           "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
           "-w", "/app", *_limits(unlimited),
           "-v", f"{d}:/app", "-v", f"{log_dir(uid)}:/logs",
           IMAGE, "sh", "-c", "exec python -u /app/bot.py >> /logs/bot.log 2>&1"]
    r = _docker(cmd, timeout=120)
    if r.returncode != 0:
        raise RunError("Start မအောင်မြင်ပါ: " + (r.stderr or "").strip()[-200:])


def stop(uid):
    _docker(["rm", "-f", unit(uid)], timeout=60)


def state(uid):
    r = _docker(["inspect", "-f", "{{.State.Status}}", unit(uid)], timeout=20)
    if r.returncode != 0:
        return "inactive"
    s = r.stdout.strip()
    return "active" if s == "running" else (s or "inactive")


# ---------- resource usage (one call for every container) ----------
_UNITS = {"B": 1, "KB": 1000, "KIB": 1024, "MB": 1000**2, "MIB": 1024**2,
          "GB": 1000**3, "GIB": 1024**3}


def _size(txt):
    m = re.match(r"\s*([\d.]+)\s*([A-Za-z]+)", txt or "")
    if not m:
        return 0
    return int(float(m.group(1)) * _UNITS.get(m.group(2).upper(), 1))


def all_usage():
    """{uid: {"mem": bytes, "cores": float}} — ရှိနေတဲ့ container တွေအတွက်သာ"""
    r = _docker(["stats", "--no-stream", "--format", "{{.Name}}|{{.MemUsage}}|{{.CPUPerc}}"], timeout=30)
    out = {}
    if r.returncode != 0:
        return out
    for line in r.stdout.splitlines():
        parts = line.split("|")
        if len(parts) != 3 or not parts[0].startswith("tgbot-"):
            continue
        uid = parts[0][len("tgbot-"):]
        try:
            cores = float(parts[2].strip().rstrip("%")) / 100
        except ValueError:
            cores = 0.0
        out[uid] = {"mem": _size(parts[1].split("/")[0]), "cores": cores}
    return out


def disk(uid):
    """user — loop disk (statvfs)"""
    d = users.user_dir(uid)
    if not os.path.ismount(d):
        return {"used": 0, "total": 0}
    s = os.statvfs(d)
    return {"used": (s.f_blocks - s.f_bfree) * s.f_frsize, "total": s.f_blocks * s.f_frsize}


def disk_used(uid):
    """admin — du (60 စက္ကန့်တစ်ကြိမ်)"""
    try:
        out = subprocess.run(["du", "-sb", users.user_dir(uid)], capture_output=True,
                             text=True, timeout=20).stdout
        return int(out.split()[0])
    except Exception:
        return 0


# ---------- terminal ----------
def pip_install(uid, sysuser, names):
    if not names or len(names) > 10 or not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*([=<>~!]=?[0-9][0-9.]*)?", n) for n in names):
        return "အသုံး: pip install <package နာမည်> (option/URL မရ)"
    args = ["docker", "run", "--rm", "--init", "--name", "term-" + uid, *_as_user(sysuser), *_limits(False),
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "-v", users.user_dir(uid) + ":/app",
            IMAGE, "timeout", "-s", "KILL", "150", "pip", "install", "--no-cache-dir", "--disable-pip-version-check",
            "--only-binary=:all:", "--upgrade", "--target", "/app/.pylib", *names]
    try:
        p = subprocess.run(args, capture_output=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired):
        return "pip run မရပါ"
    return (p.stdout + p.stderr).decode("utf-8", "replace")[-20000:]


def shell(uid, sysuser, cmd):
    args = ["docker", "run", "--rm", "--init", "--name", "term-" + uid, *_as_user(sysuser), *_limits(False),
            "--network", "none", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--read-only", "--tmpfs", "/tmp:size=64m", "-e", "PYTHONPATH=/app/.pylib",
            "-v", users.user_dir(uid) + ":/app", "-w", "/app", IMAGE,
            "sh", "-c", 'timeout -s KILL 30 sh -c "$1" 2>&1 | head -c 20000', "sh", cmd]
    try:
        p = subprocess.run(args, capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return "Terminal run မရပါ (Docker စစ်ပါ)"
    return (p.stdout + p.stderr).decode("utf-8", "replace") or "(output မရှိ)"


# ---------- clear / delete ----------
def clear_data(rec):
    """bot ရပ်ပြီး ဖိုင်၊ package၊ token၊ log အကုန်ဖျက် (account ကျန်)"""
    uid = rec["uid"]
    stop(uid)
    users.mount_disk(uid, rec["sysuser"], rec["role"])  # mount မထားရင် data က .img ထဲ ကျန်မယ်
    with os.scandir(users.user_dir(uid)) as it:
        for e in it:
            if e.is_dir(follow_symlinks=False):
                shutil.rmtree(e.path)
            else:
                os.remove(e.path)
    if os.path.exists(env_file(uid)):
        os.remove(env_file(uid))
    shutil.rmtree(log_dir(uid), ignore_errors=True)


def delete_data(rec):
    uid = rec["uid"]
    stop(uid)
    d = users.user_dir(uid)
    if os.path.ismount(d):
        subprocess.run(["umount", d], check=True)
    if os.path.isdir(d):
        shutil.rmtree(d)
    for p in (d + ".img", env_file(uid)):
        if os.path.exists(p):
            os.remove(p)
    shutil.rmtree(log_dir(uid), ignore_errors=True)
    subprocess.run(["userdel", rec["sysuser"]], check=False)


# ---------- logs ----------
def clear_log(uid):
    os.makedirs(log_dir(uid), exist_ok=True)
    open(log_file(uid), "w").close()


def tail_log(uid, n=60):
    try:
        with open(log_file(uid), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 32768))
            return f.read().decode("utf-8", "replace").splitlines()[-n:]
    except FileNotFoundError:
        return []
