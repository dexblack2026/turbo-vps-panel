#!/usr/bin/env bash
# =====================================================
#  TURBO Panel - VPS management menu + Web Panel
#                (Telegram bot & userbot run from the web panel)
#  Supports: Ubuntu / Debian
#
#  Run with:
#    bash <(curl -fsSL https://YOUR-DOMAIN/vps-panel.sh)
#  or:
#    curl -fsSL https://YOUR-DOMAIN/vps-panel.sh -o vps-panel.sh && sudo bash vps-panel.sh
# =====================================================

set -u

TURBO_VERSION="3.0"

# ---------- Theme ----------
if [[ -t 1 && ${TERM:-dumb} != dumb && -z ${NO_COLOR:-} ]]; then
  RED=$'\033[38;5;203m'; GREEN=$'\033[38;5;78m'; YELLOW=$'\033[38;5;221m'
  BLUE=$'\033[38;5;75m'; CYAN=$'\033[38;5;51m'; MAG=$'\033[38;5;141m'
  GREY=$'\033[38;5;245m'; BOLD=$'\033[1m'; NC=$'\033[0m'
else
  RED=''; GREEN=''; YELLOW=''; BLUE=''; CYAN=''; MAG=''; GREY=''; BOLD=''; NC=''
fi

COLS=$(tput cols 2>/dev/null || echo 80)
[[ $COLS =~ ^[0-9]+$ ]] || COLS=80
W=$(( COLS - 2 )); (( W > 44 )) && W=44; (( W < 26 )) && W=26
PROMPT="  ${CYAN}❯${NC} Choose: "

# ---------- Root check ----------
if [[ $EUID -ne 0 ]]; then
  echo -e "${RED}Please run as root: sudo bash $0${NC}"
  exit 1
fi

# ---------- OS check ----------
if ! command -v apt-get >/dev/null 2>&1; then
  echo -e "${RED}Only Ubuntu/Debian is supported.${NC}"
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive

# ---------- UI helpers ----------
pause() { echo; read -rp "  ${GREY}Press Enter to continue…${NC} " _; }
ok()    { echo -e "  ${GREEN}✔${NC} $*"; }
warn()  { echo -e "  ${YELLOW}⚠${NC} $*"; }
err()   { echo -e "  ${RED}✖${NC} $*"; }
info()  { echo -e "  ${BLUE}ℹ${NC} $*"; }

rule()  { local i s=""; for ((i=0;i<W;i++)); do s+="─"; done; echo -e "  ${GREY}${s}${NC}"; }
title() { echo; echo -e "  ${MAG}${BOLD}▌${NC} ${BOLD}$*${NC}"; rule; }
opt()   { printf "  ${CYAN}${BOLD}%2s${NC} ${GREY}›${NC} %s\n" "$1" "$2"; }

# Progress bar: pbar <percent>
pbar() {
  local p=$1 w=20 f i s="" col=$GREEN
  (( p < 0 )) && p=0; (( p > 100 )) && p=100
  (( p >= 70 )) && col=$YELLOW; (( p >= 90 )) && col=$RED
  f=$(( p * w / 100 ))
  for ((i=0;i<w;i++)); do if (( i < f )); then s+="█"; else s+="░"; fi; done
  printf "%s%s%s %3d%%" "$col" "$s" "$NC" "$p"
}

# Run a command with a spinner; output goes to a temp log (shown only on failure).
# usage: spin_run "Message" command args...
spin_run() {
  local msg=$1; shift
  local log rc pid i=0
  local frames=(⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏)
  log=$(mktemp)
  "$@" >"$log" 2>&1 </dev/null &
  pid=$!
  if [[ -t 1 ]]; then
    while kill -0 "$pid" 2>/dev/null; do
      printf "\r  ${CYAN}%s${NC} %s" "${frames[i++ % 10]}" "$msg"
      sleep 0.1
    done
    printf "\r\033[K"
  fi
  wait "$pid"; rc=$?
  if (( rc == 0 )); then ok "$msg"; else err "$msg ${GREY}(failed)${NC}"; tail -n 8 "$log" | sed 's/^/      /'; fi
  rm -f "$log"
  return $rc
}

# ---------- Banner / header ----------
banner() {
  local l=(
    "████████╗██╗   ██╗██████╗ ██████╗  ██████╗ "
    "╚══██╔══╝██║   ██║██╔══██╗██╔══██╗██╔═══██╗"
    "   ██║   ██║   ██║██████╔╝██████╔╝██║   ██║"
    "   ██║   ██║   ██║██╔══██╗██╔══██╗██║   ██║"
    "   ██║   ╚██████╔╝██║  ██║██████╔╝╚██████╔╝"
    "   ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚═════╝  ╚═════╝ "
  )
  local shades=(51 45 39 33 99 135) i
  echo
  if (( COLS >= 46 )); then
    for i in "${!l[@]}"; do
      if [[ -n $NC ]]; then printf '  \033[38;5;%sm%s\033[0m\n' "${shades[i]}" "${l[i]}"; else printf '  %s\n' "${l[i]}"; fi
    done
  else
    echo -e "  ${CYAN}${BOLD}⚡ T U R B O ⚡${NC}"
  fi
  echo -e "  ${GREY}VPS PANEL · v${TURBO_VERSION} · Bot Hosting Panel${NC}"
}

PUBIP=""
get_ip() {
  [[ -n $PUBIP ]] && return
  PUBIP=$(curl -4 -fsS --max-time 3 https://ifconfig.me 2>/dev/null || true)
  [[ -z $PUBIP ]] && PUBIP=$(hostname -I 2>/dev/null | awk '{print $1}')
  [[ -z $PUBIP ]] && PUBIP="N/A"
}

chip() { case $2 in active|running) printf '%s●%s %s' "$GREEN" "$NC" "$1" ;; *) printf '%s●%s %s' "$RED" "$NC" "$1" ;; esac; }

