#!/usr/bin/env bash
# ikev2-easy installer, AGPL-3.0-only, Copyright (C) 2026 Lorenzo Loconsole
#
#   ./install.sh             asks what you need
#   ./install.sh full        a new IKEv2 VPN server and its page (Docker)
#   ./install.sh dashboard   only the page, for an IKEv2 VPN you already run
#   ./install.sh update-vpn  the newest VPN image, for a server made with "full"
#
# It never changes or restarts a VPN that is already there, and asks before it installs anything.
set -euo pipefail
cd "$(dirname "$0")"

b=""; n=""; [ -t 1 ] && { b=$(printf '\033[1m'); n=$(printf '\033[0m'); }
say()  { printf '%s\n' "$*"; }
head2(){ printf '\n%s%s%s\n' "$b" "$*" "$n"; }
die()  { printf '\n%s\n' "$*" >&2; exit 1; }
ask()  { local a; read -r -p "$1${2:+ [$2]}: " a || die "No answer, stopped."; REPLY=${a:-${2:-}}; }
yes()  { local a; read -r -p "$1 [Y/n]: " a || return 1; [[ ! $a =~ ^[Nn] ]]; }
yes_n(){ local a; read -r -p "$1 [y/N]: " a || return 1; [[ $a =~ ^[Yy] ]]; }
is_ip(){ [[ $1 =~ ^((25[0-5]|2[0-4][0-9]|1?[0-9]?[0-9])(\.|$)){4}$ ]] && [[ $1 != *. ]]; }
is_public(){ [ -n "$1" ] && ! [[ $1 =~ ^(10\.|127\.|169\.254\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.|100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.) ]]; }
is_name(){ [[ $1 =~ ^([A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}$ ]]; }
is_net(){ [[ $1 =~ ^([0-9.]+)/([0-9]|[12][0-9]|3[0-2])$ ]] && is_ip "${BASH_REMATCH[1]}"; }
code() { LC_ALL=C tr -dc 'a-hjkmnp-z2-9' < /dev/urandom 2>/dev/null | head -c 16 || true; }
udp_used(){ command -v ss >/dev/null && ss -Hlun 2>/dev/null | awk '{print $4}' | grep -qE "[:.]$1\$"; }
tcp_used(){ command -v ss >/dev/null && ss -Hltn 2>/dev/null | awk '{print $4}' | grep -qE "[:.]$1\$"; }

[ "$(uname -s)" = Linux ] || die "Run this on the Linux server, VPS or NAS that will host the VPN. Docker Desktop on a Mac or a Windows PC does not work for this."

# This server's own address and network. A route lookup, nothing is sent.
DEV=$(ip -4 route get 1.1.1.1 2>/dev/null | grep -oE 'dev [^ ]+' | cut -d' ' -f2 || true)
LAN_IP=$(ip -4 route get 1.1.1.1 2>/dev/null | grep -oE 'src [^ ]+' | cut -d' ' -f2 || true)
HOME_NET=$( [ -n "$DEV" ] && ip -4 route show dev "$DEV" scope link 2>/dev/null | awk '$1 ~ /\// && $1 !~ /^169\.254/ {print $1; exit}' || true)

need_docker() {
  command -v docker >/dev/null || die "Docker is not installed. See https://docs.docker.com/engine/install/ and then run this again."
  docker info >/dev/null 2>&1 || die "Docker does not answer. Start it, or run this again with sudo."
  docker compose version >/dev/null 2>&1 || die "Docker Compose is missing. See https://docs.docker.com/compose/install/linux/"
  if [ -e .env ]; then
    say "This folder is already set up (.env exists)."
    yes "Start again with new settings? The old file is kept as .env.old" || exit 0
    mv .env .env.old
  fi
  ! docker container inspect ikev2-easy >/dev/null 2>&1 || die "A container named ikev2-easy already exists. Remove it first: docker rm -f ikev2-easy"
}

ask_place() {
  head2 "Where is this server?"
  say "  1) At home or in an office, behind a router"
  say "  2) In a data centre (VPS, cloud), with its own public address"
  # No default: the wrong answer would open the page to the whole internet
  while :; do
    ask "Your choice, 1 or 2"
    case $REPLY in 1|2) PLACE=$REPLY; break;; esac
  done
  WEB_BIND=127.0.0.1
  TLS=""
  if [ "$PLACE" = 2 ]; then
    say "The page will only answer on the server itself, because it hands out keys. You open it through SSH."
  elif is_public "$LAN_IP"; then
    say "This server has a public address ($LAN_IP), so the page will only answer on the server itself. You open it through SSH."
  else
    say "Phones need to open the page to scan its QR codes. The page hands out the keys of your devices, so on"
    say "your network it uses HTTPS, with a certificate it makes itself: each browser warns once that it does not"
    say "know it. Without this, the page only answers on the server itself and you open it through SSH."
    if yes_n "Open the page to your own network?"; then WEB_BIND=0.0.0.0; TLS=self-signed; fi
  fi
}

