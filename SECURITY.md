# Security

Please report a weakness **privately**: on GitHub, open the **Security** tab of this repository and choose **Report a vulnerability**. Do not open a public issue for it.

Say which version you run (**About** on the page), what you did and what happened. Leave out your own keys, backups and addresses.

Only the newest version gets fixes. This is a volunteer project without any warranty.

## Fixed in 0.1.2

**Check this if your page is open to your network** (`WEB_BIND=0.0.0.0`). Until now it spoke plain HTTP there, so somebody listening in on your network could see your password and the keys of new devices. Turn on HTTPS: add `TLS=self-signed` to `.env` and run `docker compose up -d` (without Docker: add it to `/etc/ikev2-easy.env` and run `systemctl restart ikev2-easy`). If you think somebody may have listened in, change your password and replace the devices you added over the network. A new installation asks before it opens the page to the network, and then uses HTTPS.

0.1.2 also stops anybody from making the server hash passwords through the setup form after the admin account exists, refuses backups that would add a second VPN connection or a weaker way to sign in, asks for a code from your authenticator app to turn off two-factor sign-in, and closes connections that send a request too slowly.

## Fixed in 0.1.1

**Check this if you used 0.1.0 in Docker.** Its README suggested copying the VPN's keys to `./ipsec.d-copy`. If that was inside the `ikev2-easy` folder when the page was built, the copy became part of the page's source download, which needs no sign-in. Move the copy somewhere else, update, remove the old image, and treat the keys as known to others: set up the VPN and its devices again.

0.1.1 also checks backups more strictly before restoring them, limits sign-in attempts that arrive at the same moment, and closes connections that could be used to act in your name.