header() {
  clear
  banner
  rule
  local ram os
  ram=$(free -m 2>/dev/null | awk '/^Mem:/ {printf "%d%%", $3*100/$2}')
  os=$(. /etc/os-release && echo "$PRETTY_NAME")
  echo -e "  ${CYAN}●${NC} ${GREY}Host${NC}  ${BOLD}$(hostname)${NC}"
  echo -e "  ${CYAN}●${NC} ${GREY}IP  ${NC}  ${BOLD}${PUBIP}${NC}"
  echo -e "  ${CYAN}●${NC} ${GREY}OS  ${NC}  ${os}"
  echo -e "  ${CYAN}●${NC} ${GREY}Up  ${NC}  $(uptime -p | sed 's/^up //') · RAM ${ram:-?}"
  echo -e "  $(chip Panel "$(wp_state)")   $(chip Tunnel "$(cf_state)")"
  rule
}

# ---------- 1. System info ----------
sys_info() {
  header
  title "System Info"
  local mt mu dpct dtxt st su
  read -r mt mu < <(free -m | awk '/^Mem:/ {print $2, $3}')
  read -r st su < <(free -m | awk '/^Swap:/ {print $2, $3}')
  dpct=$(df -P / | awk 'NR==2 {gsub("%","",$5); print $5}')
  dtxt=$(df -h / | awk 'NR==2 {print $3"/"$2}')
  echo -e "  ${GREY}CPU ${NC} $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs) ($(nproc) cores)"
  echo -e "  ${GREY}Load${NC} $(cut -d' ' -f1-3 /proc/loadavg)"
  echo
  echo -e "  ${GREY}RAM ${NC} $(pbar $(( mu * 100 / mt )))  ${GREY}${mu}/${mt} MB${NC}"
  if (( ${st:-0} > 0 )); then echo -e "  ${GREY}Swap${NC} $(pbar $(( su * 100 / st )))  ${GREY}${su}/${st} MB${NC}"; fi
  echo -e "  ${GREY}Disk${NC} $(pbar "$dpct")  ${GREY}${dtxt}${NC}"
  pause
}

# ---------- 2. Update ----------
sys_update() {
  header
  title "System Update"
  spin_run "Refreshing package lists" apt-get update -y
  spin_run "Upgrading packages" apt-get -o Dpkg::Options::=--force-confold upgrade -y
  spin_run "Cleaning up" apt-get autoremove -y
  [[ -f /var/run/reboot-required ]] && warn "Reboot required."
  pause
}

# ---------- 3. Basic tools ----------
install_tools() {
  header
  title "Basic Tools Install"
  spin_run "Installing curl wget git nano htop unzip zip ufw fail2ban net-tools" \
    apt-get install -y curl wget git nano htop unzip zip ufw fail2ban net-tools
  pause
}

# ---------- 4. Firewall ----------
firewall_menu() {
  while true; do
    header
    title "Firewall (UFW)"
    opt 1 "Enable firewall (allows SSH first)"
    opt 2 "Open a port"
    opt 3 "Close a port (delete rule)"
    opt 4 "Show status"
    opt 5 "Disable firewall"
    opt 0 "Back"
    echo
    read -rp "$PROMPT" c
    case $c in
      1)
        command -v ufw >/dev/null || apt-get install -y ufw
        local sshp
        sshp=$(grep -E '^\s*Port ' /etc/ssh/sshd_config | awk '{print $2}' | head -n1)
        sshp=${sshp:-22}
        ufw default deny incoming
        ufw default allow outgoing
        ufw allow "${sshp}/tcp"
        ufw allow 80/tcp
        ufw allow 443/tcp
        ufw --force enable
        ok "UFW enabled (SSH:${sshp}, 80, 443 allowed)"
        pause ;;
      2)
        read -rp "  Port number: " p
        read -rp "  Protocol (tcp/udp) [tcp]: " pr; pr=${pr:-tcp}
        if [[ $p =~ ^[0-9]+$ ]] && (( p>=1 && p<=65535 )); then
          ufw allow "${p}/${pr}" && ok "Port $p/$pr opened"
        else err "Invalid port"; fi
        pause ;;
      3)
        read -rp "  Port number: " p
        read -rp "  Protocol (tcp/udp) [tcp]: " pr; pr=${pr:-tcp}
        ufw delete allow "${p}/${pr}" && ok "Rule deleted"
        pause ;;
      4) ufw status verbose; pause ;;
      5) ufw disable && warn "Firewall disabled"; pause ;;
      0) return ;;
      *) err "Invalid choice" ; sleep 1 ;;
    esac
  done
}