ask_web_port() {
  while :; do
    ask "Port for the page" 8090
    [[ $REPLY =~ ^[0-9]{2,5}$ ]] && [ "$REPLY" -le 65535 ] || { say "Enter a number up to 65535."; continue; }
    tcp_used "$REPLY" && { say "Port $REPLY is in use."; continue; }
    WEB_PORT=$REPLY; return
  done
}

ask_home_net() {
  [ "$PLACE" = 2 ] && { HOME_NET=${HOME_NET:-192.168.1.0/24}; return; }
  while :; do
    ask "Your home network, for devices that should reach only that" "${HOME_NET:-192.168.1.0/24}"
    is_net "$REPLY" && { HOME_NET=$REPLY; return; }
    say "It looks like 192.168.1.0/24."
  done
}

start_docker() {
  local file
  file=$(sed -n 's/^COMPOSE_FILE=//p' .env)
  if docker compose pull; then
    docker compose up -d
  else
    say "The ready-made page image could not be downloaded. Building it on this server instead."
    docker compose -f "$file" -f compose.build.yml up -d --build
  fi
}

wait_for_page() {
  local i
  for i in $(seq 90); do
    # Docker accepts connections before the page itself does, so ask for a real answer (with HTTPS: the way there)
    (exec 3<>"/dev/tcp/127.0.0.1/$WEB_PORT" && printf 'GET /api/session HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n' >&3 && IFS= read -r -t 5 l <&3 \
      && [[ $l == *" 200 "* || $l == *" 301 "* ]]) 2>/dev/null && return 0
    sleep 2
  done
  return 1
}

finish() {
  head2 "Ready"
  if [ "$WEB_BIND" = 127.0.0.1 ]; then
    say "On your own computer, run this and leave it open (replace USER, and the address if it is a private one):"
    say "  ssh -L $WEB_PORT:127.0.0.1:$WEB_PORT USER@${LAN_IP:-this-server}"
    say "Then open this link to create your admin account:"
    say "  ${b}http://localhost:$WEB_PORT/#setup=$SETUP_CODE$n"
  else
    say "Open this link to create your admin account:"
    say "  ${b}https://${LAN_IP:-this-server}:$WEB_PORT/#setup=$SETUP_CODE$n"
    local fp; fp=$(fingerprint)
    say "Your browser warns that it does not know the page's certificate. Go on only if its SHA-256 fingerprint is:"
    say "  ${fp:-(see the log: \"HTTPS certificate SHA-256 fingerprint\")}"
    say "Keep port $WEB_PORT closed on your router. Only the VPN itself has to be reachable from outside."
  fi
}

# The page writes its certificate's fingerprint to its log when it starts
fingerprint() {
  { if [ "${NATIVE:-}" = 1 ]; then journalctl -u ikev2-easy -n 300 --no-pager; else docker compose logs --no-log-prefix ikev2-easy; fi; } 2>/dev/null \
    | sed -n 's/.*HTTPS certificate SHA-256 fingerprint: //p' | tail -n 1 || true
}

# The exact VPN image that is there now, so that it only changes when you ask for it
pin_vpn() {
  local name=hwdsl2/ipsec-vpn-server
  docker pull "$name:latest" || die "The VPN image could not be downloaded."
  VPN_IMAGE=$(docker image inspect -f '{{range .RepoDigests}}{{println .}}{{end}}' "$name:latest" | grep -m1 -E "(^|/)$name@sha256:[0-9a-f]{64}\$" || true)
  [ -n "$VPN_IMAGE" ] || die "Docker does not say which version of the VPN image it downloaded."
}

update_vpn() {
  grep -qs '^COMPOSE_FILE=compose.full.yml$' .env || die "This is for a VPN that was made here with ./install.sh full."
  local old
  old=$(sed -n 's/^VPN_IMAGE=//p' .env)
  pin_vpn
  [ "$old" != "$VPN_IMAGE" ] || { say "The VPN is up to date."; exit 0; }
  say "Now:  ${old:-hwdsl2/ipsec-vpn-server:latest}"
  say "New:  $VPN_IMAGE"
  yes "Update? Devices disconnect for a moment" || { say "Nothing was changed."; exit 0; }
  (umask 077; { grep -v '^VPN_IMAGE=' .env; printf 'VPN_IMAGE=%s\n' "$VPN_IMAGE"; } > .env.new)
  mv .env.new .env
  docker compose up -d
}

