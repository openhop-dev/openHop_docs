---
title: Multiple Radios and Sector Antennas
description: Connect multiple USB, TCP or SPI radios to one openHop Repeater; configure RF Fabric, two-radio bridging, sector antennas and per-radio verification.
sidebar:
  label: Multiple radios / sector antennas
  order: 7
---

**Yes: one Repeater can use multiple modems.** Sign in and open **System →
Configuration → Radio → Radio Hardware → Enable multi-radio**. Each radio has
its own transport, hardware and over-the-air settings, while the Repeater owns
the shared node identity and packet handling.

This guide covers the current [source baseline](/documentation-status/). It is
not a claim that any collection of antennas will work well together, or that
adding a third radio automatically repeats every packet into three sectors.

## Choose the behavior first

| Your goal | Configuration | Important limit |
| --- | --- | --- |
| Two directional/sector radios, each forwarding toward the other | `Fabric TX mode: bridge` | A packet received on A is forwarded on B; B is forwarded on A. |
| A local channel and a different backhaul channel | `bridge`, with each radio's own air settings | Clients on each side must match that side's settings. This does not translate message encryption or MeshCore protocols. |
| Two radios, forwarding onto the other radio **and** repeating on the receiving side | `bridge` plus **Repeat on ingress** | Exactly two radios; adds a second physical transmission. |
| Node-originated traffic, such as adverts, on both radios | **Originated traffic TX: all — send on every radio** | Exactly two radios; independent of the relay fan-out option. |
| Receive through several radios, but transmit through one selected antenna | **Default TX radio**, with `Fabric TX mode: default` | This is not an all-sector transmitter. |
| Repeat on the radio that received the packet | `Fabric TX mode: sticky` | Uses this packet's ingress, not another packet that happened to arrive later. |
| Three or more sectors, each repeating every received packet to every other sector | Not provided by the current built-in modes | `bridge` chooses **one** other radio; the two fan-out options require exactly two radios. |

### Is the limit four radios?

The current radio factory, RF Fabric registry and dashboard add-radio flow do
**not** impose a fixed four-radio limit. That is not a tested promise of an
unlimited number of radios: host resources, transport ownership, RF isolation
and the selected forwarding mode still constrain a deployment.

The explicit count restriction is on **fan-out**, not the basic radio list:
**Repeat on ingress** and **Originated traffic TX: all** require exactly two
radios. Do not interpret “multi-radio” as “broadcast on every radio.”

With entries ordered A, B, C, ordinary `bridge` chooses the first entry other
than the receiving radio: A → B, B → A, C → A. It does **not** produce A → B + C.
Locally originated traffic uses the default radio unless the two-radio
originated fan-out option is enabled.

## Before changing a working node

- Make a [configuration and persistent-data backup](/projects/openhop-repeater/backup-and-updates/).
  Keep recovery access to the host if a bad radio entry prevents startup.
- Verify each modem works individually. Use compatible [openHop Modem
  firmware](/projects/openhop-modem/) for `modem_usb` or `modem_tcp`; KISS is a
  different transport and has its [own setup](/projects/openhop-repeater/kiss-setup/).
- Assign each radio a distinct hardware endpoint: a different serial device,
  modem address, native chip-select/control-pin set, or CH341 USB selector.
  Two entries must not open the same device. Keep other programs off those
  modem connections too.
- For USB, prefer a stable `/dev/serial/by-id/` path when available. Pass every
  required device into a container and grant its service account access.
- For TCP, use the modem's actual LAN address and TCP port (normally `5055`).
  Its HTTP diagnostics/sensor service is separate. Configure each modem's own
  token if authentication is enabled; do not paste secrets into support chats.
- Record the correct band, antenna, legal power and complete RF settings for
  **each** radio. Do not reuse one board's GPIO map or power setting blindly.
- Use `repeater.mode: no_tx` for a silent commissioning period. `monitor` stops
  relay forwarding but is **not** a blanket transmit prohibition.

## Configure the radios in the dashboard

1. Open **System → Configuration → Radio → Radio Hardware**. Finish or cancel
   another hardware edit before clicking **Enable multi-radio**.
2. Enabling creates a **local draft** containing the existing radio and a
   second radio to configure. It does not immediately write the configuration
   or open another device.
3. Select a radio using **Currently editing** or its radio card. Configure
   **Over-the-air settings** and **Hardware** for that entry. Select the right
   board preset/transport, then check the endpoint or pins. A card marked
   **HW ready** means the form has the required values; it is not proof the
   radio connected successfully.
4. Select and complete the other radio. Use **Add radio id → Add radio** for
   additional entries, giving each a unique, stable ID. IDs identify radios in
   packet records and monitoring; choose meaningful names such as `local` and
   `link`. Selecting a different card must not mean reusing the first device.
5. Set **Default TX radio** and **Fabric TX mode** using the behavior table
   above. For two opposing sectors, begin with `bridge`, **Repeat on ingress**
   off and originated traffic on `default` unless the deployment needs more.
