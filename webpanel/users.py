"""Accounts, per-user 1 GB disk image, Linux system user."""
import hashlib, hmac, json, os, re, secrets, subprocess, threading

USERS_DB = os.environ.get("VPSPANEL_USERS", "/etc/vps-webpanel/users.json")
DATA_ROOT = os.environ.get("VPSPANEL_DATA", "/opt/vps-webpanel/users")
DISK_MB = 1024
NAME_RE = re.compile(r"^[a-z0-9_]{3,20}$")
ROLES = ("admin", "developer", "user")
_LOCK = threading.RLock()


def _load():
    try:
        with open(USERS_DB) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def _save(db):
    os.makedirs(os.path.dirname(USERS_DB), mode=0o700, exist_ok=True)
    tmp = USERS_DB + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(db, f, indent=2)
    os.replace(tmp, USERS_DB)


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
    return rec if hmac.compare_digest(hash_pw(pw, salt), rec["pw"]) else None


def get(username):
    with _LOCK:
        return _load().get(username)


def list_users():
    with _LOCK:
        return dict(_load())


def update_bot(username, **kw):
    with _LOCK:
        db = _load()
        db[username].setdefault("bot", {}).update(kw)
        _save(db)


def user_dir(uid):
    return os.path.join(DATA_ROOT, uid)


def mount_disk(uid, sysuser):
    """1 GB loop image ကို user folder အဖြစ် mount → disk hard limit"""
    d = user_dir(uid)
    img = d + ".img"
    os.makedirs(d, exist_ok=True)
    if subprocess.run(["mountpoint", "-q", d]).returncode == 0:
        return
    if not os.path.exists(img):
        subprocess.run(["fallocate", "-l", f"{DISK_MB}M", img], check=True)
        subprocess.run(["mkfs.ext4", "-q", "-F", img], check=True)
    subprocess.run(["mount", "-o", "loop,nosuid,nodev", img, d], check=True)
    subprocess.run(["chown", f"{sysuser}:{sysuser}", d], check=True)


def mount_all():
    for rec in list_users().values():
        try:
            mount_disk(rec["uid"], rec["sysuser"])
        except subprocess.CalledProcessError:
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
        db[username] = {"uid": uid, "sysuser": sysuser, "pw": hash_pw(pw),
                        "role": role,
                        "bot": {"packages": [], "enabled": False, "has_token": False}}
        _save(db)
    mount_disk(uid, sysuser)
    return uid