# ---------- 5. SSH security ----------
ssh_menu() {
  while true; do
    header
    title "SSH Security / Users"
    opt 1 "Change SSH port"
    opt 2 "Disable root password login"
    opt 3 "Create a new sudo user"
    opt 4 "Enable Fail2ban"
    opt 0 "Back"
    echo
    read -rp "$PROMPT" c
    case $c in
      1)
        read -rp "  New port (1024-65535): " np
        if [[ $np =~ ^[0-9]+$ ]] && (( np>=1024 && np<=65535 )); then
          cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
          sed -i -E "s/^#?\s*Port .*/Port ${np}/" /etc/ssh/sshd_config
          command -v ufw >/dev/null && ufw allow "${np}/tcp"
          if sshd -t; then
            systemctl restart ssh 2>/dev/null || systemctl restart sshd
            ok "SSH port => ${np} (test a new login on this port before closing this session!)"
          else
            cp /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
            err "Config invalid, previous config restored"
          fi
        else err "Invalid port"; fi
        pause ;;
      2)
        warn "Do NOT do this unless an SSH key is installed, or you will be locked out."
        read -rp "  Continue? (yes/no): " a
        if [[ $a == yes ]]; then
          cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
          sed -i -E "s/^#?\s*PermitRootLogin .*/PermitRootLogin prohibit-password/" /etc/ssh/sshd_config
          sed -i -E "s/^#?\s*PasswordAuthentication .*/PasswordAuthentication no/" /etc/ssh/sshd_config
          if sshd -t; then
            systemctl restart ssh 2>/dev/null || systemctl restart sshd
            ok "Password login disabled"
          else
            cp /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
            err "Config invalid, previous config restored"
          fi
        fi
        pause ;;
      3)
        read -rp "  Username: " u
        if [[ $u =~ ^[a-z_][a-z0-9_-]{0,31}$ ]]; then
          adduser --gecos "" "$u" && usermod -aG sudo "$u" && ok "User '$u' created (with sudo)"
        else err "Invalid username"; fi
        pause ;;
      4)
        spin_run "Installing Fail2ban" apt-get install -y fail2ban
        systemctl enable --now fail2ban >/dev/null 2>&1
        ok "Fail2ban enabled"
        pause ;;
      0) return ;;
      *) err "Invalid choice"; sleep 1 ;;
    esac
  done
}

# ---------- 6. Web server ----------
web_menu() {
  while true; do
    header
    title "Web Server"
    opt 1 "Nginx install"
    opt 2 "Add SSL (Let's Encrypt)"
    opt 3 "Nginx restart"
    opt 4 "Nginx config test"
    opt 0 "Back"
    echo
    read -rp "$PROMPT" c
    case $c in
      1)
        spin_run "Installing Nginx" apt-get install -y nginx
        systemctl enable --now nginx >/dev/null 2>&1
        pause ;;
      2)
        read -rp "  Domain (e.g. example.com): " d
        read -rp "  Email: " e
        if [[ -n $d && -n $e ]]; then
          spin_run "Installing certbot" apt-get install -y certbot python3-certbot-nginx
          certbot --nginx -d "$d" -m "$e" --agree-tos --no-eff-email --redirect
        else err "Domain and email are required"; fi
        pause ;;
      3) systemctl restart nginx && ok "Restarted"; pause ;;
      4) nginx -t; pause ;;
      0) return ;;
      *) err "Invalid choice"; sleep 1 ;;
    esac
  done
}

# ---------- 7. Docker ----------
install_docker() {
  header
  title "Docker Install"
  if command -v docker >/dev/null; then
    ok "Docker already installed: $(docker --version)"
  else
    spin_run "Installing Docker" bash -c 'curl -fsSL https://get.docker.com | sh' \
      && { systemctl enable --now docker >/dev/null 2>&1; ok "Docker is running"; }
  fi
  pause
}

# ---------- 8. Swap ----------
swap_menu() {
  header
  title "Swap"
  swapon --show
  echo
  if swapon --show | grep -q '/swapfile'; then
    warn "Swapfile already exists"
  else
    read -rp "  Swap size in GB (e.g. 2): " s
    if [[ $s =~ ^[0-9]+$ ]] && (( s>0 )); then
      fallocate -l "${s}G" /swapfile || dd if=/dev/zero of=/swapfile bs=1M count=$((s*1024))
      chmod 600 /swapfile
      mkswap /swapfile && swapon /swapfile
      grep -q '/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
      ok "Swap ${s}GB created"
    else err "Invalid value"; fi
  fi
  pause
}

# ---------- 9. Backup ----------
backup_menu() {
  header
  title "Backup"
  read -rp "  Folder to back up (e.g. /var/www): " src
  [[ -d $src ]] || { err "Folder not found"; pause; return; }
  mkdir -p /root/backups
  out="/root/backups/$(basename "$src")-$(date +%F-%H%M).tar.gz"
  tar -czf "$out" "$src" && ok "Backup done: $out ($(du -h "$out" | cut -f1))"
  pause
}

# ---------- 10. Services / Monitor ----------
monitor_menu() {
  header
  title "Monitor"
  echo -e "  ${BOLD}Listening ports${NC}"
  command -v ss >/dev/null || { apt-get update -y >/dev/null 2>&1; apt-get install -y iproute2 >/dev/null 2>&1; }
  ss -tulpn 2>/dev/null | head -n 25 || echo "(ss not available)"
  echo
  echo -e "  ${BOLD}Top 5 CPU${NC}"
  ps aux --sort=-%cpu | head -n 6
  echo
  echo -e "  ${BOLD}Top 5 RAM${NC}"
  ps aux --sort=-%mem | head -n 6
  pause
}

# ---------- 11. Speedtest / network ----------
net_menu() {
  header
  title "Network"
  echo -e "  ${GREY}Public IP${NC} : ${BOLD}$(curl -4 -fsS --max-time 5 https://ifconfig.me 2>/dev/null || echo N/A)${NC}"
  echo -e "  ${GREY}Ping 1.1.1.1${NC}:"
  ping -c 3 1.1.1.1
  pause
}

# ---------- 12. Reboot ----------
do_reboot() {
  read -rp "  Reboot now? (yes/no): " a
  [[ $a == yes ]] && reboot
}

# ---------- 13. Cloudflare Tunnel ----------
CF_DIR=/etc/cloudflared-panel
CF_TOKEN_FILE=$CF_DIR/token
CF_LOG=/var/log/cloudflared-panel.log

