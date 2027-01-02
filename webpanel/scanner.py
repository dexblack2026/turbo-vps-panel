""".py ဖိုင်ကို run မလုပ်ဘဲ ast နဲ့ ဖတ်ပြီး pip package စာရင်း ထုတ်"""
import ast, re, sys

MAX_BYTES = 2 * 1024 * 1024
STDLIB = set(sys.stdlib_module_names)
DENY_IMPORTS = {"ctypes", "_ctypes", "pty"}
PKG_MAP = {
    "telegram": "python-telegram-bot", "telebot": "pyTelegramBotAPI",
    "dotenv": "python-dotenv", "PIL": "Pillow", "bs4": "beautifulsoup4",
    "cv2": "opencv-python-headless", "yaml": "PyYAML", "dateutil": "python-dateutil",
    "jwt": "PyJWT", "Crypto": "pycryptodome",
}


class ScanError(Exception):
    pass


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def load_allowlist(path):
    with open(path, encoding="utf-8") as f:
        return {norm(l.strip()) for l in f if l.strip() and not l.startswith("#")}


def scan(source: bytes, allowed: set):
    if len(source) > MAX_BYTES:
        raise ScanError("ဖိုင်က 256 KB ထက်ကြီးနေတယ်")
    try:
        tree = ast.parse(source.decode("utf-8"))
    except (SyntaxError, UnicodeDecodeError) as e:
        raise ScanError(f"Python syntax error: {e}")

    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module.split(".")[0])

    bad = sorted(m for m in mods if m in DENY_IMPORTS)
    if bad:
        raise ScanError("ခွင့်မပြုတဲ့ module: " + ", ".join(bad))

    packages = sorted({PKG_MAP.get(m, m) for m in mods if m not in STDLIB})
    blocked = [p for p in packages if norm(p) not in allowed]
    if blocked:
        raise ScanError("Allowlist မှာ မရှိတဲ့ package: " + ", ".join(blocked))
    return packages
