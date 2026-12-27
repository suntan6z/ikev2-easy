# ikev2-easy

A web page to run your own **IKEv2 VPN**: add a phone by scanning a code, see who is connected, switch a device off.

IKEv2 is built into iPhone, iPad, Mac and Windows, so most devices need **no extra app**. Android uses the free strongSwan app.

![The list of clients](docs/clients.jpg)

## What it does

- **Add a device** with a QR code (iPhone, iPad, Android) or a file (Mac, Windows, Linux).
- **See** who is online, live speed, traffic, past connections and refused attempts, kept for 90 days.
- **Block** a device at once, delete it, or give it an expiry date.
- **Choose** what each device can use the VPN for: everything, only your home network, or only the addresses you pick. The server enforces it.
- **See where** a device connects from: country, city and network operator. Off by default. The lookup happens on your server, with a free [DB-IP](https://db-ip.com) database.
- **Connect by itself** away from home (iPhone, iPad, Mac).
- **Back up and restore** everything in one file, locked with your admin password.
- Two-factor sign-in, light and dark mode, works on a phone.

## Before you start

- A **Linux** server, VPS or NAS. Docker Desktop on a Mac or Windows PC does not work for this.
- For a new server: Docker with Docker Compose.
- To reach it from outside: UDP ports **500** and **4500**, forwarded by your router or opened in your provider's firewall.
- Better with a name that points to your public address, such as `vpn.example.com`. A free dynamic DNS name is fine.

Some internet providers share one public address between customers (CGNAT). Then nobody can reach your home from outside, whatever the VPN.

## Install

```bash
git clone https://github.com/suntan6z/ikev2-easy.git
cd ikev2-easy
./install.sh
```

The installer asks which of the two you need:

| | You get | For |
|---|---|---|
| **Full** | An IKEv2 server and the page | You have no VPN yet |
| **Dashboard only** | Just the page | You already run an IKEv2 server |

At the end it prints a link with a one-time setup code. Open it, create your admin account, and follow the guide on the page.

### Dashboard only: what it works with

| Your IKEv2 server | Works |
|---|---|
| [hwdsl2/ipsec-vpn-server](https://github.com/hwdsl2/docker-ipsec-vpn-server) in Docker | Yes |
| [hwdsl2/setup-ipsec-vpn](https://github.com/hwdsl2/setup-ipsec-vpn) directly on a server | Experimental |
| strongSwan, Windows Server, a router's own VPN, other set-ups | No |

Your existing devices appear by themselves and keep working. The installer does not change or restart your VPN.

**In Docker**, your VPN container has to share its control socket with the page. If it does not yet, the installer stops and shows the one line to add: a volume at `/run/pluto`.

#### Run your existing VPN container with a volume

If your container was started without a volume at `/etc/ipsec.d`, its keys live only inside it. Copy them out **before** you recreate it:

```bash
docker cp ipsec-vpn-server:/etc/ipsec.d ~/ipsec.d-copy
```

That folder holds every key of your VPN, so keep it private and outside the `ikev2-easy` folder.

Then create it again with that folder mounted at `/etc/ipsec.d`.

## Security

The page hands out the keys of your VPN. Treat it like a safe:

- **Do not open its port to the internet.** By default the installer keeps it on `127.0.0.1`, and you reach it through SSH.
- **On your own network, use HTTPS.** If you let the installer open the page to your network, it turns on HTTPS (`TLS=self-signed`): the page makes its own certificate, so each browser warns once that it does not know it. Compare the fingerprint the installer shows (it is also in the log) before you go on. Without HTTPS, anybody who can listen in on your network sees your password and the keys of new devices. An installation from before 0.1.2 that is open to the network still speaks plain HTTP: add `TLS=self-signed` to `.env` and run `docker compose up -d` (without Docker: to `/etc/ikev2-easy.env`, then `systemctl restart ikev2-easy`).
- If you want it under a public name, put a reverse proxy with HTTPS in front, and turn on two-factor sign-in. The proxy has to send `X-Forwarded-Proto: https`, so that your sign-in is never sent unencrypted. Set `TRUSTED_PROXY` too, or everybody counts as one visitor and a stranger's wrong passwords lock you out as well.
- The container runs read-only, without Linux capabilities and without access to Docker.
- The page is what blocks a device on its expiry date. While the page is not running, nothing expires.
- Before a restore, the page keeps a copy of what was there in its data folder: `before-restore.backup`, locked like every backup.
- A link or QR code for a device works for 5 minutes, and closes 1 minute after it is first opened.

Found a weakness? See [SECURITY.md](SECURITY.md).

## Look after it

**Update the page.** The VPN is not restarted. Each push to GitHub publishes a new image at `ghcr.io/suntan6z/ikev2-easy:latest`.

On a NAS such as UGREEN, open the Docker app and update the project when it offers one. That pulls the new image.

From a terminal:

```bash
docker compose pull ikev2-easy
docker compose up -d --no-deps ikev2-easy
```

An installation from before this change still builds the page on the server. Switch it once: replace `compose.full.yml` or `compose.dashboard.yml` with the new file, then run the two commands above. After that, later updates can be the one click in the Docker app.

To build the page on the server instead of downloading it:

```bash
docker compose -f compose.full.yml -f compose.build.yml up -d --build --no-deps ikev2-easy
```

**Update the VPN** too. The installer notes the exact version of the VPN image, so it only changes when you run this. Devices disconnect for a moment:

```bash
./install.sh update-vpn
```

**Remove it.** This also deletes the keys, so every device loses access:

```bash
docker compose down --volumes
```

Without Docker, the page is the service `ikev2-easy`, in `/opt/ikev2-easy`, with its settings in `/etc/ikev2-easy.env` and its data in `/var/lib/ikev2-easy`.

### Settings

They are in `.env`. Run `docker compose up -d` after changing them.

| Setting | Meaning |
|---|---|
| `VPN_HOST` | The address devices connect to. Read only when the VPN is first made |
| `DNS1`, `DNS2` | DNS servers for devices. Read only when the VPN is first made |
| `HOME_NET` | What "home network only" devices can reach |
| `WEB_BIND`, `WEB_PORT` | Where the page answers |
| `TLS` | `self-signed` for HTTPS with a certificate the page makes itself; empty for plain HTTP. Plain HTTP to the same port is sent to HTTPS |
| `TLS_CERT`, `TLS_KEY` | Instead, your own certificate and key as PEM files, as the page sees them (in Docker, mount them first). Read when the page starts |
| `TRUSTED_PROXY` | The address of your reverse proxy as the page sees it, or a range. The page then takes the visitor's address from its `X-Forwarded-For`. Leave it empty without a proxy |
| `SETUP_CODE` | Needed to create the admin account, useless afterwards |
| `IKEV2_IMAGE` | The page image. Default: `ghcr.io/suntan6z/ikev2-easy:latest` |

## How it works

The VPN is [Libreswan](https://libreswan.org), set up by [hwdsl2's image](https://github.com/hwdsl2/docker-ipsec-vpn-server). The page is one Python file without dependencies. It shares the VPN's certificate store and control socket:

- A device is a certificate, signed by the VPN's own authority.
- Blocking puts the certificate on a revocation list that the running VPN reads at once.
- "Home network only" is a rule on the server, so the device cannot change it.

Its tests need only Python and `openssl`: `python3 -m unittest discover -s tests`.

## Not possible

- Consoles, most TVs and smart home devices cannot run an IKEv2 VPN. Put the VPN on their router instead.
- Windows decides by itself what goes through the VPN, so "home network only" is not offered there.
- One admin account. There are no separate users.

## Licence and credits

[AGPL-3.0-only](LICENSE). You may use, change and share it. If you run a changed version for others, you must offer them its source; the page does this by itself under **About**.

The page is modelled on [wg-easy](https://github.com/wg-easy/wg-easy), which does the same for WireGuard. All credits are in [NOTICE.md](NOTICE.md).

An independent project, not affiliated with wg-easy, WireGuard, hwdsl2, Libreswan, strongSwan, Apple, Google or Microsoft. Their names belong to their owners and are used only to say what this works with.
