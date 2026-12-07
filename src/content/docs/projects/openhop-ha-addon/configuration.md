---
title: Configuration
description: Where the add-on stores config.yaml and how it maps to the upstream openHop Repeater schema.
sidebar:
  order: 3
---

The add-on uses a real repeater config file at:

```text
/config/config.yaml
```

Inside the container, `/config` is the add-on's private config mount. On the host, that data lives under the add-on's `addon_config` directory rather than Home Assistant's main `/config` folder.

Current location notes shipped by the add-ons:

- dev channel: `addon_config/*_openhop_repeater_dev/config.yaml`
- main channel: `addon_config/*_openhop_repeater_main/config.yaml`

The wildcard prefix is assigned by Home Assistant. Use the config-location note
shown in the installed add-on rather than guessing the full host path.

## First-start behavior

On first start, the add-on bootstrap helper creates:

- `/config/config.yaml`
- `/config/identity.key` when openHop Repeater generates a node identity
- `/var/lib/openhop_repeater` for runtime state

The Docker wrapper copies the full template from the exact upstream image at
build time, not the wrapper repository's possibly older example YAML. The helper
creates config files with mode `0600`; startup uses `umask 077`.

The helper atomically replaces the template's shared admin password, guest
password, and JWT secret with unique generated values. On later image updates it
merges missing template defaults while preserving configured values, custom
settings, passwords, and secrets. Invalid YAML stops startup instead of being
silently replaced.

Inside the container, `/etc/openhop_repeater` is a symlink to `/config`, so the
upstream runtime still opens `/etc/openhop_repeater/config.yaml`. If the Repeater
updates the config through its supported manager/API, those changes persist.

The Dev and Main add-ons have distinct private mounts. Configuration and identity
do not migrate automatically between their slugs.

## Minimum fields to review

At minimum, review:

- `repeater.node_name`
- `repeater.security.admin_password`
- `repeater.security.guest_password`
- `radio_type` for a single radio, or the `radios:` list for multiple radios
- `radio.frequency`

If you are using direct SX1262 hardware, also review the `sx1262` block. If you are using modem-style transports, review `kiss`, `modem_usb`, or `modem_tcp` instead.

## Multi-radio configuration

Current official Main **and** Dev wrappers accept an existing `radios:` list with
at least two entries, each with `id` and `radio_type`, without requiring the
legacy top-level `radio_type`. Bootstrap preserves that form and does not inject
a dummy single-radio type from the template. This startup shape check is not a
substitute for Repeater's deeper configuration validation.

Use the [Multi-radio guide](/projects/openhop-repeater/multi-radio/) for topology,
per-radio transport blocks, stable IDs, and routing. Map every required hardware
device and avoid conflicting serial/SPI resources. The add-on has no separate
multi-radio options form.

## Supported upstream backends

The add-on follows the upstream repeater schema, including:

- `sx1262`
- `sx1262_ch341`
- `kiss`
- `modem_usb`
- `modem_tcp`
- `null`

For the full schema, use the main [openHop Repeater Configuration Reference](/projects/openhop-repeater/config-file/).

## Example: openHop TCP inside the add-on

```yaml
radio_type: modem_tcp

modem_tcp:
  host: "REPLACE_WITH_MODEM_HOST"
  port: 5055
  token: ""
  connect_timeout: 5.0
  lbt_enabled: true
  lbt_max_attempts: 5
```

This is a partial **single-radio** example: use the modem's actual configured
TCP port and token. `5055` is the modem radio transport, not Repeater's HTTP API
port `8000` or a modem's separate HTTP statistics service. Configuring a sensor
HTTP URL does not establish the radio TCP connection.

The add-on options/schema contain only `config_location_note`; that field is
informational and does not configure the radio. Do not paste the runtime YAML
into Home Assistant's add-on options editor.

The add-on does not invent a second config model. It passes the normal Repeater
schema through. The setup route is only for initial onboarding; after that use
**System → Configuration → Radio → Radio Hardware** or edit the file and restart.
Initial onboarding is available at:

```text
http://<home-assistant-host>:8000/setup
```

Protect the private add-on config: it may contain identity keys, passwords, JWT
secrets, MQTT credentials, and modem tokens.

Source: [main bootstrap helper](https://github.com/openhop-dev/openHop-HA-Add-on/blob/42de78d59af0e0066333378e2f0d0609ec55d914/openhop_repeater_main/rootfs/usr/local/lib/openhop-addon/config_bootstrap.py),
[manifest/schema](https://github.com/openhop-dev/openHop-HA-Add-on/blob/42de78d59af0e0066333378e2f0d0609ec55d914/openhop_repeater_main/config.yaml),
and [Repeater radio loader](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/config.py).

## Related pages

- [Host Access and Storage](/projects/openhop-ha-addon/host-access/)
- [openHop Repeater Configuration Reference](/projects/openhop-repeater/config-file/)
- [openHop USB/TCP Setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/)
