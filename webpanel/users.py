"""Accounts, settings, per-user disks.
user  → 1 GB loop-image disk (hard limit)
admin → plain folder, unlimited (host capacity)"""
import hashlib, hmac, json, os, re, secrets, subprocess, threading

USERS_DB = os.environ.get("VPSPANEL_USERS", "/etc/vps-webpanel/users.json")
SETTINGS_DB = os.environ.get("VPSPANEL_SETTINGS", "/etc/vps-webpanel/settings.json")
DATA_ROOT = os.environ.get("VPSPANEL_DATA", "/opt/vps-webpanel/users")
DISK_MB = 2048
NAME_RE = re.compile(r"^[a-z0-9_]{3,20}$")
ROLES = ("admin", "developer", "user")
DEFAULT_SETTINGS = {"signup_open": True, "invite_code": "", "notice": "", "site_domain": "", "extra_packages": "", "panel_host": ""}
_LOCK = threading.RLock()


def _read_json(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(obj, f, indent=2)
    os.replace(tmp, path)


def _load():
    return _read_json(USERS_DB, {})


def _save(db):
    _write_json(USERS_DB, db)


def settings():
    return {**DEFAULT_SETTINGS, **_read_json(SETTINGS_DB, {})}


def save_settings(**kw):
    with _LOCK:
        s = settings()
        s.update(kw)
        _write_json(SETTINGS_DB, s)


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 200_000).hex()
    return f"{salt}${h}"


def verify(username, pw):
    with _LOCK:
        rec = _load().get(username)
    if not rec:
        hash_pw(pw)
        return None
    salt = rec["pw"].split("$", 1)[0]
    ok = hmac.compare_digest(hash_pw(pw, salt), rec["pw"])
    return rec if ok and not rec.get("banned") else None


def get(username):
    with _LOCK:
        return _load().get(username)


def list_users():
    with _LOCK:
        return dict(_load())


def is_unlimited(rec):
    return rec.get("role") == "admin"


BOTS = (1, 2)


def slot(rec, n):
    """bot တစ်ခုချင်းအတွက် folder/container သီးသန့် (bot 2 = uid-2)"""
    if n != 2:
        return rec
    return {**rec, "uid": rec["uid"] + "-2", "bot": rec.get("bot2", {}), "slot": 2}


def update_bot(username, n=1, **kw):
    with _LOCK:
        db = _load()
        db[username].setdefault("bot2" if n == 2 else "bot", {}).update(kw)
        _save(db)


def set_banned(username, banned):
    with _LOCK:
        db = _load()
        db[username]["banned"] = banned
        _save(db)


def remove(username):
    with _LOCK:
        db = _load()
        db.pop(username, None)
        _save(db)


def user_dir(uid):
    return os.path.join(DATA_ROOT, uid)


def _own(d, sysuser):
    subprocess.run(["chown", "-R", f"{sysuser}:{sysuser}", d], check=True)
    os.chmod(d, 0o700)


def ensure_dirs():
    for d in (os.path.dirname(USERS_DB), os.path.dirname(SETTINGS_DB), DATA_ROOT):
        os.makedirs(d, mode=0o700, exist_ok=True)


def mount_disk(uid, sysuser, role="user"):
    d = user_dir(uid)
    os.makedirs(d, exist_ok=True)
    if role == "admin":
        _own(d, sysuser)
        return
    img = d + ".img"
    if subprocess.run(["mountpoint", "-q", d]).returncode == 0:
        return
    if not os.path.exists(img):
        subprocess.run(["fallocate", "-l", f"{DISK_MB}M", img], check=True)
        subprocess.run(["mkfs.ext4", "-q", "-F", img], check=True)
    subprocess.run(["mount", "-o", "loop,nosuid,nodev", img, d], check=True)
    _own(d, sysuser)


def migrate_admin(uid, sysuser):
    """Admin ရဲ့ လက်ရှိ loop disk ကို plain folder အဖြစ် ပြောင်း (data မပျက်အောင် copy)"""
    d = user_dir(uid)
    img = d + ".img"
    if not os.path.exists(img):
        return
    subprocess.run(["systemctl", "stop", f"tgbot-{uid}"], capture_output=True)
    if subprocess.run(["mountpoint", "-q", d]).returncode == 0:
        subprocess.run(["umount", d], check=True)
    tmp = d + ".mig"
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(["mount", "-o", "loop,ro", img, tmp], check=True)
    try:
        subprocess.run(["cp", "-a", tmp + "/.", d + "/"], check=True)
    finally:
        subprocess.run(["umount", tmp], check=False)
    os.rmdir(tmp)
    _own(d, sysuser)
    os.remove(img)


def mount_all():
    for rec in list_users().values():
        try:
            if is_unlimited(rec):
                migrate_admin(rec["uid"], rec["sysuser"])
            else:
                mount_disk(rec["uid"], rec["sysuser"], rec.get("role", "user"))
            b = slot(rec, 2)["uid"]
            if os.path.isdir(user_dir(b)):
                mount_disk(b, rec["sysuser"], rec.get("role", "user"))
        except (subprocess.CalledProcessError, OSError):
            pass


def create_user(username, pw, role="user"):
    if not NAME_RE.match(username):
        raise ValueError("Username: a-z 0-9 _ (3-20 လုံး)")
    if role not in ROLES:
        raise ValueError("Role မမှန်ပါ")
    if len(pw) < 10:
        raise ValueError("Password အနည်းဆုံး ၁၀ လုံး")
    with _LOCK:
        db = _load()
        if username in db:
            raise ValueError("Username ရှိပြီးသား")
        uid = secrets.token_hex(4)
        sysuser = f"u_{uid}"
        subprocess.run(["useradd", "--system", "--no-create-home",
                        "--shell", "/usr/sbin/nologin", sysuser], check=True)
        db[username] = {"uid": uid, "sysuser": sysuser, "pw": hash_pw(pw), "role": role,
                        "bot": {"packages": [], "enabled": False, "has_token": False}}
        _save(db)
    mount_disk(uid, sysuser, role)
    return uid


def set_role(username, role, me):
    if role not in ROLES:
        raise ValueError("Role မမှန်ပါ")
    if username == me and role != "admin":
        raise ValueError("ကိုယ့်အကောင့်ကို admin ကနေ ပြန်ချလို့ မရပါ")
    with _LOCK:
        db = _load()
        rec = db.get(username)
        if not rec:
            raise ValueError("User မရှိပါ")
        old = rec["role"]
        if old == "admin" and role != "admin":
            raise ValueError("Admin ကို user ပြန်ပြောင်းခြင်း လောလောဆယ် မရပါ")
        rec["role"] = role
        _save(db)
    if role == "admin" and old != "admin":
        migrate_admin(rec["uid"], rec["sysuser"])
    return True