full() {
  need_docker
  head2 "A new IKEv2 VPN server"
  local p
  for p in 500 4500; do udp_used "$p" && die "UDP port $p is in use, so another VPN seems to run here. If it is an IKEv2 server made with hwdsl2's scripts or image, run: ./install.sh dashboard"; done
  ! docker container inspect ikev2-vpn >/dev/null 2>&1 || die "A container named ikev2-vpn already exists."
  ask_place

  head2 "Which address will your devices connect to?"
  say "A name such as vpn.example.com that points to your public address is best: it can follow you when the"
  say "address changes (your own domain, or a free dynamic DNS name). It becomes part of the VPN's"
  say "certificate, so changing it later means setting up every device again."
  say "Leave it empty to use your public IP address; the VPN then looks it up with an outside service."
  while :; do
    ask "Name"; VPN_HOST=$REPLY
    [ -z "$VPN_HOST" ] || is_name "$VPN_HOST" && break
    say "That is not a full name like vpn.example.com."
  done

  head2 "Who answers your devices' DNS questions?"
  say "  1) Quad9 (Switzerland, blocks known malicious sites)"
  say "  2) Cloudflare"
  say "  3) Google"
  say "  4) Another, for example your own AdGuard Home or Pi-hole"
  ask "Your choice" 1
  DNS2=""
  case $REPLY in
    2) DNS1=1.1.1.1; DNS2=1.0.0.1;;
    3) DNS1=8.8.8.8; DNS2=8.8.4.4;;
    4) while :; do ask "Its IP address"; is_ip "$REPLY" && break; say "Enter an address like 192.168.1.2."; done; DNS1=$REPLY;;
    *) DNS1=9.9.9.9; DNS2=149.112.112.112;;
  esac

  head2 "The page"
  ask_home_net
  ask_web_port
  SETUP_CODE=$(code)

  head2 "Summary"
  say "  Address for devices  ${VPN_HOST:-your public IP address}"
  say "  DNS                  $DNS1 $DNS2"
  [ "$PLACE" = 2 ] || say "  Home network         $HOME_NET"
  say "  Page                 port $WEB_PORT"
  yes "Install now? This downloads the VPN image and starts two containers" || { say "Nothing was changed."; exit 0; }

  pin_vpn
  (umask 077; cat > .env) <<EOF
COMPOSE_FILE=compose.full.yml
VPN_IMAGE=$VPN_IMAGE
VPN_HOST=$VPN_HOST
DNS1=$DNS1
DNS2=$DNS2
HOME_NET=$HOME_NET
LAN_IP=$LAN_IP
WEB_BIND=$WEB_BIND
TLS=$TLS
WEB_PORT=$WEB_PORT
SETUP_CODE=$SETUP_CODE
EOF
  start_docker
  say "The VPN is making its keys. This can take a minute or two."
  wait_for_page || die "The page has not started. See what it says with: docker compose logs"
  finish
  head2 "One more thing"
  if [ "$PLACE" = 2 ]; then say "Open the UDP ports 500 and 4500 in your provider's firewall."
  else say "On your router, forward the UDP ports 500 and 4500 to ${LAN_IP:-this server}. The guide on the page shows this too."; fi
}

dashboard_docker() {
  need_docker
  local c=$1 socket
  VPN_IMAGE=$(docker inspect -f '{{.Config.Image}}' "$c")
  VPN_DATA=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/etc/ipsec.d"}}{{.Source}}{{end}}{{end}}' "$c")
  socket=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/run/pluto"}}{{.Source}}{{end}}{{end}}' "$c")
  [ -n "$VPN_DATA" ] || die "The container $c keeps its keys inside itself (nothing is mounted at /etc/ipsec.d), so they would be lost with it. See \"Run your existing VPN container with a volume\" in the README."
  if [ -z "$socket" ]; then
    head2 "One change to your VPN is needed first"
    say "The page talks to the VPN through its control socket, which the container \"$c\" does not share yet."
    say "Add one volume to it and create it again. Keys and devices stay, connections drop for a few seconds."
    say ""
    say "  With docker compose, under the VPN's volumes:     - ikev2-pluto:/run/pluto"
    say "  and at the end of the file, under volumes:          ikev2-pluto:"
    say "  With docker run, one more option:                 -v ikev2-pluto:/run/pluto"
    say ""
    die "Then run this again. Nothing was changed."
  fi
  VPN_SOCKET=$socket
  ask_place
  head2 "The page"
  ask_home_net
  ask_web_port
  SETUP_CODE=$(code)
  yes "Install the page now? Your VPN container is not touched" || { say "Nothing was changed."; exit 0; }
  (umask 077; cat > .env) <<EOF
COMPOSE_FILE=compose.dashboard.yml
VPN_IMAGE=$VPN_IMAGE
VPN_DATA=$VPN_DATA
VPN_SOCKET=$VPN_SOCKET
HOME_NET=$HOME_NET
LAN_IP=$LAN_IP
WEB_BIND=$WEB_BIND
TLS=$TLS
WEB_PORT=$WEB_PORT
SETUP_CODE=$SETUP_CODE
EOF
  start_docker
  wait_for_page || die "The page has not started. See what it says with: docker compose logs"
  finish
}

