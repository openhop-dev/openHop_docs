---
title: openHop Repeater Setup
description: Install and run openHop Repeater on supported hosts.
sidebar:
  order: 3
---

## Before you begin

- Decide whether the host will use `sx1262`, `sx1262_ch341`, `kiss`, `modem_usb`, `modem_tcp`, or `null`.
- Confirm hardware or serial device access.
- Confirm network reachability if the modem lives on Wi-Fi or Ethernet.
- For openHop Modem deployments, flash and provision the modem first. See [openHop Modem](/projects/openhop-modem/).
- For the native managed install, use an APT/systemd host with Python 3.10+ and Git.

## Choose an installation

The commands below are for the native managed Linux install. Use the platform
guide instead for [Docker](/projects/openhop-repeater/docker/),
[Proxmox LXC](/projects/openhop-repeater/proxmox-lxc/),
[Home Assistant](/projects/openhop-ha-addon/) or [Unraid](/projects/openhop-unraid/).
Need help choosing a host or radio? [Start here](/start-here/).

## Install from source

```bash
git clone --branch main --single-branch https://github.com/openhop-dev/openhop_repeater.git
cd openhop_repeater
sudo bash ./manage.sh install
```

Use `main` for the stable channel. Choose `dev` deliberately for development
code; see the [reviewed source baseline](/documentation-status/).
The installer starts Repeater and its optional plugin manager, then directs you
to browser onboarding. See [Installation](/projects/openhop-repeater/installation/)
for upgrade/helper provisioning and backup requirements.

## Reconfigure radio mode later

`/setup` is a first-run-only onboarding route. After setup is complete it
redirects to `/login`. To change the backend later, sign in and open
**System → Configuration → Radio → Radio Hardware**, save the change, and restart
Repeater.

The legacy terminal helper offers SX1262 hardware presets (including CH341) and KISS:

```bash
sudo bash setup-radio-config.sh /etc/openhop_repeater
sudo systemctl restart openhop-repeater
```

Configure `modem_usb`, `modem_tcp`, and `null` through the authenticated Radio
Hardware page or the config file instead. Back up before using the terminal
helper and check unrelated port settings afterward; its edits are text-based.

## Dashboard

After startup:

`http://<repeater-ip>:8000`

## Add another modem

After the individual radio connections work, use **Radio Hardware → Enable
multi-radio**. Follow [Multiple Radios and Sector Antennas](/projects/openhop-repeater/multi-radio/)
for forwarding choices, fan-out restrictions and per-radio verification.

## Next pages

For optional agent-assisted packet-history diagnostics, see [MCP setup](/projects/openhop-repeater/mcp/).
It requires an explicitly chosen MCP feature-branch build, manual YAML opt-in and
restart; it is not part of the stable setup above or a wizard enable switch.
MCP is local-only and must not be exposed to the public internet.

- [Installation](/projects/openhop-repeater/installation/)
- [Hardware Setup](/projects/openhop-repeater/hardware-setup/)
- [openHop Modem](/projects/openhop-modem/)
- [openHop USB/TCP Setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/)
- [KISS Setup](/projects/openhop-repeater/kiss-setup/)
- [Configuration Reference](/projects/openhop-repeater/config-file/)
