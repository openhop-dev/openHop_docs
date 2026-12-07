---
title: HTTP API Reference
description: Read and configure network-capable openHop Modems through their authenticated LAN HTTP API.
---

ESP32 network builds and the nRF52 `rak4631_wismesh_eth` build expose an HTTP management API on port 80. USB-only nRF52 targets do not acquire HTTP just because they run Modem firmware.
It is separate from the binary RF transport on TCP port 5055.

## Security boundary

All API routes require HTTP Basic Authentication and an allowed source IPv4 address. The compiled allow-list is RFC1918, link-local, and loopback; it excludes direct CGNAT/Tailscale addresses. The API does not provide TLS. Change the
factory/example password before trusting the device, and keep access on a trusted
LAN, VPN, or equivalent protected path. Do not expose the API directly to the
public Internet.

Use a board-specific hostname or LAN address:

```bash
curl -u admin:REPLACE_WITH_PASSWORD \
  http://REPLACE_WITH_MODEM_HOST/api/stats
```

The RAK4631 WisMesh Ethernet build uses DHCP but does not advertise mDNS.

## Read endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/temp` | Radio/device temperature data. |
| `GET` | `/api/system` | Firmware, board, uptime, and system state. |
| `GET` | `/api/radio` | Current radio parameters and RF status. |
| `GET` | `/api/network` | Wi-Fi/Ethernet and TCP-service state. |
| `GET` | `/api/stats` | Combined modem, radio, battery, GPS, and board diagnostics. |
| `GET` | `/api/gps` | GPS state and parsed payload when supported by the board and firmware build. |
| `GET` | `/api/config` | Current configurable management values. |

Responses vary by board capability. Station G3 includes PA/LNA controls and
INA219 telemetry. RAK4631 responses redact the TCP token and expose only whether
one is set; GPS fields are unavailable unless serial GPS support was compiled and
configured.

Station G3 `/api/stats` also exposes top-level `bus_voltage_v`, `current_ma`, and
`power_mw` from its INA219 input-power monitor. The `system` object (and
`/api/system`) has board-specific readings including
`station_g3_input_voltage_v`, `station_g3_current_ma`, `station_g3_power_w`,
minimum input voltage, and maximum current. Note the different power units:
`power_mw` is milliwatts, while `station_g3_power_w` is watts. Missing or failed
monitor readings are `null`, not measured zero. These are input-power readings,
not a battery-percentage estimate.

### Read-only network route diagnostics

On the audited **ESP32** implementation, `GET /api/network` reports live network
state separately from saved configuration and DHCP-learned classless routes.
This is a read-only check; it does not renew a lease, install a route, reboot, or
change credentials. Enter the configured HTTP password when prompted:

```bash
curl --fail --show-error --user admin \
  http://REPLACE_WITH_MODEM_HOST/api/network
```

| Field | Interpretation |
| --- | --- |
| `mode`, `use_static_ip` | Configured address policy, not proof that a DHCP lease was accepted. |
| `interface`, `live`, `current_ip` | Reported active connection/address; check these before interpreting route state. |
| `base_gateway` | DHCP option-3 gateway retained separately from classless next hops; `null` when unavailable. Its presence does not mean it remains the effective default. |
| `gateway` | Reported effective default: the classless `/0` when present, otherwise `null` for an active classless table without `/0`; without classless routing, the ordinary DHCP/static gateway. It is not a per-destination next-hop trace. |
| `dhcp_routes_active` | An accepted classless table is active for the current default interface; not a reachability test. |
| `dhcp_routes` | Retained route objects with `destination`, numeric `prefix`, and `gateway`. A default appears as destination `0.0.0.0`, prefix `0`. |
| `saved` | Stored static address/gateway/DNS values, not evidence that they are currently in use. |

The route accessors describe the **current default interface**, not every
interface or every route offered by the DHCP server. A successful HTTP response
does not prove the queried path uses a classless route. `dhcp_routes_active: false`
does not identify the cause: no accepted lease, no option, invalid/oversized option
data, or static-IP operation can leave no active table. Even `true` with an empty
list can mean all advertised entries were unsupported and ignored. These fields
are not a DHCP rejection log. Reads during a lease transition are not an atomic
snapshot; re-read once the connection is stable before drawing conclusions.