# Run a command fully detached from this terminal: new session (setsid), ignores
# hangup (nohup), no tty on stdin, and re-parented to init via the subshell.
# It keeps running after you close the terminal. Env vars set before the call are inherited.
detach_run() {
  local log=$1; shift
  if command -v setsid >/dev/null 2>&1; then
    ( setsid nohup "$@" >> "$log" 2>&1 < /dev/null & )
  else
    ( nohup "$@" >> "$log" 2>&1 < /dev/null & )
  fi
}

# systemd is missing in most containers (Railway, Docker, etc.)
have_systemd() { [[ -d /run/systemd/system ]] && command -v systemctl >/dev/null 2>&1; }
cf_installed() { command -v cloudflared >/dev/null 2>&1; }
cf_running() { pgrep -x cloudflared >/dev/null 2>&1; }

cf_state() {
  if have_systemd; then
    systemctl is-active cloudflared 2>/dev/null || true
  elif cf_running; then
    echo active
  else
    echo inactive
  fi
}

cf_install() {
  if cf_installed; then
    ok "cloudflared already installed: $(cloudflared --version 2>&1 | head -n1)"
    return 0
  fi
  mkdir -p --mode=0755 /usr/share/keyrings
  if ! spin_run "Downloading Cloudflare key" curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg \
      -o /usr/share/keyrings/cloudflare-main.gpg; then
    err "Could not download Cloudflare key (check internet)"; return 1
  fi
  echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' \
    > /etc/apt/sources.list.d/cloudflared.list
  spin_run "Installing cloudflared" bash -c 'apt-get update -y && apt-get install -y cloudflared'
  if cf_installed; then return 0; else err "Install failed"; return 1; fi
}

# Run cloudflared as a background process (no systemd). Token is passed via
# environment variable so it does not show up in the process list.
cf_start_bg() {
  if [[ ! -s $CF_TOKEN_FILE ]]; then err "No saved token. Use option 1 first."; return 1; fi
  command -v pgrep >/dev/null || { apt-get update -y >/dev/null 2>&1; apt-get install -y procps; }
  pkill -x cloudflared 2>/dev/null; sleep 1
  : > "$CF_LOG"
  TUNNEL_TOKEN=$(cat "$CF_TOKEN_FILE") detach_run "$CF_LOG" cloudflared tunnel --no-autoupdate run
  local i
  for i in 1 2 3 4 5 6 7 8 9 10; do
    sleep 1
    if cf_running && grep -q "Registered tunnel connection" "$CF_LOG" 2>/dev/null; then return 0; fi
  done
  return 1
}

cf_connect() {
  cf_install || return 1
  echo
  echo -e "  ${BOLD}Cloudflare Zero Trust › Networks › Tunnels${NC} → copy your Tunnel token and paste it below."
  echo -e "  ${GREY}(Token starts with eyJ... You can also paste the whole install command)${NC}"
  echo -e "  ${GREY}Pasted text is hidden on screen.${NC}"
  read -rsp "  Token: " raw; echo

  # If the whole command was pasted, extract only the token
  local token
  token=$(echo "$raw" | tr -d '[:space:]' | sed -E 's/.*(eyJ[A-Za-z0-9_=-]+)$/\1/')

  if [[ ! $token =~ ^eyJ[A-Za-z0-9_=-]{40,}$ ]]; then
    err "Invalid token format"
    return 1
  fi

  if have_systemd; then
    # If a service already exists, remove it first
    if systemctl list-unit-files 2>/dev/null | grep -q '^cloudflared.service'; then
      warn "Tunnel service already exists, replacing it..."
      cloudflared service uninstall >/dev/null 2>&1
    fi

    if cloudflared service install "$token"; then
      systemctl enable --now cloudflared >/dev/null 2>&1
      sleep 3
      if systemctl is-active --quiet cloudflared; then
        ok "Tunnel connected"
        info "Set the Hostname/Service (e.g. http://localhost:80) in the Cloudflare Dashboard."
      else
        err "Service is not running. Check logs (option 4)"
      fi
    else
      err "Tunnel service install failed"
    fi
  else
    warn "systemd not available (container). Running cloudflared as a background process."
    # Remove a leftover SysV service from an earlier failed install
    if [[ -e /etc/init.d/cloudflared ]]; then
      cloudflared service uninstall >/dev/null 2>&1
      rm -f /etc/init.d/cloudflared
    fi
    mkdir -p "$CF_DIR"; chmod 700 "$CF_DIR"
    ( umask 077; printf '%s' "$token" > "$CF_TOKEN_FILE" )
    echo "  Connecting..."
    if cf_start_bg; then
      ok "Tunnel connected (background process)"
      info "It keeps running after you close this terminal."
      info "Set the Hostname/Service in the Cloudflare Dashboard (web panel: menu 14 shows the port)."
      warn "In a container the tunnel stops when the container restarts. Re-run option 1 or 3 then."
    else
      err "Tunnel did not connect. Last log lines:"
      tail -n 12 "$CF_LOG" 2>/dev/null
    fi
  fi
  unset raw token
}

cf_status() {
  if have_systemd; then
    systemctl status cloudflared --no-pager 2>&1 | head -n 20
  else
    echo "  State : $(cf_state)"
    cf_running && echo "  PID   : $(pgrep -x cloudflared | head -n1)"
    echo "  --- last log lines ---"
    tail -n 8 "$CF_LOG" 2>/dev/null || echo "  (no log yet)"
  fi
}

