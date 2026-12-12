---
title: Documentation Directory
description: Complete task-oriented topic directory for current openHop Repeater documentation.
sidebar:
  order: 20
---

The [Repeater Overview](/projects/openhop-repeater/) is the project entry point.
Use this directory to browse every guide without hunting through the YAML
reference. New to openHop? [Start here](/start-here/).

## Start here

- [What is openHop Repeater?](/projects/openhop-repeater/what-is-openhop-repeater/)
- [Choose an installation and radio connection](/projects/openhop-repeater/setup/)
- [Multiple modems and sector antennas](/projects/openhop-repeater/multi-radio/)

## Install and connect

- [openHop Repeater Setup](/projects/openhop-repeater/setup/)
- [Installation](/projects/openhop-repeater/installation/)
- [First Boot](/projects/openhop-repeater/first-boot/)
- [Hardware Setup](/projects/openhop-repeater/hardware-setup/)
- [openHop USB/TCP Setup](/projects/openhop-repeater/openhop-usb-and-tcp-setup/)
- [KISS Setup](/projects/openhop-repeater/kiss-setup/)
- [Docker Deployment](/projects/openhop-repeater/docker/)
- [Proxmox LXC Installation](/projects/openhop-repeater/proxmox-lxc/)

## Radios and forwarding

- [Multiple Radios and Sector Antennas](/projects/openhop-repeater/multi-radio/)
- [Network Planning](/projects/openhop-repeater/network-planning/)
- [Performance Tuning](/projects/openhop-repeater/performance-tuning/)
- [CAD Calibration](/projects/openhop-repeater/cad-calibration/)
- [Transport Keys](/projects/openhop-repeater/transport-keys/)
- [Traffic Policies](/projects/openhop-repeater/policies/)

## Operate and monitor

- [Web Dashboard](/projects/openhop-repeater/web-dashboard/)
- [Sensor Manager and Sensors](/projects/openhop-repeater/sensors/)
- [MQTT and LetsMesh Integration](/projects/openhop-repeater/letsmesh-integration/)
- [Identity Management](/projects/openhop-repeater/identity-management/)
- [Connect an Agent with MCP](/projects/openhop-repeater/mcp/)
- [MCP Activity History](/projects/openhop-repeater/mcp-activity/)
- <span id="plugins"></span>[Plugins](/projects/openhop-repeater/plugins/)
- [Backups, Updates and Recovery](/projects/openhop-repeater/backup-and-updates/)
- [Troubleshooting](/projects/openhop-repeater/troubleshooting/)

<span id="useful-pages"></span>

## Reference and development

- [Configuration Reference](/projects/openhop-repeater/config-file/)
- [API Reference](/projects/openhop-repeater/api-reference/)
- [MCP Tools and Radio Workflows](/projects/openhop-repeater/mcp-tools/)
- [MCP Configuration and Owner API](/projects/openhop-repeater/mcp-reference/)
- [Advanced Plugin Administration](/projects/openhop-repeater/plugin-administration/)
- [Plugin Development](/projects/openhop-repeater/plugin-development/)
- [Plugin Catalogue Policy](/projects/openhop-repeater/plugin-catalogue-policy/)
- [Development](/projects/openhop-repeater/development/)
- [Releases and Development History](/projects/openhop-repeater/changelog/)
- [Uninstallation](/projects/openhop-repeater/uninstallation/)

## Supported deployment styles

Use native SPI/GPIO, CH341 USB-SPI, serial KISS, openHop USB/TCP modems or a
no-radio diagnostic installation. Docker, Proxmox, Home Assistant and Unraid
have separate host-access and persistence requirements. A nonempty `radios`
list takes precedence over the legacy single-radio selection.

## Current feature areas

The guides cover per-radio analytics, room-server and companion identities,
policies, regions/keys, MQTT/observer publishing, GPS, Sensor Manager, external
application plugins and recovery. Multi-radio does not imply all-sector
broadcasting; read the forwarding-mode table before planning a three-radio site.

The MCP guides describe an optional native Repeater capability, delivered through
the normal release flow. Enable it only for trusted local use. The
[reviewed source matrix](/documentation-status/#native-mcp-source-review) records
implementation provenance rather than a separate installation channel.

## External resources

- [openHop Repeater](https://github.com/openhop-dev/openhop_repeater)
- [openHop Modem](https://github.com/openhop-dev/openhop_modem)
- [Modem flasher](https://flasher.openhop.dev/)
- [openHop Core](https://github.com/openhop-dev/openhop_core)
- [Source baseline and maintenance](/documentation-status/)
