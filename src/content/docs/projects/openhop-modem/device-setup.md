---
title: Device Setup
description: Choose, connect, and provision an openHop Modem device.
---

openHop Modem firmware supports multiple boards from the same `openhop_modem` source tree. Pick the firmware variant that matches the exact board, flash it, then choose whether the repeater will talk to it over USB or over TCP.

## Supported boards

| Device | Firmware environment | Network path |
| --- | --- | --- |
| Heltec WiFi LoRa 32 V3 | `heltec_v3` | Wi-Fi TCP + USB serial |
| Heltec WiFi LoRa 32 V4 | `heltec_v4` | Wi-Fi TCP + USB serial |
| Heltec WiFi LoRa 32 V4.2 | `heltec_v42` | Wi-Fi TCP + USB serial |
| Heltec WiFi LoRa 32 V4.3 | `heltec_v43` | Wi-Fi TCP + USB serial |
| Heltec Wireless Tracker V2 | `heltec_tracker_v2` | Wi-Fi TCP + USB serial |
| Ikoka Stick | `ikoka_stick` | Wi-Fi TCP + USB serial |
| Seeed XIAO Wio-SX1262 | `xiao_wio_sx1262` | Wi-Fi TCP + USB serial |
| MeshSmith Photon-1W ESP32-C6 | `photon_1w_xiao_esp32c6` | Wi-Fi TCP + USB serial |
| LilyGO T-LoRa T3-S3 v1.2/v1.3 | `lilygo_t3s3` | Wi-Fi TCP + USB serial |
| LilyGO T-Beam-S3 Supreme | `lilygo_tbeam_s3_supreme` | Wi-Fi TCP + USB serial |
| LilyGO T-Beam 1W | `lilygo_tbeam_1w` | Wi-Fi TCP + USB serial; distinct from S3 Supreme |
| RAK3112 WisMesh | `rak3112_wismesh` | Wi-Fi TCP + USB serial |
| B&Q Consulting Station G2 | `station_g2` | Wi-Fi TCP + USB serial |
| BQ Voyage Station G3 | `station_g3` | Wi-Fi TCP + USB serial |
| WaveShare ESP32-P4-Nano | `esp32_p4_nano` / `esp32_p4_nano_v3` | Ethernet **or** Wi-Fi TCP; native USB flashing and separate UART debug |
| MeshSmith EtherMesh-1W | `ethermesh_1w` / `ethermesh_1w_v3` | Ethernet TCP; USB-UART flashing/debug |
| Heltec T114 | `heltec_t114` | USB serial only |
| RAK4631 USB | `rak4631_usb` | USB serial only |
| Seeed XIAO nRF52840 + Wio-SX1262 | `xiao_nrf52_wio` | USB serial only |
| RAK4631 WisMesh Ethernet Gateway | `rak4631_wismesh_eth` | Ethernet TCP + USB serial fallback |
| RAKwireless RAK3401 + RAK13302 | `rak3401` | USB serial only |

The table describes source build targets, not a promise that every target exists in every release. P4 environments without `_v3` cover SDK revisions 1–199; `_v3` covers 301–399. Literal v3.0 is unsupported. Do not swap bootloaders/apps between profiles. The flasher detects the chip revision for these two board choices; matching published assets are still required.

On P4 Nano, Ethernet is selected at startup when link is present; otherwise firmware falls back to Wi-Fi. This is not simultaneous Ethernet/Wi-Fi operation. EtherMesh has Wi-Fi disabled. A USB socket used for flashing/debug does not by itself establish a supported USB modem transport.