6. If exactly two radios need relay fan-out, enable **RF relay fan-out →
   Repeat on ingress**. The opposite radio is attempted first, then the ingress
   radio. To originate traffic on both, select **Originated traffic TX →
   all — send on every radio** separately. Neither option is a receive-diversity
   or automatic best-antenna algorithm.
7. Click **Save multi-radio config** for the membership draft, or **Save Changes**
   for an existing configuration. Correct validation errors before retrying.
   **Cancel** discards an unsaved draft.
8. After a successful save, accept the restart prompt when ready, reconnect and
   verify the running radios. Membership, transport, default-radio and fan-out
   changes need a restart. In particular, **Saved fan-out settings are not live
   yet — restart to apply them** means the saved and running configurations
   still differ.

The `sticky` dropdown currently says “TX on last RX radio.” With the current
Core baseline the selector uses **the packet being handled's own ingress**.
Upgrade compatible Core and Repeater together instead of relying on an old
last-reception fallback under load.

## Same-channel sectors

Two modems can use the same frequency and modulation with antennas pointed in
different directions. In `bridge`, a packet from sector A is considered for
forwarding into sector B, and vice versa. The normal validation, policy,
duplicate and hop rules still apply; this is not a zero-hop UDP tunnel between
independent nodes.

At one site, a transmitter can overwhelm a nearby receiver even when antennas
point away from each other. Antenna separation, isolation, filtering, feed-line
layout, power and local regulations matter. Software cannot establish that
isolation or guarantee simultaneous reception during another radio's TX.
Start at suitable legal power and verify actual coverage before adding fan-out.

For three or more sector antennas, first decide whether **single-egress**
forwarding meets the requirement. The current built-in modes are not a fully
meshed all-sector distribution switch. Do not enable a third radio expecting
the two-radio fan-out controls to keep working.

## Different-channel local/backhaul links

Give each radio the settings for the mesh segment it serves. The radio list may
mix supported backends; for example, a host SPI radio and a network modem. The
Repeater still handles one shared forwarding pipeline rather than creating an
independently configured Repeater instance for each entry.

In two-radio `bridge`, RX local → TX link and RX link → TX local. Enable
**Repeat on ingress** only if both the source segment and the opposite segment
should hear each relay. Keep encryption, region/transport-key scope, duty cycle
and hop policy in the design; changing frequency does not bypass those rules.

## Verify after restarting

1. Open **Analytics → Logs** (or the installation's service/container logs).
   Confirm every expected radio initializes and there are no authentication,
   permission or reconnect loops. A healthy dashboard alone does not prove that
   all hardware is working.
2. Check **Analytics → Statistics**, **RF Health Correlation** and **Neighbour
   Links** with the intended radio selected. Compare each radio's own settings
   rather than assuming the top-level RF block describes every entry.
3. Check **Analytics → Packet Archive** for radio attribution and transmission
   outcomes. For a two-radio bridge, require evidence of **both directions**:
   reception on A with egress on B, and reception on B with egress on A.
4. For fan-out, inspect each physical egress. A successful send on one radio
   does not establish success on the other; each has its own airtime gate and
   can fail independently. Node relay totals count the packet once, while
   per-radio totals describe physical transmissions.
5. Only leave `no_tx` and deliberately transmit when the RF settings and
   deployment are ready. Sending an advert is an actual radio transmission,
   not a connection test. No packets during a quiet period means the RF path
   remains unverified, not that it is broken.

## Recovery and YAML reference

- **Before save:** use **Cancel**; the running stack has not changed.
- **Return to one radio:** click **Disable multi-radio**, review the single-radio
  configuration, save, restart and verify. Disabling is staged until save; it
  also clears incompatible fan-out selections.
- **If startup fails:** restore the known-good configuration using host access
  and restart through the installation's normal service/container controls.
- **For a no-hardware diagnostic copy:** clear the active `radios` list **and**
  select top-level `radio_type: null`. Setting only the top-level type does not
  override a nonempty list.

The [Configuration Reference](/projects/openhop-repeater/config-file/#multi-radio-and-rf-fabric)
covers `radios`, shallow per-entry inheritance and `fabric`. Prefer explicit
per-radio air and endpoint settings for a deployment you need to recover later.
Keep `fabric` at the top level, alongside `radios`, not inside its sequence.

<span id="mcp-radio-management-feature-branch"></span>

## MCP radio management

For Repeater's optional built-in MCP interface, [native radio workflows](/projects/openhop-repeater/mcp-tools/#radio-topology-inspect--preview--save--verify)
offer saved-versus-loaded inspection, non-mutating preview and revision-checked
batch saves. They do not add a second radio editor to the MCP page or retune
hardware live. Pending native changes block conflicting owner radio edits until
a controlled restart or deliberate `restore_loaded`; stored TCP credentials can
be reused through safe server-side references, never retrieved by the agent.
Start with [local-only MCP setup](/projects/openhop-repeater/mcp/) and grant writes
only deliberately.

## Implementation references

- [Repeater radio factory, selectors and fan-out validation](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/config.py)
- [Physical-egress scheduling and accounting](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/engine.py)
- [Core RF Fabric registry and per-packet selection](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/rf_fabric/fabric.py)
- [Dashboard hardware editor](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/components/configuration/RadioHardwareSettings.vue)
