# Security

Please report a weakness **privately**: on GitHub, open the **Security** tab of this repository and choose **Report a vulnerability**. Do not open a public issue for it.

Say which version you run (**About** on the page), what you did and what happened. Leave out your own keys, backups and addresses.

Only the newest version gets fixes. This is a volunteer project without any warranty.

## Fixed in 0.1.1

**Check this if you used 0.1.0 in Docker.** Its README suggested copying the VPN's keys to `./ipsec.d-copy`. If that was inside the `ikev2-easy` folder when the page was built, the copy became part of the page's source download, which needs no sign-in. Move the copy somewhere else, update, remove the old image, and treat the keys as known to others: set up the VPN and its devices again.

0.1.1 also checks backups more strictly before restoring them, limits sign-in attempts that arrive at the same moment, and closes connections that could be used to act in your name.