For missing routes, compare the installed image and address policy with the DHCP
server's accepted lease/options; for installed routes but failed connections,
check the next hop, return path and firewall/source allow-list separately. Missing
fields on other builds are not proof of DHCP failure: the RAK/nRF52 implementation
does not share this ESP32 route-installation contract. See
[routed-LAN behavior and limits](/projects/openhop-modem/device-setup/#dhcp-classless-routes-on-routed-lans).

Sources: [ESP32 default-gateway selection](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/ota_manager.cpp#L135-L173),
[network JSON fields](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/ota_manager.cpp#L574-L645),
and [route-accessor scope](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/include/dhcp_routes.h#L40-L52).

### Telemetry capability boundaries

- `system`, `radio`, `counters`, `network`, and `gps` are combined by `/api/stats`; a GPS object does not prove fitted hardware or a valid fix. ESP32 GPS defaults disabled until configured. RAK GPS requires `OPENHOP_RAK4631_GPS_SERIAL_ENABLE` and a valid serial configuration.
- `battery_voltage_mv` and `battery_voltage_v` are `null` when sensing is absent or unavailable. A voltage is not a chemistry-aware state-of-charge measurement. Solar charge-rate fields are present only on builds that calculate them.
- Station G2/G3 alone expose the external Grove BME280 `environment` object. It is separate from MCU die temperature: `temperature_c` is Celsius, `humidity_pct` relative humidity, and `pressure_hpa` absolute station pressure (not sea-level corrected).
- BME280 sampling is approximately every five seconds; HTTP reads the cache. A complete sample younger than 15 seconds is available; failed/stale samples have `available: false` and null values. Offline detection retries every 30 seconds. This is not a generic I2C sensor discovery API.

## Write endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/api/config` | Validate and persist supported configuration changes. |
| `POST` | `/api/reboot` | Schedule a device restart. |
| `POST` | `/dfu/ble` | RAK4631 Ethernet only: enter the installed Bluetooth DFU bootloader; empty body, no uploaded image. |
| `POST` | `/update` | ESP32 network builds only: authenticated multipart application upload, not a JSON API and not a RAK route. |

A successful configuration save reports `rebooting`; radio front-end settings can apply immediately, while network/identity/Wi-Fi/GPS changes require a reboot. Omitted fields are retained. Do not assume that every unknown field is rejected on every platform; use only the documented capability-specific fields. ESP32 `GET /api/config` returns the saved `tcp_token` in plaintext to authenticated clients; RAK returns only `tcp_token_set`. Never publish raw configuration responses.

A successful configuration save schedules a reboot where required. The RAK
`/dfu/ble` action only enters the installed bootloader: it does not upload a
firmware image and does not create an ESP-style `/update` endpoint. Use the
matching `firmware.zip` with the supported nRF52 DFU workflow.

### Board-specific configuration

| Field | Supported builds / behavior |
| --- | --- |
| `hostname`, `tcp_port`, `tcp_token`, `network` | Network management; `network` contains DHCP/static address, subnet, gateway and DNS settings. Read `rebooting` after saving. |
| `agc_reset_interval_sec` | Station G2/G3 and Heltec V4.3 only; integer `0–3600`, default `0` (disabled), persisted. Maintenance briefly interrupts listening and is not a guaranteed sensitivity fix. |
| `pa_high_power_enabled`, `station_g3_external_lna_enabled` | Station G3 only; PA defaults low, LNA receive policy is separate from TX. Do not infer antenna output from chip command power. |
| `heltec_v43_external_lna_enabled`, `heltec_v43_fem_lna_bypassed` | Heltec V4.3 only; not interchangeable with Station G3 controls. |
| `wifi_external_antenna` | Only boards whose antenna-switch capability is defined. |
| `gps_enabled` | Only useful with compiled/configured GPS hardware; ordinary RAK builds cannot enable nonexistent GPS support. |

Use the installed firmware's returned fields, not a universal settings payload. RAK rejects unsupported Wi-Fi/RF/GPIO/GPS-mode fields. Configuration success is not hardware verification.

### Wi-Fi power-save configuration

On Wi-Fi-capable boards, `GET /api/config` includes `wifi_power_save` (default
`true`). `POST /api/config` accepts a boolean of the same name; `false` disables
Wi-Fi modem sleep for lower latency at higher power draw. The change applies
after the post-save reboot. Non-Wi-Fi variants do not expose the setting and
reject unsupported configuration fields rather than enabling Wi-Fi.

These fields are present in the audited
[main implementation](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/ota_manager.cpp).
Use the installed firmware's capabilities rather than assuming every published
board image has the latest source features.

## API and packet transport are independent

- HTTP management normally uses port 80 and Basic Auth.
- RF packet transport normally uses TCP port 5055 and its own optional token.
- The HTTP password and TCP token are different credentials.
- EtherMesh main has an Ethernet-only token-enforcement limitation: see [Network exposure](/projects/openhop-modem/device-setup/#network-exposure).
- Direct CGNAT/Tailscale source addresses are outside this revision's LAN allow-list.
- Repeater can use TCP for packets while independently polling `/api/stats` for
  sensor telemetry and GPS.

See [Repeater Integration](/projects/openhop-modem/repeater-integration/) for the
matching Repeater configuration.

Sources: [ESP32 route registration and payload builders](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/ota_manager.cpp), [RAK route classifier](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/w5100s_http_server.cpp), [RAK mutation handlers](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/rak4631_web_handlers.cpp), [shared renderer/JSON](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/webui_shared.cpp), [environment cache](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/firmware/src/environment_sensor.cpp).
