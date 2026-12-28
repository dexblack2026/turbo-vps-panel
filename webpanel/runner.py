"""Per-user venv, bot code, token file, systemd transient unit (limits + sandbox)."""
import os, re, shutil, subprocess
import users

LOG_DIR = "/var/log/vps-webpanel"
TOKEN_RE = re.compile(r"^\d{5,12}:[A-Za-z0-9_-]{30,}$")
CHAT_RE = re.compile(r"^-?\d{1,20}$")
MEM, CPU, TASKS = "512M", "50%", 64


class RunError(Exception):
    pass


def unit(uid):      return f"tgbot-{uid}"
def bot_file(uid):  return os.path.join(users.user_dir(uid), "bot.py")
def venv_py(uid):   return os.path.join(users.user_dir(uid), "venv", "bin", "python3")
def env_file(uid):  return os.path.join(users.DATA_ROOT, uid + ".env")
def log_file(uid):  return os.path.join(LOG_DIR, uid + ".log")


def ready(uid):
    return all(os.path.isfile(p) for p in (bot_file(uid), venv_py(uid), env_file(uid)))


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


def _as_user(sysuser, d, cmd, log, timeout):
    full = ["runuser", "-u", sysuser, "--", "env", f"HOME={d}", *cmd]
    try:
        subprocess.run(full, stdout=log, stderr=subprocess.STDOUT, timeout=timeout, check=True)
    except subprocess.TimeoutExpired:
        raise RunError("Install timeout — log ကြည့်ပါ")
    except subprocess.CalledProcessError:
        raise RunError("Install မအောင်မြင်ပါ — Logs ကြည့်ပါ")


def prepare(uid, sysuser, source: bytes, packages):
    d = users.user_dir(uid)
    os.makedirs(LOG_DIR, mode=0o700, exist_ok=True)
    with open(bot_file(uid), "wb") as f:
        f.write(source)
    os.chmod(bot_file(uid), 0o600)
    shutil.chown(bot_file(uid), user=sysuser, group=sysuser)

    venv = os.path.join(d, "venv")
    with open(log_file(uid), "ab") as log:
        log.write(b"\n--- install ---\n")
        if not os.path.exists(venv_py(uid)):
            _as_user(sysuser, d, ["/usr/bin/python3", "-m", "venv", venv], log, 180)
        if packages:
            _as_user(sysuser, d, [venv_py(uid), "-m", "pip", "install",
                                  "--no-cache-dir", "--disable-pip-version-check",
                                  "--only-binary=:all:", *packages], log, 900)
    return venv_py(uid)


def _props(uid, sysuser):
    d = users.user_dir(uid)
    return [
        "-p", f"User={sysuser}", "-p", f"Group={sysuser}",
        "-p", f"WorkingDirectory={d}", "-p", f"EnvironmentFile={env_file(uid)}",
        "-p", f"MemoryMax={MEM}", "-p", "MemorySwapMax=0",
        "-p", f"CPUQuota={CPU}", "-p", f"TasksMax={TASKS}",
        "-p", "Restart=always", "-p", "RestartSec=5",
        "-p", "NoNewPrivileges=yes", "-p", "PrivateTmp=yes",
        "-p", "ProtectSystem=strict", "-p", "ProtectHome=yes",
        "-p", "ProtectKernelTunables=yes", "-p", f"ReadWritePaths={d}",
        "-p", f"StandardOutput=append:{log_file(uid)}", "-p", "StandardError=inherit",
    ]


def start(uid, sysuser, py):
    stop(uid)
    cmd = ["systemd-run", f"--unit={unit(uid)}", "--collect", "--quiet",
           *_props(uid, sysuser), "--", py, bot_file(uid)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RunError("Start မအောင်မြင်ပါ: " + r.stderr.strip()[-200:])


def stop(uid):
    subprocess.run(["systemctl", "stop", unit(uid)], capture_output=True)
    subprocess.run(["systemctl", "reset-failed", unit(uid)], capture_output=True)


def state(uid):
    r = subprocess.run(["systemctl", "is-active", unit(uid)], capture_output=True, text=True)
    return r.stdout.strip() or "inactive"


def tail_log(uid, n=60):
    try:
        with open(log_file(uid), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 32768))
            return f.read().decode("utf-8", "replace").splitlines()[-n:]
    except FileNotFoundError:
        return []


MEM_BYTES = 512 * 1024 * 1024
CPU_CORES = 0.5
U64_MAX = 2 ** 63


def usage(uid):
    """systemd ကနေ RAM bytes, CPU ns (စုစည်း), running ဟုတ်/မဟုတ် ဖတ်"""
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
    """loop disk mount ဖြစ်မှ တိုင်းမယ် (မဟုတ်ရင် root fs ကို မတိုင်းမိအောင်)"""
    d = users.user_dir(uid)
    if not os.path.ismount(d):
        return {"used": 0, "total": 0}
    s = os.statvfs(d)
    return {"used": (s.f_blocks - s.f_bfree) * s.f_frsize,
            "total": s.f_blocks * s.f_frsize}