cf_menu() {
  while true; do
    header
    title "Cloudflare Tunnel"
    if cf_installed; then
      local st
      st=$(cf_state)
      if [[ $st == active ]]; then st="${GREEN}running${NC}"; else st="${RED}${st:-stopped}${NC}"; fi
      echo -e "  Status: $st   ${GREY}($(cloudflared --version 2>&1 | head -n1 | cut -c1-40))${NC}"
      have_systemd || echo -e "  Mode  : ${YELLOW}background process (no systemd)${NC}"
    else
      echo -e "  Status: ${YELLOW}cloudflared not installed${NC}"
    fi
    echo
    opt 1 "Enter tunnel token and connect"
    opt 2 "Show status"
    opt 3 "Restart"
    opt 4 "Show logs (last 50 lines)"
    opt 5 "Remove tunnel"
    opt 6 "Update cloudflared"
    opt 0 "Back"
    echo
    read -rp "$PROMPT" c
    case $c in
      1) cf_connect; pause ;;
      2) cf_status; pause ;;
      3)
        if have_systemd; then
          systemctl restart cloudflared && ok "Restarted"
        else
          echo "  Restarting..."
          if cf_start_bg; then ok "Restarted, tunnel connected"; else err "Did not connect"; tail -n 8 "$CF_LOG" 2>/dev/null; fi
        fi
        pause ;;
      4)
        if have_systemd; then journalctl -u cloudflared -n 50 --no-pager; else tail -n 50 "$CF_LOG" 2>/dev/null || echo "  (no log yet)"; fi
        pause ;;
      5)
        read -rp "  Remove tunnel? (yes/no): " a
        if [[ $a == yes ]]; then
          pkill -x cloudflared 2>/dev/null
          cloudflared service uninstall >/dev/null 2>&1
          rm -rf "$CF_DIR" "$CF_LOG"
          ok "Tunnel removed"
        fi
        pause ;;
      6)
        spin_run "Updating cloudflared" bash -c 'apt-get update -y && apt-get install -y --only-upgrade cloudflared'
        info "Restart the tunnel to use the new version"; pause ;;
      0) return ;;
      *) err "Invalid choice"; sleep 1 ;;
    esac
  done
}

# ---------- 14. Web Panel + Bots (via Cloudflare Tunnel) ----------
# ---------- Bot Hosting Panel (multi-user, systemd limits) ----------
WP_DIR=${WP_DIR:-/opt/vps-webpanel}
WP_CONF_DIR=${WP_CONF_DIR:-/etc/vps-webpanel}
WP_SVC=vps-webpanel
WP_UNIT=/etc/systemd/system/${WP_SVC}.service

wp_installed() { [[ -f $WP_DIR/app.py && -f $WP_UNIT ]]; }

# True if something already listens on 127.0.0.1:$1 (works without ss/netstat)
port_in_use() {
  timeout 2 bash -c 'exec 3<>/dev/tcp/127.0.0.1/"$1"' _ "$1" 2>/dev/null
}

wp_pick_port() {
  local p
  for p in $(seq 8787 8830); do
    port_in_use "$p" || { echo "$p"; return; }
  done
  echo 8787
}

wp_port() {
  local p
  p=$(grep -oP 'VPSPANEL_PORT=\K[0-9]+' "$WP_UNIT" 2>/dev/null)
  echo "${p:-8787}"
}

wp_state() {
  local s
  s=$(systemctl is-active "$WP_SVC" 2>/dev/null)
  echo "${s:-inactive}"
}

wp_start()   { systemctl enable --now "$WP_SVC" >/dev/null 2>&1; }
wp_stop()    { systemctl stop "$WP_SVC" 2>/dev/null; }
wp_restart() { systemctl restart "$WP_SVC" 2>/dev/null; sleep 1; }

wp_status() {
  systemctl status "$WP_SVC" --no-pager 2>&1 | head -n 15
}

wp_logs() {
  journalctl -u "$WP_SVC" -n 60 --no-pager
}

# ----- Writes every panel module into $WP_DIR (ui.py is its own file) -----
wp_write_files() {
  install -d -m 700 "$WP_DIR" "$WP_DIR/users" "$WP_CONF_DIR"
  install -d -m 700 /var/log/vps-webpanel

  cat > "$WP_DIR/allowed_packages.txt" <<'__ALLOW__'
# Allowed pip packages (one per line). Add here, then restart the panel.
python-telegram-bot
pyTelegramBotAPI
aiogram
telethon
requests
aiohttp
httpx
python-dotenv
Pillow
beautifulsoup4
PyYAML
python-dateutil
pytz
schedule
APScheduler
cryptography
PyJWT
qrcode
yt-dlp
__ALLOW__

  cat > "$WP_DIR/users.py" <<'__PY_USERS__'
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
__PY_USERS__

  cat > "$WP_DIR/scanner.py" <<'__PY_SCAN__'
""".py ဖိုင်ကို run မလုပ်ဘဲ ast နဲ့ ဖတ်ပြီး pip package စာရင်း ထုတ်"""
import ast, re, sys

MAX_BYTES = 256 * 1024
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
__PY_SCAN__

  cat > "$WP_DIR/runner.py" <<'__PY_RUN__'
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
__PY_RUN__

  cat > "$WP_DIR/ui.py" <<'__PY_UI__'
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
__PY_UI__

  cat > "$WP_DIR/app.py" <<'__PY_APP__'
#!/usr/bin/env python3
"""TURBO Web Panel: login, per-user bot hosting (upload → scan → install → run)."""
import json, os, secrets, subprocess, sys, threading, time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import runner, scanner, ui, users

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("VPSPANEL_PORT", "8787"))
SESSION_TTL = 8 * 3600
MAX_FAILS, LOCK_SECS = 5, 300
MAX_BODY = 400_000
ALLOWED = scanner.load_allowlist(os.path.join(HERE, "allowed_packages.txt"))

SESSIONS, FAILS = {}, {}
S_LOCK = threading.Lock()
INSTALL_LOCK = threading.Lock()
SEC = {"X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff",
       "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"}


