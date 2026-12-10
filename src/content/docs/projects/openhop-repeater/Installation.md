---
title: Installation
description: Current install paths for openHop Repeater.
sidebar:
  order: 4
---

The current `openhop_repeater` repo supports several install shapes:

- Standard Linux host with native SPI and GPIO
- CH341 USB-SPI hosts
- Proxmox LXC deployments using CH341 passthrough
- KISS modem deployments using a serial TNC
- `modem_usb` modem deployments over USB serial
- `modem_tcp` modem deployments over Wi-Fi or Ethernet
- no-radio `null` mode for dashboard, API, or companion-only services

The main configuration file is `/etc/openhop_repeater/config.yaml`. The native
management script targets Debian/Ubuntu-style Linux with APT and systemd. The
Python package requires Python 3.10 or newer; the container uses Python 3.12.

## Standard install

Use the stable `main` branch for normal installations:

```bash
git clone --branch main --single-branch https://github.com/openhop-dev/openhop_repeater.git
cd openhop_repeater
sudo bash ./manage.sh install
```

These instructions describe current public `main`. Choose `--branch dev` only
when deliberately testing unreleased changes; keep that channel choice explicit.

That flow installs the services, creates the config directory, and starts Repeater.
Complete onboarding in the browser at `http://<repeater-ip>:8000/setup`; it does
not automatically launch the old terminal radio helper. The fresh canonical
config uses `radio_type: null`, although existing or installer-preseeded configs
may select hardware already.

## What the installer sets up

- service user and permissions
- `/opt/openhop_repeater` with a dedicated Python virtual environment
- `/etc/openhop_repeater`
- `/var/lib/openhop_repeater`
- `/var/log/openhop_repeater`
- browser-based radio and hardware onboarding after startup
- `openhop-repeater.service`
- `openhop-plugin-manager.service` for optional external applications

The plugin manager is enabled by default when the `plugins` block is absent.
Set `plugins.enabled: false` to opt out and restart the manager; systemd then
intentionally skips its startup. Repeater itself does not depend on the manager.
Plugins run as the `repeater` user in separate processes/virtual environments,
not a security sandbox. Install only trusted plugins and dependencies.

The management script also supports `status`, `logs`, `start`, `stop`, `restart`,
`config`, `reset`, and `uninstall`. Run it without an action for its interactive
menu. `upgrade` and service actions are silent by default; append `--interactive`
for dialogs. `config` opens browser-setup guidance, not a second YAML wizard.
**Reset and uninstall are destructive operations**, not troubleshooting shortcuts.

## Re-running radio setup

To revisit hardware or modem selection later:

```bash
sudo bash setup-radio-config.sh /etc/openhop_repeater
sudo systemctl restart openhop-repeater
```

The terminal helper supports:

- SX1262 hardware presets, including the CH341 preset that sets `sx1262_ch341`
- `kiss` modem mode
- hardware presets from `radio-settings.json`

Prefer the browser for reconfiguration. The legacy terminal helper performs
text substitutions rather than structured YAML edits: back up first and check
unrelated `port`/`baud_rate` values afterward, especially with KISS, GPS, or a
custom HTTP port. It does not configure openHop USB/TCP or a multi-radio stack.

Use `http://<repeater-ip>:8000/setup` only during first-run onboarding. After
onboarding, use **System → Configuration → Radio → Radio Hardware** or update the
relevant config block directly, then restart Repeater.

## KISS modem installs

For serial TNC deployments:

1. Install the repeater normally.
2. Set `radio_type: kiss`.
3. Configure the `kiss.port` and `kiss.baud_rate` values.
4. Make sure the service user can open the serial device.

Start with [KISS Setup](/projects/openhop-repeater/kiss-setup/).

## openHop USB modem installs

Use this when the radio side is a board running openHop Modem firmware and the modem is attached to the repeater host over USB serial.

1. Install the repeater normally.
2. During first-run onboarding use `/setup`; later use the authenticated Radio
   Hardware page or edit `/etc/openhop_repeater/config.yaml`.
3. Set `radio_type: modem_usb` and confirm the serial device, usually
   `/dev/ttyACM0`.
4. Restart the service and watch logs.

The commented canonical config example uses:

- `modem_usb.port: /dev/ttyACM0`
- `modem_usb.baudrate: 921600`
- `modem_usb.lbt_enabled: true`
- `modem_usb.lbt_max_attempts: 5`

Use [openHop USB/TCP Setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/) for the full flow.

## openHop TCP modem installs

Use this when the radio side is a board running openHop Modem firmware and exposing a TCP server over LAN, Wi-Fi, or Ethernet.

1. Install the repeater normally.
2. During first-run onboarding use `/setup`; later use the authenticated Radio
   Hardware page or edit `/etc/openhop_repeater/config.yaml`.
3. Set `radio_type: modem_tcp` and replace the example host with the modem LAN
   address or its actual board-specific mDNS name.
4. Restart the service and confirm the repeater connects.

Use these values as a starting point:

- `modem_tcp.host: REPLACE_WITH_MODEM_HOST`
- `modem_tcp.port: 5055`
- `modem_tcp.token: ""`
- `modem_tcp.connect_timeout: 5.0`
- `modem_tcp.lbt_enabled: true`
- `modem_tcp.lbt_max_attempts: 5`

Use [openHop USB/TCP Setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/) for the config details.

