---
title: Start Here
description: Choose the right openHop project, installation method and radio connection, then follow a complete setup path.
sidebar:
  order: 1
---

**Running a mesh node? Start with openHop Repeater.** It runs the MeshCore node
on your host. openHop Modem is the firmware on a supported radio board; openHop
Core is the Python library underneath, mainly for application developers.

## Choose what you need

| I want to… | Start here |
| --- | --- |
| Run a Repeater on Linux | [Repeater setup](/projects/openhop-repeater/setup/) |
| Run it in Docker | [Docker deployment](/projects/openhop-repeater/docker/) |
| Create a Repeater LXC on Proxmox | [Proxmox installation](/projects/openhop-repeater/proxmox-lxc/) |
| Run Repeater inside Home Assistant | [HA app/add-on installation](/projects/openhop-ha-addon/installation/) |
| Run it on Unraid | [Unraid installation](/projects/openhop-unraid/installation/) |
| Connect Home Assistant to an existing Repeater | [HA integration](/projects/openhop-ha-integration/installation/) |
| Let a local agent read packet history for mesh diagnostics | [Optional MCP setup — feature branch](/projects/openhop-repeater/mcp/) |
| Flash or set up a radio board | [openHop Modem](/projects/openhop-modem/) |
| Connect two or more modems or sector antennas to one node | [Multiple radios and sector antennas](/projects/openhop-repeater/multi-radio/) |
| Build a Python application | [Core quick start](/projects/openhop-core/quick-start/) |
| Fix a node that is not working | [Repeater troubleshooting](/projects/openhop-repeater/troubleshooting/) |

The **HA integration** controls and monitors a Repeater over its API. It does
not install or run the Repeater. The **HA app/add-on** runs the Repeater;
you can use both, but they have different setup and recovery steps.

## Choose how the host reaches the radio

| Connection | Repeater backend | Guide |
| --- | --- | --- |
| Linux SPI and GPIO, such as a supported Pi HAT | `sx1262` | [Hardware Setup](/projects/openhop-repeater/hardware-setup/) |
| CH341 USB-to-SPI adapter and SX1262 | `sx1262_ch341` | [CH341 setup](/projects/openhop-repeater/hardware-setup/#ch341-usb-spi-hosts) |
| Supported openHop Modem connected by USB serial | `modem_usb` | [USB/TCP setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/) |
| Supported openHop Modem on Wi-Fi or Ethernet | `modem_tcp` | [USB/TCP setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/) |
| A serial KISS-compatible modem/TNC | `kiss` | [KISS setup](/projects/openhop-repeater/kiss-setup/) |
| No physical RF device | `null` / `none` | [First boot](/projects/openhop-repeater/first-boot/) |

USB alone does not identify the protocol. A CH341 SPI adapter, an openHop
USB modem and a serial KISS device use different backends. For openHop Modem,
flash and provision the board **before** connecting it to Repeater. A modem
connection should be owned by one controller, not several competing programs.

## Follow one complete setup path

1. Choose your host's installation guide above. Use the stable `main` channel
   unless you deliberately need development code. These docs identify their
   [reviewed source baseline](/documentation-status/); features in an unmerged
   experiment are not automatically part of the released product.
2. Prepare the exact radio board, firmware and host access it needs. Keep a
   suitable antenna connected before transmitting. Match the local network's
   RF settings and legal power, not an example from another region.
3. Open the Repeater dashboard, normally `http://<repeater-ip>:8000`, and complete
   [first-run onboarding](/projects/openhop-repeater/first-boot/), including the
   owner password and hardware choice. Container/platform port mappings can
   change the address you open.
4. Verify the connection and receive path before enabling forwarding or sending
   an advert. For silent commissioning choose `no_tx`: `monitor` disables
   repeating but can still allow locally originated transmissions.
5. Add [multiple radios](/projects/openhop-repeater/multi-radio/) only after the
   individual connections work. Save and restart when the hardware editor
   requires it; a saved draft is not a running radio stack.
6. Set up the optional services you need: [sensors](/projects/openhop-repeater/sensors/),
   [MQTT/observer publishing](/projects/openhop-repeater/letsmesh-integration/),
   [rooms and companions](/projects/openhop-repeater/identity-management/),
   [traffic policies](/projects/openhop-repeater/policies/) or
   [plugins](/projects/openhop-repeater/plugins/).
7. Make a protected [backup and recovery plan](/projects/openhop-repeater/backup-and-updates/)
   before relying on the node unattended.

## Find your way around

- **Install and connect** covers the host and its radio transport.
- **Radios and forwarding** covers multi-radio, RF planning, airtime and policies.
- **Operate and monitor** covers the dashboard, identities, telemetry and backups.
- **Reference and development** holds YAML, API and plugin-development detail.

Use the site search for a task or label such as “multiple modems,” “sector
antennas,” “Sensor Manager” or “Backup.” For the complete Repeater topic list,
open its [Documentation Directory](/projects/openhop-repeater/home/).