Use the hosted flasher for supported published targets: [flasher.openhop.dev](https://flasher.openhop.dev/).
Some targets and recovery paths still require PlatformIO, esptool, or nRF52 DFU.
For source builds, see the [openhop_modem repository](https://github.com/openhop-dev/openhop_modem).

## USB serial mode checklist

Use USB mode when the modem is physically attached to the repeater host.

1. Flash the board with the matching openHop Modem firmware.
2. Connect the board to the repeater host over USB.
3. Find the serial device:

```bash
ls -la /dev/serial/by-id/* /dev/ttyACM* /dev/ttyUSB*
```

4. Configure Repeater with `radio_type: modem_usb` and the detected port.

Typical ports:

- `/dev/ttyACM0` for native USB-CDC boards
- `/dev/ttyUSB0` for USB-UART bridge boards

Prefer a stable `/dev/serial/by-id/...` path when the board exposes one.
Numbered device paths can change after reconnecting or rebooting.

If the Linux service user cannot open the device, fix group membership or add a udev rule before troubleshooting Repeater itself.

## TCP mode checklist

Use TCP mode when the modem is on the same LAN as the repeater host.

1. Flash the board with the matching openHop Modem firmware.
2. Provision Wi-Fi, or connect Ethernet on supported boards.
3. Confirm the modem's hostname or IP address.
4. Configure Repeater with `radio_type: modem_tcp`, `host`, and `port: 5055`.

On first boot, Wi-Fi-capable modems expose a setup access point named like
`openHop-Modem-XXXX`. Connect to it, open `http://192.168.4.1`, choose the Wi-Fi
network, save, and let the modem reboot.

The modem mDNS hostnames are board-specific and include the final MAC bytes. Examples include:

- `heltec-<mac3>.local`
- `heltec-v4-<mac3>.local`
- `heltec-v42-<mac3>.local`
- `heltec-v43-<mac3>.local`
- `heltec-tracker-v2-<mac3>.local`
- `ikoka-<mac3>.local`
- `xiao-wio-<mac3>.local`
- `photon-c6-<mac3>.local`
- `lilygo-t3s3-<mac3>.local`
- `lilygo-tbeam-s3-supreme-<mac3>.local`
- `rak3112-<mac3>.local`
- `station-g2-<mac3>.local`
- `station-g3-<mac3>.local`
- `p4nano-<mac3>.local`
- `ethermesh-1w-<mac3>.local`

The RAK4631 WisMesh Ethernet firmware does not provide mDNS. Find its DHCP
address from the router or network inventory and connect directly to that IP.
Its authenticated WebUI and API run on port `80` and can configure hostname,
DHCP/static networking, HTTP password, and the openHop TCP token. WebUI firmware
upload is disabled; use its supported Bluetooth DFU flow or USB DFU for recovery.

### Wi-Fi retries and recovery

On Wi-Fi-capable ESP32 builds, connecting to a saved network is asynchronous;
USB/radio/main-loop work does not wait for association or DHCP. Each attempt has
a 30-second deadline, followed by a retry delay of 5, 10, 20, 40, then at most
60 seconds. Every third failed attempt recreates only the Wi-Fi station
interface, with a 250 ms settling interval. These are cooperative firmware
timings, not a guarantee that underlying driver calls cannot delay recovery.
Retries do not clear saved credentials or require repeated MCU reboots.

The setup AP depends on connection history **in the current boot**:

- **No saved SSID:** stay in setup-AP mode; there is no empty-network retry loop.
- **Saved network fails before the first successful connection:** open
  `openHop-Modem-XXXX` while continuing saved-network retries in AP+STA mode.
  Join that AP directly and open `http://192.168.4.1` to correct the settings;
  the unauthenticated setup portal is admitted only through the AP interface,
  not through the station/LAN address. Once station networking succeeds, the
  portal and AP are removed before normal management HTTP/OTA starts.
- **Outage after a successful connection:** retry the saved network without
  opening a new unauthenticated setup AP. An absent setup AP is expected here,
  not proof that recovery has stalled.

Restore the access point and DHCP service first, then allow a complete
attempt/backoff cycle. Check the router's lease table for an address change.
Disconnect, lost-IP, and station-address changes invalidate the old Wi-Fi TCP
session; the host must reconnect and authenticate again where a token is
enforced. An unchanged DHCP renewal alone does not drop the session.

If incorrect credentials leave management unreachable, a **planned normal
reboot** starts a new initial attempt and permits the initial-failure setup AP
if that attempt fails. It interrupts packet service but does not erase settings.
Do not use **Erase Device** merely to recover Wi-Fi. On boards implementing the
user-button reset hold, holding it for five seconds at boot is a **factory
reset**, which clears saved modem settings; it is not an ordinary reconnect.

Source: [saved-network retry and AP lifecycle](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/wifi_manager.cpp#L250-L418),
[AP-only portal admission](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/config_portal.cpp#L17-L29),
and [factory-reset hold](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/wifi_manager.cpp#L215-L240).
These describe the frozen main implementation, not hardware outage-test results
or a promise that older release images contain it.

## HTTP management and diagnostics

Web-enabled ESP32 modems and the RAK4631 Ethernet modem expose an HTTP UI and
JSON API protected with Basic Auth. The RAK4631 uses its W5100S Ethernet stack
and does not provide mDNS or WebUI firmware upload.

Default credentials on first boot:

- user: `admin`
- password: `openhop`

`openhop` is only the fresh/default password. Change it from the modem web UI
after first setup. Normal firmware updates preserve the configured password; they
do not reset it to the default. The same HTTP API is used by Repeater's optional
`openhop_modem` sensor and `modem_http` GPS source.

Useful checks:

```bash
curl -u admin:REPLACE_WITH_PASSWORD http://<modem-host>/api/stats
curl -u admin:REPLACE_WITH_PASSWORD http://<modem-host>/
```

## Wi-Fi power save

The audited main source provides **Wi-Fi power save** in the modem WebUI's network
settings. It defaults to enabled, including on Station G2/G3; it is no longer a
Station-only hardcoded policy. Disabling it can reduce Wi-Fi latency at the cost
of higher power draw. Consider that tradeoff when investigating delayed TCP
packets or idle Wi-Fi connectivity, particularly on battery-powered deployments.

The setting is persisted and applies after the network-settings save/reboot.
Management clients can use the boolean `wifi_power_save` in `POST /api/config`.
Wi-Fi-capable boards expose it in `GET /api/config`; non-Wi-Fi boards do not
support it. It does not change LoRa modulation or RF power.

Source: [Wi-Fi configuration and startup](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/wifi_manager.cpp)
and [management API](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/ota_manager.cpp).
Check the installed firmware revision; a main-branch source merge does not update
previously published firmware assets.

## Network exposure

The modem network services are intended for LAN use. Do not port-forward the modem TCP service or HTTP management page to the public Internet. HTTP Basic Auth and the binary TCP token are separate and neither supplies TLS. Fresh firmware has an empty TCP token. Set a token on supported builds before using a shared LAN.

**EtherMesh authentication limitation:** in the audited main source, Ethernet-only ESP32 startup passes an empty token to the TCP listener even when a token is saved. A `token_set` indicator is not proof of enforcement. Isolate EtherMesh behind firewall/VLAN policy; do not rely on its saved token as the access boundary. The nRF52 W5100S path passes its saved token separately.

Source-address filtering accepts RFC1918, link-local and loopback IPv4 ranges. It does **not** accept a direct Tailscale/CGNAT `100.64.0.0/10` source in this revision. A VPN needs routing/source translation that meets the firmware policy; a VPN name alone does not bypass it.

Sources: [board capabilities](https://github.com/openhop-dev/openhop_modem/tree/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/include/boards/), [network startup/token selection](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/main.cpp#L2028-L2087), [source filter](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/include/net_filter.h).

### DHCP classless routes on routed LANs

ESP32 DHCP builds request classless static routes through **DHCP option 121**
(RFC 3442). They also accept Microsoft's **option 249** when 121 is absent;
121 takes precedence, even if its data is malformed. This can direct replies
for a routed LAN/VPN prefix through a different next hop from the ordinary
default router. It does not relax the source-address filter above and does not
add this capability to the nRF52 W5100S stack or static-IP configuration.

Configure the appropriate prefixes and next hops on your DHCP server. The
firmware stages advertised routes but installs them only when its DHCP client
**accepts and binds the lease**, including a renewal with an unchanged address.
A DHCP OFFER or rejected reply is not installation evidence. A newly accepted
lease without classless routes, or with malformed/oversized option data, removes
the previous lease's classless table. Link/address loss also retires that
interface's table; routes are not permanent modem settings.

At most eight nondefault routes plus a separate classless default are retained;
unsupported zero-router/on-link entries are ignored. An accepted classless table
supersedes the ordinary option-3 default gateway: if off-prefix traffic needs a
default route, the classless list must include `0.0.0.0/0`. Do not assume the
old default is still used when that entry is absent.

From an allowed LAN host, inspect authenticated **`GET /api/network`** using the
[read-only route diagnostics](/projects/openhop-modem/api/#read-only-network-route-diagnostics).
Check `dhcp_routes_active` and the actual destination/prefix/gateway entries in
`dhcp_routes`, not merely a DHCP-server advertisement or the boot message
`classless routes enabled`. The latter announces support, not installed routes.
If routes are missing, check DHCP versus static mode, the accepted lease, server
option contents and firmware revision before considering a reset. An inactive
table does not distinguish an omitted option from invalid data. Installed routes
are not proof of reachability: next-hop routing, return paths and firewall/source
policy still matter. This is scoped lwIP routing support, not a general-purpose
router or a claim of physical routed-LAN validation.

Sources: [DHCP decode, lease lifecycle and route selection](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/dhcp_routes.cpp#L101-L315)
and [ESP32 network diagnostics](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/ota_manager.cpp#L574-L645).
