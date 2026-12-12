---
title: openHop Repeater Overview
description: Install, connect, configure and operate an openHop Repeater, including multiple radios, sector antennas, policies, telemetry and recovery.
sidebar:
  order: 1
---

openHop Repeater is an always-on MeshCore node running on your host. It manages
packet forwarding, identities and services while reaching its radio through
SPI, CH341, KISS, openHop USB or openHop TCP. New to the ecosystem? [Start here](/start-here/).

## Choose your task

| Task | Guide |
| --- | --- |
| Understand the product and hardware choices | [What is openHop Repeater?](/projects/openhop-repeater/what-is-openhop-repeater/) |
| Install and bring up your first node | [Setup](/projects/openhop-repeater/setup/) → [First boot](/projects/openhop-repeater/first-boot/) |
| Connect two or more modems, sector antennas or a local/backhaul pair | [Multiple Radios and Sector Antennas](/projects/openhop-repeater/multi-radio/) |
| Run it in a container or appliance | [Docker](/projects/openhop-repeater/docker/), [Proxmox](/projects/openhop-repeater/proxmox-lxc/), [Home Assistant](/projects/openhop-ha-addon/) or [Unraid](/projects/openhop-unraid/) |
| See packets, radio health and system state | [Web dashboard](/projects/openhop-repeater/web-dashboard/) |
| Add sensors, modem diagnostics or GPS | [Sensor Manager](/projects/openhop-repeater/sensors/) and [USB/TCP setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/) |
| Publish to an observer/MQTT service | [MQTT and LetsMesh](/projects/openhop-repeater/letsmesh-integration/) |
| Allow, drop or log matching traffic | [Traffic policies](/projects/openhop-repeater/policies/) |
| Host rooms or companion endpoints | [Identity management](/projects/openhop-repeater/identity-management/) |
| Connect an agent with built-in MCP | [MCP setup and scoped tokens](/projects/openhop-repeater/mcp/), [tools/radio workflows](/projects/openhop-repeater/mcp-tools/) and [activity history](/projects/openhop-repeater/mcp-activity/) |
| Update, back up or recover the node | [Backups, updates and recovery](/projects/openhop-repeater/backup-and-updates/) |
| Diagnose a problem | [Troubleshooting](/projects/openhop-repeater/troubleshooting/) |

## What this section covers

The sidebar separates **Install and connect**, **Radios and forwarding**,
**Operate and monitor**, and **Reference and development**. The
[Documentation Directory](/projects/openhop-repeater/home/) lists every topic.
The [Configuration Reference](/projects/openhop-repeater/config-file/) and
[API Reference](/projects/openhop-repeater/api-reference/) are advanced references,
not prerequisites for normal dashboard setup.

## Extend your Repeater

The optional [native MCP interface](/projects/openhop-repeater/mcp/) runs inside
Repeater, not as an external plugin. Its purpose is to let an agent read packet
history easily for mesh troubleshooting and diagnostics. It is strictly opt-in
and local-only: the current implementation is not secure enough for public
internet exposure. Its guides cover named
Read-only/Read/write tokens, bounded monitoring, explicit controls and owner-visible
activity. MCP follows the normal Repeater release and update path, not a separate
branch or plugin installation.

Use [Plugins](/projects/openhop-repeater/plugins/) to install and manage external
applications from the dashboard. Plugins run separately and keep their own
dependencies and persistent data. They are trusted applications, not sandboxed
extensions, and are separate from built-in sensor modules.

Building an integration? [Plugin Development](/projects/openhop-repeater/plugin-development/)
covers packaging, manifests, runtime configuration and application UI assets.
For public listings, check the [Plugin Catalogue Policy](/projects/openhop-repeater/plugin-catalogue-policy/)
before preparing a release.

## Useful links

- [Repeater source repository](https://github.com/openhop-dev/openhop_repeater)
- [Reviewed source baseline and documentation maintenance](/documentation-status/)
- [Releases and development history](/projects/openhop-repeater/changelog/)

## Next step

Follow [Setup](/projects/openhop-repeater/setup/) for a new node, or jump to
[Multiple Radios and Sector Antennas](/projects/openhop-repeater/multi-radio/)
for an existing installation. For deliberate removal and data-retention choices,
use [Uninstallation](/projects/openhop-repeater/uninstallation/).