def csp(nonce):
    script = f"'nonce-{nonce}'" if nonce else "'none'"
    return (f"default-src 'none'; style-src 'unsafe-inline'; script-src {script}; "
            "connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")


def new_session(username):
    sid = secrets.token_urlsafe(32)
    with S_LOCK:
        SESSIONS[sid] = {"user": username, "csrf": secrets.token_urlsafe(24),
                         "exp": time.time() + SESSION_TTL, "flash": None}
    return sid


def get_session(sid):
    with S_LOCK:
        s = SESSIONS.get(sid)
        if s and s["exp"] > time.time():
            return s
        SESSIONS.pop(sid, None)
        return None


def set_flash(s, kind, msg):
    with S_LOCK:
        s["flash"] = (kind, msg)


def pop_flash(s):
    with S_LOCK:
        f, s["flash"] = s["flash"], None
    return f


class H(BaseHTTPRequestHandler):
    server_version = "TURBO"
    sys_version = ""

    def log_message(self, *a):
        pass

    def sid(self):
        c = SimpleCookie(self.headers.get("Cookie", ""))
        return c["sid"].value if "sid" in c else ""

    def current(self):
        s = get_session(self.sid())
        rec = users.get(s["user"]) if s else None
        return (s, rec) if rec else (None, None)

    def out(self, code, body, ctype="text/html; charset=utf-8", nonce=None, extra=()):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", csp(nonce))
        for k, v in list(SEC.items()) + list(extra):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def go(self, loc, extra=()):
        self.send_response(303)
        self.send_header("Location", loc)
        self.send_header("Content-Length", "0")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()

    def _raw(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            return b""
        return self.rfile.read(n)

    def form(self):
        raw = self._raw().decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

    def json_body(self):
        try:
            obj = json.loads(self._raw() or b"null")
        except ValueError:
            return None
        return obj if isinstance(obj, dict) else None

    def do_GET(self):
        url = urlparse(self.path)
        nonce = secrets.token_urlsafe(16)
        if url.path == "/login":
            err = parse_qs(url.query).get("e", [""])[0]
            return self.out(200, ui.login_page(err, nonce), nonce=nonce)
        s, rec = self.current()
        if not s:
            return self.go("/login")
        if url.path == "/":
            uid = rec["uid"]
            return self.out(200, ui.dashboard(s["user"], rec["role"], rec.get("bot", {}),
                                              runner.state(uid), runner.tail_log(uid),
                                              pop_flash(s), s["csrf"], nonce), nonce=nonce)
        if url.path == "/admin":
            if rec["role"] != "admin":
                return self.out(403, ui.msg_page("ခွင့်မရှိပါ", nonce), nonce=nonce)
            rows = [{"name": n, "role": r["role"], "state": runner.state(r["uid"]),
                     "enabled": r.get("bot", {}).get("enabled", False)}
                    for n, r in sorted(users.list_users().items())]
            return self.out(200, ui.admin_page(rows, s["user"], rec["role"], pop_flash(s),
                                               s["csrf"], nonce), nonce=nonce)
        self.out(404, "not found", ctype="text/plain")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/login":
            return self.login()
        if path == "/logout":
            with S_LOCK:
                SESSIONS.pop(self.sid(), None)
            return self.go("/login", extra=[("Set-Cookie",
                           "sid=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict")])
        s, rec = self.current()
        if not s:
            if path.startswith("/api/"):
                return self.out(401, '{"ok": false, "message": "login လိုပါတယ်"}', "application/json")
            return self.go("/login")
        if path == "/api/upload":
            return self.api_upload(s, rec)
        if path == "/action":
            return self.action(s, rec)
        if path == "/admin/create":
            return self.admin_create(s, rec)
        self.out(404, "not found", ctype="text/plain")

    def login(self):
        f = self.form()
        ip = self.client_address[0]
        with S_LOCK:
            fails, locked = FAILS.get(ip, (0, 0))
        if locked > time.time():
            return self.go("/login?e=locked")
        if not users.verify(f.get("user", ""), f.get("pw", "")):
            with S_LOCK:
                fails += 1
                FAILS[ip] = (0, time.time() + LOCK_SECS) if fails >= MAX_FAILS else (fails, 0)
            return self.go("/login?e=bad")
        with S_LOCK:
            FAILS.pop(ip, None)
        sid = new_session(f.get("user", ""))
        self.go("/", extra=[("Set-Cookie", f"sid={sid}; Path=/; HttpOnly; Secure; "
                                           f"SameSite=Strict; Max-Age={SESSION_TTL}")])

    def api_upload(self, s, rec):
        def reply(code, ok, msg):
            self.out(code, json.dumps({"ok": ok, "message": msg}, ensure_ascii=False),
                     "application/json")

        body = self.json_body()
        if body is None:
            return reply(400, False, "request မမှန်ပါ")
        if body.get("csrf") != s["csrf"]:
            return reply(403, False, "Session expired — refresh လုပ်ပါ")
        fname = os.path.basename(str(body.get("filename", "")))
        if not fname.endswith(".py") or len(fname) > 100:
            return reply(400, False, "`.py` ဖိုင်သာ လက်ခံပါတယ်")

        source = str(body.get("source", "")).encode("utf-8")
        token = str(body.get("token", "")).strip()
        chat = str(body.get("chat_id", "")).strip()
        try:
            packages = scanner.scan(source, ALLOWED)
        except scanner.ScanError as e:
            return reply(400, False, str(e))
        if not token and not rec.get("bot", {}).get("has_token"):
            return reply(400, False, "Bot token ထည့်ပါ")

        uid, sysuser = rec["uid"], rec["sysuser"]
        with INSTALL_LOCK:
            try:
                if token:
                    runner.write_env(uid, token, chat)
                py = runner.prepare(uid, sysuser, source, packages)
                runner.start(uid, sysuser, py)
            except runner.RunError as e:
                return reply(500, False, str(e))
        users.update_bot(s["user"], packages=packages, enabled=True,
                         has_token=bool(token) or rec.get("bot", {}).get("has_token", False))
        reply(200, True, f"Scan OK · package {len(packages)} ခု install ပြီး bot run နေပါပြီ")

    def action(self, s, rec):
        f = self.form()
        if f.get("csrf") != s["csrf"]:
            return self.out(403, "CSRF", ctype="text/plain")
        act, uid, sysuser = f.get("act", ""), rec["uid"], rec["sysuser"]
        with INSTALL_LOCK:
            try:
                if act == "stop":
                    runner.stop(uid)
                    users.update_bot(s["user"], enabled=False)
                    set_flash(s, "ok", "ရပ်လိုက်ပါပြီ")
                elif act in ("start", "restart"):
                    if not runner.ready(uid):
                        set_flash(s, "bad", "Bot ဖိုင် သို့မဟုတ် token မရှိသေးပါ — အရင်တင်ပါ")
                    else:
                        runner.start(uid, sysuser, runner.venv_py(uid))
                        users.update_bot(s["user"], enabled=True)
                        set_flash(s, "ok", "Run လိုက်ပါပြီ")
                else:
                    set_flash(s, "bad", "Action မမှန်ပါ")
            except runner.RunError as e:
                set_flash(s, "bad", str(e))
        self.go("/")

    def admin_create(self, s, rec):
        f = self.form()
        if rec["role"] != "admin" or f.get("csrf") != s["csrf"]:
            return self.out(403, "forbidden", ctype="text/plain")
        try:
            users.create_user(f.get("user", ""), f.get("pw", ""), f.get("role", "user"))
            set_flash(s, "ok", "User ဖန်တီးပြီးပါပြီ")
        except ValueError as e:
            set_flash(s, "bad", str(e))
        except subprocess.CalledProcessError:
            set_flash(s, "bad", "User ဖန်တီးမရပါ (useradd / mount ကို စစ်ပါ)")
        self.go("/admin")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--create-admin":
        pw = sys.stdin.readline().rstrip("\n")
        try:
            users.create_user(sys.argv[2], pw, "admin")
        except ValueError as e:
            print("error:", e, file=sys.stderr)
            sys.exit(1)
        print("admin created:", sys.argv[2])
        return
    users.mount_all()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
__PY_APP__

  chmod 600 "$WP_DIR"/*.py "$WP_DIR/allowed_packages.txt"
  chmod 700 "$WP_DIR"
  ok "Panel files written to $WP_DIR"
}

wp_write_unit() {
  local port=$1
  cat > "$WP_UNIT" <<EOF
[Unit]
Description=TURBO Bot Hosting Panel
After=network.target

[Service]
Environment=VPSPANEL_PORT=$port
ExecStart=$(command -v python3) $WP_DIR/app.py
Restart=always
RestartSec=3
KillMode=process

[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload
}

wp_add_admin() {
  local u pw1 pw2
  read -rp "  Admin username [admin]: " u; u=${u:-admin}
  read -rsp "  Password (min 10 characters): " pw1; echo
  read -rsp "  Repeat password: " pw2; echo
  if [[ $pw1 != "$pw2" ]]; then err "Passwords do not match"; return 1; fi
  if printf '%s\n' "$pw1" | python3 "$WP_DIR/app.py" --create-admin "$u"; then
    ok "Admin '$u' created"
  else
    err "Could not create admin"; return 1
  fi
}

wp_install() {
  header
  title "Bot Hosting Panel · Install"
  if ! have_systemd; then err "systemd လိုအပ်ပါတယ် (Ubuntu/Debian ပုံမှန်ပါပြီး)"; pause; return; fi

  spin_run "Installing dependencies" bash -c \
    'apt-get update -y >/dev/null 2>&1; apt-get install -y python3 python3-venv e2fsprogs util-linux curl' \
    || { pause; return; }

  wp_stop
  wp_write_files || { pause; return; }

  local port def
  def=$(wp_pick_port)
  read -rp "  Panel port (localhost only) [$def]: " port; port=${port:-$def}
  if [[ ! $port =~ ^[0-9]+$ ]] || (( port < 1024 || port > 65535 )); then err "Invalid port"; pause; return; fi
  if port_in_use "$port"; then err "Port $port is in use"; pause; return; fi
  wp_write_unit "$port"

  if [[ ! -f $WP_CONF_DIR/users.json ]]; then
    info "No admin yet — create the first admin account"
    wp_add_admin || { pause; return; }
  fi

  wp_start
  sleep 2
  local html
  html=$(curl -s --max-time 5 "http://127.0.0.1:${port}/login")
  if [[ $html == *"TURBO"* ]]; then
    ok "Panel is running (http://127.0.0.1:${port})"
    wp_tunnel_help "$port"
  else
    err "Panel failed to start. Last log lines:"
    wp_logs | tail -n 12
  fi
  pause
}

wp_update() {
  if ! wp_installed; then err "Install the panel first"; return 1; fi
  wp_write_files && wp_restart && ok "Panel code updated (users & disks kept)"
}

wp_uninstall() {
  read -rp "  Remove panel, ALL bots, user disks and accounts? (yes/no): " a
  [[ $a == yes ]] || { info "Cancelled"; return; }
  [[ -n $WP_DIR && $WP_DIR == /opt/* ]] || { err "Unsafe WP_DIR"; return; }

  wp_stop
  local u sysu m
  for u in $(systemctl list-units --all --plain --no-legend 'tgbot-*' | awk '{print $1}'); do
    systemctl stop "$u" 2>/dev/null; systemctl reset-failed "$u" 2>/dev/null
  done
  if [[ -f $WP_CONF_DIR/users.json ]]; then
    for sysu in $(python3 -c 'import json,sys
for r in json.load(open(sys.argv[1])).values(): print(r["sysuser"])' "$WP_CONF_DIR/users.json" 2>/dev/null); do
      userdel "$sysu" 2>/dev/null
    done
  fi
  while read -r m; do umount "$m" 2>/dev/null; done < <(awk -v d="$WP_DIR/users/" 'index($2,d)==1{print $2}' /proc/mounts)

  systemctl disable "$WP_SVC" 2>/dev/null
  rm -f "$WP_UNIT"; systemctl daemon-reload
  rm -rf "$WP_DIR" "$WP_CONF_DIR" /var/log/vps-webpanel
  ok "Removed. Also delete the hostname in the Cloudflare Dashboard."
}

wp_bots_status() {
  systemctl list-units 'tgbot-*' --all --no-pager --no-legend | sed 's/^/  /'
  [[ -n $(systemctl list-units 'tgbot-*' --all --no-legend) ]] || info "No bots running yet"
}

wp_tunnel_help() {
  local port=${1:-$(wp_port)}
  echo
  echo -e "  ${BOLD}Connect your domain via Cloudflare Tunnel${NC}"
  echo -e "  ${CYAN}1${NC} Zero Trust › Networks › Tunnels › (your tunnel) › Edit"
  echo -e "  ${CYAN}2${NC} Public hostname › Add"
  echo -e "      ${GREY}Subdomain${NC} : host   ${GREY}(example)${NC}"
  echo -e "      ${GREY}Type     ${NC} : HTTP"
  echo -e "      ${GREY}URL      ${NC} : ${BOLD}localhost:${port}${NC}"
  echo -e "  ${CYAN}3${NC} Save, then open https://host.yourdomain.com"
  echo
  echo -e "  ${YELLOW}Security tip:${NC} Zero Trust › Access › Applications → add an"
  echo "  email-OTP policy for this hostname before visitors reach the login page."
  if [[ $(cf_state) != active ]]; then
    echo
    warn "cloudflared is not running. Connect your Tunnel token first via menu 13."
  fi
}

wp_menu() {
  while true; do
    header
    title "Bot Hosting Panel"
    if wp_installed; then
      local st
      st=$(wp_state)
      [[ $st == active ]] && st="${GREEN}running${NC}" || st="${RED}${st}${NC}"
      echo -e "  Status: $st   ${GREY}Local: http://127.0.0.1:$(wp_port)${NC}"
    else
      echo -e "  Status: ${YELLOW}not installed${NC}"
    fi
    echo
    opt 1 "Install / Reinstall"
    opt 2 "Show panel status"
    opt 3 "Add admin account"
    opt 4 "Restart panel"
    opt 5 "Show panel logs"
    opt 6 "Cloudflare Tunnel setup help"
    opt 7 "Update panel code (keeps users & bots)"
    opt 8 "Bots status"
    opt 9 "Uninstall (removes everything)"
    opt 0 "Back"
    echo
    read -rp "$PROMPT" c
    case $c in
      1) wp_install ;;
      2) wp_status; pause ;;
      3) if wp_installed; then wp_add_admin; else err "Install the panel first"; fi; pause ;;
      4) if wp_installed; then wp_restart; ok "Restarted"; else err "Install the panel first"; fi; pause ;;
      5) wp_logs; pause ;;
      6) wp_tunnel_help; pause ;;
      7) wp_update; pause ;;
      8) wp_bots_status; pause ;;
      9) wp_uninstall; pause ;;
      0) return ;;
      *) err "Invalid choice"; sleep 1 ;;
    esac
  done
}

# ---------- Main menu ----------
MENU=(
  "System Info" "System Update" "Basic Tools" "Firewall (UFW)" "SSH & Users" "Nginx + SSL" "Docker Install"
  "Swap Setup" "Backup" "Monitor" "Network Check" "Reboot" "Cloudflare Tunnel" "Bot Hosting"
)

print_menu() {
  local i half=7
  if (( COLS >= 46 )); then
    for ((i=0;i<half;i++)); do
      printf "  ${CYAN}${BOLD}%2s${NC} ${GREY}›${NC} %-17s ${CYAN}${BOLD}%2s${NC} ${GREY}›${NC} %s\n" \
        "$((i+1))" "${MENU[i]}" "$((i+half+1))" "${MENU[i+half]}"
    done
  else
    for i in "${!MENU[@]}"; do opt "$((i+1))" "${MENU[i]}"; done
  fi
  echo
  echo -e "  ${RED}${BOLD} 0${NC} ${GREY}›${NC} Exit"
  echo
}

main_menu() {
  while true; do
    header
    print_menu
    read -rp "$PROMPT" choice
    case $choice in
      1) sys_info ;;
      2) sys_update ;;
      3) install_tools ;;
      4) firewall_menu ;;
      5) ssh_menu ;;
      6) web_menu ;;
      7) install_docker ;;
      8) swap_menu ;;
      9) backup_menu ;;
      10) monitor_menu ;;
      11) net_menu ;;
      12) do_reboot ;;
      13) cf_menu ;;
      14) wp_menu ;;
      0) echo -e "\n  ${CYAN}⚡ Goodbye!${NC}\n"; exit 0 ;;
      *) err "Invalid choice"; sleep 1 ;;
    esac
  done
}

printf "  ${GREY}Loading TURBO…${NC}\r"
get_ip
main_menu
