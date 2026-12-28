# TURBO VPS Panel

Ubuntu/Debian VPS အတွက် management menu + Telegram bot hosting web panel။

## Install

```bash
sudo bash vps-panel.sh
```
Menu **14 › Bot Hosting** ကို ရွေးပြီး Install လုပ်ပါ။

## ဖိုင်များ

| ဖိုင် | အကြောင်း |
|---|---|
| `vps-panel.sh` | VPS menu + panel installer |
| `webpanel/app.py` | HTTP server, login, upload, bot control |
| `webpanel/ui.py` | HTML/CSS/JS (UI ပြင်ချင်ရင် ဒီဖိုင်) |
| `webpanel/users.py` | Accounts, per-user 1 GB disk |
| `webpanel/scanner.py` | `.py` scan + import → pip package |
| `webpanel/runner.py` | venv, pip install, systemd limits |
| `webpanel/allowed_packages.txt` | ခွင့်ပြု package စာရင်း |

## Resource limits (per bot)

- RAM 512 MB · CPU 0.5 core · Disk 1 GB · Tasks 64

## Security

- Bot တစ်ခုစီကို `u_<id>` system user နဲ့ run တယ်။
- Token ကို root-only `.env` ဖိုင်မှာ သိမ်းတယ် (`users.json` ထဲမထည့်)။
- Panel ကို localhost မှာပဲ listen လုပ်ပြီး Cloudflare Tunnel + Access နဲ့ ဖွင့်ပါ။

## သတိ

Linux VM ပေါ်မှာ အရင် test လုပ်ပါ။ Production မတင်ခင် `journalctl -u vps-webpanel` ကို စစ်ပါ။
