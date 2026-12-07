---
title: Installation and First Start
description: Install openHop Repeater from Unraid Community Applications and preserve its configuration and state.
sidebar:
  order: 2
---

## Install from Community Applications

Open the official [openHop-Repeater Community Applications listing](https://ca.unraid.net/apps/openhop-repeater-1gfdqts1upcz84),
then install it from the Unraid Apps interface:

1. Open **Apps** in the Unraid WebGUI.
2. Search for **openHop Repeater**.
3. Select Main for normal use or Dev when intentionally testing development builds.
4. Confirm the persistent paths and port mappings.
5. Apply the template and allow Unraid to create the container.

If the listing is not yet available in your CA feed, use the template repository's
current installation guidance rather than copying an unverified third-party XML.

## Check the template fields

| Setting | Default |
| --- | --- |
| Network | Bridge |
| Privileged | Disabled |
| Config | `/mnt/user/appdata/openhop-repeater/config` |
| Runtime data | `/mnt/user/appdata/openhop-repeater/data` |
| Web UI/API | Host 8000 → container 8000 |
| Companions | Host 5001–5003 → matching container ports |

The official template overrides the runtime user to root because Unraid creates new
bind-mount directories as root. It retains the image's Repeater Python site-packages
through `PYTHONPATH`. Do not remove that template contract casually.

## First start

1. Confirm ports 8000 and 5001–5003 are free, or change only the host-side values.
2. Start the container once.
3. Use Unraid's container **WebUI** shortcut, or open
   `http://<unraid-ip>:<published-web-port>/` (default `8000`) and follow the
   first-run browser flow. Alternatively, stop the container and edit
   `/mnt/user/appdata/openhop-repeater/config/config.yaml`.
4. Replace the seeded example admin and guest passwords immediately.
5. Select the radio backend and verify regional frequency, power, modulation,
   antenna, and device/TCP settings before enabling transmission.
6. If companion identities are enabled, make their listeners use container ports
   5001, 5002, and 5003.

The entrypoint creates `config.yaml` on first start and conservatively merges new
defaults during later image updates while preserving configured values. Unlike
the HA add-on's bootstrap helper, this upstream Docker entrypoint copies the
example credentials: do **not** assume passwords were uniquely generated. Keep
all login values private and change the seeded passwords before exposure.

## TCP modem

A TCP modem needs no Docker device mapping. Configure `radio_type: modem_tcp` and
the modem's reachable LAN address/port in the Repeater setup flow. Confirm Unraid's
container network can reach that address. The modem TCP radio port (commonly
`5055`) is an **outgoing destination**, not one of this template's published
ports. A modem HTTP statistics service is separate and does not replace the radio
transport. For two or more radios see [Multi-radio](/projects/openhop-repeater/multi-radio/).

## USB or KISS modem

Add the serial interface as a Docker **Device**, not a normal Path. Prefer a stable
`/dev/serial/by-id/...` path. See [USB Device Setup](/projects/openhop-unraid/usb-device-setup/).

## Updates and channel changes

Use Unraid's normal container update flow. Persistent config/data mappings survive
container replacement. Back them up first when the update includes schema or
identity-related changes.

To change between Main and Dev, edit the container and select the other image tag.
The openHop web UI cannot switch Docker image channels. Back up the complete
config and data appdata directories with the container stopped, plus any custom
external paths. A Repeater config export is not a complete identity/database/
plugin restore; downgrades are not guaranteed to read newer stored state.

## Application plugins on plugin-capable images

The Unraid template keeps the official image's entrypoint; it does not launch a
separate copy of Repeater or replace startup with `python -m repeater.main`.
Current Repeater **main** already uses a container supervisor to start Repeater
and its application-plugin manager together. Older installed images may predate
that subsystem: select and update the image deliberately. Mutable Main/Dev tags
do not prove identical features or the revision currently installed.

Keep both persistent mounts. With the normal `storage.storage_dir`, plugins live
at `/var/lib/openhop_repeater/plugins`, inside the mapped appdata `data` directory.
That includes installed releases, plugin state, data, and logs. Back up the whole
directory before changing image channels; do not assume a downgrade can consume
state written by a newer plugin or Repeater. A custom `plugins.root` must also
point into persistent storage.

No new published port or privileged mode is needed for plugin-manager IPC: it
uses a local Unix socket. `plugins.enabled: false`, or the container environment
variable `OPENHOP_PLUGIN_MANAGER=0`, disables manager startup on current main.
Install only trusted plugins: this template runs the container as root with
access to its mounts and any explicitly mapped devices.

If the UI works but the manager is unavailable, check for `Starting plugin manager`
and manager restart errors in container logs, a disabled-manager setting, or a
custom startup override. HTTP success by itself is not plugin readiness.

Sources: [Unraid template](https://github.com/openhop-dev/OpenHop-Unraid-App/blob/d5d46dab94ca5dbb280d3f15c17f55d873956be9/templates/openhop-repeater.xml),
[Repeater main entrypoint](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/docker-entrypoint.sh),
and [container supervisor](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/plugins/container_supervisor.py).

## Troubleshooting

```bash
docker logs --tail 100 openHop-Repeater
docker inspect openHop-Repeater
```

Common first-start failures are host-port conflicts, unwritable appdata directories,
missing USB Device mappings, or a TCP modem address unreachable from the container.
Inspect logs locally: `docker inspect` and logs can contain environment values,
paths, addresses, or other private data; redact them before sharing. If the web
host port was changed, use that port in Home Assistant's **HTTP API port** field,
not the modem TCP or companion listener port.