dashboard_native() {
  [ "$(id -u)" = 0 ] || die "Your VPN runs directly on this server. Run this again with sudo."
  NATIVE=1
  command -v systemctl >/dev/null || die "This needs systemd."
  ask_place
  head2 "The page"
  ask_home_net
  ask_web_port
  SETUP_CODE=$(code)
  say "This installs Python 3 and qrencode if they are missing, the folder /opt/ikev2-easy, the settings"
  say "file /etc/ikev2-easy.env and the service ikev2-easy. Your VPN is not restarted."
  yes "Go on?" || { say "Nothing was changed."; exit 0; }
  if ! command -v python3 >/dev/null || ! command -v qrencode >/dev/null; then
    if   command -v apt-get >/dev/null; then apt-get update -q && apt-get install -yq python3 qrencode
    elif command -v dnf >/dev/null;     then dnf install -y python3 qrencode
    elif command -v yum >/dev/null;     then yum install -y python3 qrencode
    else die "Install python3 and qrencode, then run this again."; fi
  fi
  python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' || die "Python 3.8 or newer is needed."
  install -d /opt/ikev2-easy
  cp -R manager.py www LICENSE NOTICE.md README.md SECURITY.md licenses install.sh Dockerfile .dockerignore compose.dashboard.yml compose.full.yml compose.build.yml ikev2-easy.service /opt/ikev2-easy/
  (umask 077; cat > /etc/ikev2-easy.env) <<EOF
MODE=dashboard
BIND=$WEB_BIND
TLS=$TLS
PORT=$WEB_PORT
HOME_NET=$HOME_NET
LAN_IP=$LAN_IP
SETUP_CODE=$SETUP_CODE
EOF
  cp ikev2-easy.service /etc/systemd/system/
  systemctl daemon-reload
  systemctl enable ikev2-easy
  systemctl restart ikev2-easy
  wait_for_page || die "The page has not started. See what it says with: journalctl -u ikev2-easy"
  finish
}

dashboard() {
  head2 "Looking for your IKEv2 VPN"
  if [ -f /etc/ipsec.d/ikev2.conf ] && command -v ipsec >/dev/null; then
    say "Found one that runs directly on this server."
    dashboard_native; return
  fi
  local c found=()
  if command -v docker >/dev/null && docker info >/dev/null 2>&1; then
    for c in $(docker ps --format '{{.Names}}'); do
      docker exec "$c" sh -c 'test -f /etc/ipsec.d/ikev2.conf && test ! -e /app/manager.py && command -v ipsec' >/dev/null 2>&1 </dev/null && found+=("$c")
    done
  fi
  if [ ${#found[@]} -eq 0 ]; then
    die "None found. The page works with IKEv2 servers made with hwdsl2's setup scripts or Docker image
(https://github.com/hwdsl2/setup-ipsec-vpn), which run Libreswan. strongSwan, Windows Server and
routers are not supported. If yours runs in Docker, start it first, or run this again with sudo."
  fi
  c=${found[0]}
  if [ ${#found[@]} -gt 1 ]; then
    say "Found: ${found[*]}"
    ask "Which one" "$c"; c=$REPLY
    [[ " ${found[*]} " == *" $c "* ]] || die "There is no VPN container named $c."
  fi
  say "Found the container \"$c\"."
  dashboard_docker "$c"
}

case ${1:-} in
  full) full;;
  update-vpn) update_vpn;;
  dashboard) dashboard;;
  "") say "${b}ikev2-easy$n"
      say "  1) Set up an IKEv2 VPN server, with the page to manage it"
      say "  2) Only the page, for an IKEv2 VPN I already run"
      ask "What do you need" 1
      if [ "$REPLY" = 2 ]; then dashboard; else full; fi;;
  *) sed -n '4,7s/^# *//p' "$(basename "$0")";;
esac
