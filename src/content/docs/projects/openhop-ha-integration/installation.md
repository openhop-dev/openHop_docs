---
title: Installation
description: Install the openHop Repeater Home Assistant integration with HACS or manually.
sidebar:
  order: 2
---

## Add to Home Assistant

[Add this repository to Home Assistant](https://my.home-assistant.io/redirect/hacs_repository/?owner=openhop-dev&repository=openHop-HA-Integration&category=Integration),
then confirm **Add** and **Install** when prompted. The link does not silently
install code.

## Marketplace — Home Assistant 2026.11 and newer

1. Open **Settings → Marketplace** and accept the community-content notice if shown.
2. Choose **Add from link**, enter `https://github.com/openhop-dev/openHop-HA-Integration`,
   then select **Add** and **Integration** if asked for a content type.
3. Connect GitHub if prompted; custom repositories require that connection.
4. Open **openHop Repeater** and choose **Install**.
5. On a fresh installation, continue with the setup flow if it opens directly.
   Follow any Home Assistant restart repair before continuing.

Existing HACS installations are preserved; do not delete/recreate entries to
move to Marketplace. Updates to already-loaded Python integration code still
require a **Home Assistant Core restart**. Reloading an entry does not load new
Python code. Marketplace updates this component; Repeater update controls target
the remote backend instead.

## HACS

Use this path on Home Assistant versions before 2026.11:

1. Open `HACS` in Home Assistant.
2. Go to `Integrations`.
3. Open the top-right menu and choose `Custom repositories`.
4. Add:

   ```text
   https://github.com/openhop-dev/openHop-HA-Integration
   ```

5. Choose `Integration`.
6. Install `openHop Repeater`.
7. Restart Home Assistant.

## Manual installation

1. Download the latest release from the
   [integration repository](https://github.com/openhop-dev/openHop-HA-Integration/releases/latest).
2. Copy `custom_components/pymc_repeater` into your Home Assistant config directory:

   ```text
   /config/custom_components/pymc_repeater
   ```

3. Restart Home Assistant.

## Requirements

- Home Assistant 2024.1 or newer
- a running `openhop_repeater` instance with first-run setup completed
- network reachability from Home Assistant to the repeater host and port
- the repeater admin password for the initial setup flow

The integration connects to the Repeater over plain `http://`. Keep that path
on a trusted LAN, VPN, or equivalent protected network; do not expose the
Repeater API directly to the public Internet.

Keep the compatibility folder and action domain **`pymc_repeater`** exactly as
shown. The public name is openHop Repeater; renaming the folder breaks loading
and does not migrate existing entries.

Source: [main installation guidance](https://github.com/openhop-dev/openHop-HA-Integration/blob/8207a9ff3303861768d93d234015ac609a9510b8/README.md#installation),
[`hacs.json`](https://github.com/openhop-dev/openHop-HA-Integration/blob/8207a9ff3303861768d93d234015ac609a9510b8/hacs.json),
and [`manifest.json`](https://github.com/openhop-dev/openHop-HA-Integration/blob/8207a9ff3303861768d93d234015ac609a9510b8/custom_components/pymc_repeater/manifest.json).

## Related

- [Setup in Home Assistant](/projects/openhop-ha-integration/setup-in-home-assistant/)