## Proxmox LXC installation

The current installer creates a privileged Debian 13 LXC for CH341 radios
or openHop Modems connected over TCP or USB. It supports architecture-matched
templates, selectable CTID/storage/network/VLAN settings, an optional CH341 host
udev rule, an optional openHop Console install, and an in-container `update`
command.

Run it on the Proxmox host, not inside an LXC:

```bash
OPENHOP_BRANCH=main bash -c "$(curl -fsSL https://raw.githubusercontent.com/openhop-dev/openhop_repeater/main/scripts/proxmox-install.sh)"
```

The script otherwise defaults to cloning `dev` even when fetched from `main`;
confirm `main` at its Git branch prompt and final summary.

Review the privileged-container, USB-passthrough, console auto-login, radio
backend, and update behavior in the complete
[Proxmox LXC Installation](/projects/openhop-repeater/proxmox-lxc/) guide before
running it.

## First checks after install

```bash
sudo systemctl status openhop-repeater
sudo journalctl -u openhop-repeater -f
```

Dashboard URL:

```text
http://<repeater-ip>:8000
```

For containers, persistent volumes, and device mapping, use
[Docker Deployment](/projects/openhop-repeater/docker/).

## Null mode

`radio_type: null` or `radio_type: none` starts the daemon without RF hardware. This is useful when you only need the dashboard, API, room servers, or companion TCP endpoints on a host.

## Useful config paths

- Main config: `/etc/openhop_repeater/config.yaml`
- Runtime state: `/var/lib/openhop_repeater`
- Installed application and virtual environment: `/opt/openhop_repeater`
- Logs via journald: `journalctl -u openhop-repeater`

## Upgrading a native installation

Back up config, identities, runtime data, and any custom plugin root before an
upgrade. Stop plugin workloads as needed for a consistent backup. From a clean
checkout, update the intended branch explicitly before invoking its management
script; the current `manage.sh` uses local source and does not pull it for you:

```bash
cd openhop_repeater
git status --short --branch
git fetch origin
git switch main
git pull --ff-only origin main
sudo bash ./manage.sh upgrade
```

Use `dev` instead only when intentionally following that channel. Resolve local
changes or divergent history rather than resetting them. Native upgrades preserve
configuration and restart services, but the script's best-effort config backup
does not replace a durable data/identity backup.

**Existing native hosts must run the updated `manage.sh upgrade` once as an
administrator.** A wheel-only update or the old dashboard updater does not replace
the root-owned `/usr/local/bin/pymc-do-upgrade` helper. Once refreshed, subsequent
dashboard upgrades can install the plugin-manager unit from the selected package.
The helper rejects untrusted/writable execution trees; do not make the application
venv service-writable or run the plugin manager as root to bypass that check.

Afterward, verify the dashboard responds, radio initialization succeeds, and both
services are healthy (or the manager is intentionally disabled):

```bash
sudo systemctl status openhop-repeater openhop-plugin-manager
sudo journalctl -u openhop-repeater -u openhop-plugin-manager -n 100 --no-pager
```

The development branch depends on moving `openhop_core` `dev` source; stable
Repeater 1.1.5 pins Core 1.1.4 from PyPI. Record both versions and, for development
installs, the resolved Core revision for support. A backend-only wheel update with
dependencies skipped is not equivalent to the managed upgrade.

## Upgrading an older pyMC installation

The current management script detects legacy `/opt/pymc_repeater`,
`/etc/pymc_repeater`, `/var/lib/pymc_repeater`, and `/var/log/pymc_repeater`
paths. During install or upgrade it migrates their contents to the openHop paths,
archives conflicting legacy directories, disables the old `pymc-repeater`
service, and uses the `openhop-repeater` service going forward.

Follow the native upgrade and backup procedure above, using a current checkout
outside the legacy installation directories rather than moving paths by hand.

The managed installer uses the host's `python3-pip` package to bootstrap a
dedicated virtual environment and installs build-version tooling inside that
environment. It does not require `pip --break-system-packages`.

## Docker Compose

The published container uses named volumes for config and data by default:

```bash
cp .env.example .env
docker compose up -d
```

Review `.env`, group IDs, device mappings, and host hardware access first. Do not
bind-mount a missing `./config.yaml` file: Docker may create a directory at that
path and prevent startup. Container upgrades are performed by pulling a newer
image and recreating the container, not through the dashboard updater.

## Optional MCP (feature branch)

**Optional MCP feature branch:** the reviewed native `hardware` extra includes
MCP prerequisites, including the extra requested by older native dashboard
updaters; custom SDK-free installs need the `mcp` extra. This is dependency
delivery support, not a claim that ordinary `main`/`dev` installs contain the
feature. See [MCP packaging and development](/projects/openhop-repeater/mcp-reference/#packaging-and-development)
and [local-only opt-in setup](/projects/openhop-repeater/mcp/) before selecting a
feature build. Dependency installation alone never enables the listener.

## Related pages

- [Uninstallation](/projects/openhop-repeater/uninstallation/)
- [Hardware Setup](/projects/openhop-repeater/hardware-setup/)
- [openHop USB/TCP Setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/)
- [KISS Setup](/projects/openhop-repeater/kiss-setup/)
- [Configuration Reference](/projects/openhop-repeater/config-file/)
- [Troubleshooting](/projects/openhop-repeater/troubleshooting/)
