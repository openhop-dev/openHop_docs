---
title: Web Dashboard
description: Use the openHop Repeater dashboard for onboarding, monitoring, configuration, policy, and updates.
sidebar:
  order: 10
---

The CherryPy server provides the browser dashboard and authenticated REST API on
port 8000 by default:

```text
http://<repeater-ip>:8000
```

Keep it on a trusted LAN, VPN, or authenticated reverse proxy. The built-in API
authentication does not make direct public exposure a recommended deployment.

## What you can manage

Current builds expose setup and operational views for:

- **Monitoring:** Neighbors, Sessions, GPS, and Sensors;
- **Analytics:** Statistics, RF Health Correlation, Neighbour Links, Packet
  Archive, and Logs;
- **System → Configuration → Radio:** Radio Settings, Radio Hardware, Repeater,
  Duty Cycle, and TX Delays;
- **System → Configuration → Access:** Advert Limits, Regions/Keys, API Tokens,
  Web Options, Observer (MQTT), and Policies;
- **System → Configuration → Maintenance:** Backup, Database, Memory, and
  [Sensor Manager](/projects/openhop-repeater/sensors/);
- **System → Configuration → Interface → Appearance:** browser appearance settings;
- **System → System Stats:** host metrics and rolling network/MQTT usage;
- **System → Plugins:** external application installation and lifecycle;
- **System → Terminal:** browser command interface;
- **Rooms, Companions:** Room Servers and Companions;
- stored neighbour region scopes and on-demand zero-hop scope queries;
- packet history and live WebSocket updates;
- configuration and hardware presets;
- radio settings, [CAD calibration](/projects/openhop-repeater/cad-calibration/),
  and noise-floor monitoring;
- policy and transport-key management;
- primary, room-server, and companion identities;
- logs, updates, and frontend selection.

**TX Delays** edits flood/direct TX delay factors. Both are randomized airtime
multipliers in the backend, even though the current UI labels direct delay as
seconds. The separate flood RX reception-quality control
(`delays.rx_delay_base`, disabled at `0`) is available through configuration/mesh
CLI, not this panel. See the
[Configuration Reference](/projects/openhop-repeater/config-file/#delays).

The exact cards shown depend on configured hardware and optional services. RRD
charts use `metrics.rrd` when RRD is enabled and available; otherwise chart APIs
can use SQLite-backed data.

## Language, navigation, and phones

Choose **English** or **Deutsch** on the login screen or under **Language** in
the authenticated user menu. The choice is saved in this browser; it does not
change the repeater configuration or another user's language. A saved choice
takes priority over a supported browser language, with English as the fallback.
If browser storage is blocked, switching still works for the current session.
Built-in screens, settings, dialogs, and navigation search follow the selection;
node names, configuration values, logs, and custom plugin/sensor text remain as
supplied. To contribute a translation, follow the frontend's
[translation guide](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/TRANSLATING.md).

Use the sidebar pin beside navigation search to remember expanded/collapsed
groups across visits. Unpinning clears that saved group state. On phones, open
navigation with the menu button; pages scroll vertically, controls wrap, and
dialogs have scrollable content with reachable actions and larger touch targets.

Startup progress and connection notices share one status card. Initial update
checks populate the notification bell quietly; open the bell to inspect Repeater
and plugin update availability.

## Network and MQTT usage

Open **System → System Stats → Network and MQTT usage**. Choose a rolling
**1 Hour**, **6 Hours**, **24 Hours**, **2 Days**, or **1 Week** window and select
one network interface for upload/download totals. These are durations ending
near the present, not calendar-day totals. History persists in `repeater.db`;
the current minute is excluded, so allow up to two minutes after first startup
for complete-minute history to appear.

Interface totals include other applications and local traffic on that connection.
Docker/LXC measurements cover the visible container network namespace. Check the
uplink selection; adding bridge, VPN, and physical-interface totals can count the
same traffic twice. MQTT totals show locally accepted outgoing payload bytes and
message counts per broker, with Glass telemetry listed separately when enabled.
They exclude transport overhead and retransmissions and do not confirm broker
receipt. MQTT traffic contributes to counters on the interfaces that carry it;
do not add its payload total to network bytes as a separate usage total.

Only recorded history is available: downtime and usage before collection began
are not backfilled. Read incomplete/stale or collector warnings before comparing
totals, and use **Refresh**/**Retry** when needed. Use the carrier/router meter to
cross-check billing. See the backend's
[network usage guide](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/docs/network-usage.md)
for retention, accounting, and API details.

## Per-radio monitoring and RF Fabric

Use the [multi-radio setup workflow](/projects/openhop-repeater/multi-radio/)
to draft radios, configure distinct hardware, choose bridge/sticky/default TX,
and optionally enable two-radio relay or originated fan-out. Save successfully,
then restart: saved radio/fan-out settings are not proof of a live change.

In **Analytics → Statistics**, choose **All radios** or one radio. Node totals
count a relayed packet once; per-radio totals count each physical send. Separate
noise-floor lines describe separate receivers/bands, not a meaningful averaged
channel. Historical rows without radio attribution are not silently assigned to
the selected radio.

**RF Health Correlation** selects one radio on a multi-radio node for noise,
CRC, and LBT measurements. Its CRC timeline uses the full recorded history in
the selected time window. Read the scope notes: packet-type retry charts and
some correlations remain node-wide, not that receiver's isolated traffic.
**Neighbour Links** offers All radios/per-radio scope and **Heard on** badges;
use those before comparing RSSI/SNR from different bands. Packet Archive rows
show RX/TX radio attribution; do not assume one successful fan-out egress means
all selected radios transmitted.

For built-in sensors use **Monitoring → Sensors → Manage Sensors**, or open
**Maintenance → Sensor Manager** directly; follow the
[Sensor Manager guide](/projects/openhop-repeater/sensors/) for configuration,
restart, modem discovery, and Measurements/Diagnostics/Configuration/Status groups.

For **Rooms, Companions**, follow [room administration](/projects/openhop-repeater/identity-management/#administer-a-room-server)
for messages, adverts and client access, or [companion contact import](/projects/openhop-repeater/identity-management/#import-contacts-into-a-companion)
to seed a companion from observed mesh adverts.

## MCP agent access (feature branch)

For agent access, the **MCP feature branch** adds a separate
**System → MCP** panel. It is hidden unless MCP was
manually enabled in YAML and the daemon restarted; an opted-in listener failure
remains visible for diagnosis. Follow [MCP setup](/projects/openhop-repeater/mcp/)
for exact token/copy/revoke controls and [Agent activity](/projects/openhop-repeater/mcp-activity/)
for incoming reads, controls and recording health. This is not the ordinary
administrator-equivalent **API Tokens** panel, the Browser Terminal or a feature
of the reviewed stable baseline.

## Browser Terminal

Open **System → Terminal** and type `help` for the installed frontend's commands.
This is a browser command registry using Repeater APIs, **not SSH or a Linux
shell**: do not paste `sudo`, `systemctl`, or filesystem commands here. Tab
completion, command history, output search, and fullscreen controls help longer
sessions. Configuration, ping, advert, and control commands can change state or
consume RF airtime; use read-only inspection first and review command help.
Use host service logs/SSH separately for operating-system diagnosis.

## Backup scope

Open **System → Configuration → Maintenance → Backup**. **Export Settings**
produces a JSON config export with selected secrets redacted; review it before
sharing because sensor/MQTT credentials or private topology can remain.
**Full Backup → Yes, Export Full Backup** includes config secrets and identity
keys present in that config; protect it like a password and private key.

Despite its label, Full Backup is **not a host/state archive**. It does not read
external identity files or collect SQLite/ACL/history databases, policy files,
RRD data, plugin settings/data, or arbitrary paths referenced by config.
Back up `/etc/openhop_repeater` and `/var/lib/openhop_repeater` separately,
including any custom identity, policy, storage, and plugin roots. Do not rely on
redacted exports to recover credentials, nor on config JSON alone to recover a
node's complete persistent state. Check import results/restart requirements and
test recovery off-air before enabling transmission.

## Database maintenance

Open **System → Configuration → Maintenance → Database**. **Database Overview**
shows **Database Size**, separate **RRD Metrics**, **Total Size** and **Total
Rows**. Use **Refresh** to reload the table names, row counts and available
**Date Range** values; tables without a timestamp show `n/a`. Date ranges are
informational, not a filter for deleting only old records.

:::caution[Back up state before deleting rows]
**Empty** and **Purge All Data** permanently delete stored data. Make a consistent
[persistent-state backup](/projects/openhop-repeater/backup-and-updates/#persistent-state-backup)
first; the dashboard's **Full Backup** is configuration-only and cannot recover
these tables. Room messages and companion contacts, channels, preferences and
message history are not just disposable packet statistics.
:::

1. Inspect the counts before changing anything. Choose **Unlock** to reveal
   **Empty** on nonempty, purgeable rows and enable **Purge All Data** when rows
   exist. This is an accidental-deletion guard in the panel, not a new
   authorization level.
2. To clear one table, choose its **Empty** button. Check the table name and row
   count in **Purge "TABLE"**, then choose **Yes, Delete Data**, or **Cancel** to
   leave it unchanged. This deletes every row in that table, across all hosted
   identities where applicable—not only the visible date range or one room.
3. Use **Purge All Data → Purge All Tables → Yes, Delete Data** only when you
   intend to clear all of these supported data tables:
   - RF observations: `packets`, `adverts`, `noise_floor`, `crc_errors`;
   - hosted rooms: `room_messages`, `room_client_sync`;
   - companions: `companion_contacts`, `companion_channels`,
     `companion_messages`, `companion_prefs`.
4. Wait for the result and check the automatically refreshed counts; choose
   **Refresh** again if necessary. These are immediate database operations, not
   staged configuration edits: there is no additional **Save** or required
   restart for the deletion itself. New traffic can repopulate tables while
   the service runs. A multi-table purge can partially succeed, so verify the
   affected rows rather than trusting a total-deleted notice alone. Do not
   blindly repeat a destructive action after an error or lost response.
5. Choose **Lock** when finished with deletion controls.

The deletion has related effects: emptying `packets` also clears its
`packet_egress` records; emptying `adverts` also clears stored neighbour scopes;
emptying `companion_messages` also clears the separate opted-in companion message
history. Conversely, **Purge All Data** does **not** empty every database table:
protected entries such as API tokens, transport keys and migrations remain.
The displayed **Total Rows** can therefore exceed the number deleted. This is
not a factory reset or a deletion of config, identity files, plugin data or RRD
metrics. Do not treat purging stored companion rows as a live reload of every
running companion's cached contacts, channels or preferences.

To reclaim unused SQLite file space, choose **Compact Database**. It runs
immediately, without the purge confirmation or needing **Unlock**, and displays
**Compacting…** while working. It preserves retained rows; it does not replace a
purge, change retention or compact `metrics.rrd`. Check the reported bytes freed
and before/after sizes, or **Database already compact**, then review the refreshed
**Database Size**. A deletion need not shrink the file until compaction, and
compaction need not free space when the file is already compact.

These authenticated dashboard controls use Repeater's supported database API.
They are distinct from opening SQLite in another process and issuing manual
SQL or `VACUUM` against the live database. Keep manual repair/maintenance
offline with the service stopped and a verified backup, as described in
[Troubleshooting](/projects/openhop-repeater/troubleshooting/#charts-or-history-are-missing).

## Authentication

The API is authenticated by default except for explicit setup and documentation
routes. Log in as `admin` with the configured admin password; mesh guest and
read-only settings do not provide guest dashboard access. The browser uses a
time-limited, refreshable JWT. API tokens can be created for trusted integrations
and are shown in plaintext only when created. They are administrator-equivalent,
not read-only tokens. See [Security and Authentication](/projects/openhop-repeater/security-and-authentication/).

- Change default/example passwords during setup.
- Store API tokens like passwords and revoke unused tokens.
- Leave CORS disabled unless a known browser client requires it.
- Do not share screenshots containing tokens, identity keys, location, or private
  network details.

## Plugins and application frontends

Open **System → Plugins** for **Installed** and **Catalogue** tabs. You can
install a catalogue release or upload a `.whl`, inspect status/logs, edit plugin
JSON settings, enable/disable, start/stop/restart service plugins, update, and
uninstall. Enabled UI-only applications show **UI READY** rather than RUNNING.
The uninstall dialog keeps persistent data by default; selecting data deletion
is destructive. Install/update progress can stream into the dialog.

A missing manager produces an unavailable/HTTP `503` state without stopping the
Repeater. An HTTP `504` with `outcome: unknown` is not cancellation: an install
may still finish. Refresh status before retrying.

Plugins are trusted code, not sandboxed extensions. Follow
[Plugins](/projects/openhop-repeater/plugins/) for a step-by-step dashboard walkthrough
covering catalogue installation, the Config gear, Open UI, updates, and removal.
For host setup and API automation, use
[Advanced Plugin Administration](/projects/openhop-repeater/plugin-administration/); package authors should use
[Plugin Development](/projects/openhop-repeater/plugin-development/).

## Maps

Current RepeaterUI maps need no provider key. Light mode uses OpenStreetMap
raster tiles; dark mode uses OpenFreeMap vector tiles and falls back to raster
if loading/WebGL fails. The map viewport and overlays survive theme changes.
The browser needs network access to the tile providers; an offline basemap is
not bundled. Older `carto_api_key` configuration can remain stored but is unused
by the current UI.

## API documentation

The repeater serves its own Swagger documentation under `/doc`. This central site
also publishes the synchronized [API Reference](/projects/openhop-repeater/api-reference/)
and raw spec at `/openapi/repeater.yaml`.

Interactive requests act on the selected server. Confirm the server URL and use
read-only endpoints first; configuration, identity, advert, calibration, update,
and control endpoints can mutate state or transmit.

## Configuration and restart behavior

Use **System → Configuration → Radio → Radio Hardware** for backend changes.
Changing `radio_type`, KISS
transport, or USB/TCP modem transport requires a service restart. If the UI is
unavailable, edit `/etc/openhop_repeater/config.yaml` carefully and use:

```bash
sudo systemctl restart openhop-repeater
sudo journalctl -u openhop-repeater -f
```

## Updates

### What’s new

After a matching stable upgrade, **What's new** opens automatically once per
release ID in each browser after startup. Dismissing it saves that release ID;
clearing browser storage makes it eligible to appear again. Reopen it from the
user menu at any time after startup. English/German notes are bundled with the
installed backend and can be read without GitHub access; following external
links still needs a connection. Development builds and versions that do not
match the bundled notes show them only through a manual preview, labelled as
such. Missing notes do not block the dashboard.

### Upgrading the service

Native installs can use the dashboard updater or `manage.sh upgrade`. Docker
installs must pull and recreate the container. Before any upgrade, back up the
configuration, identity, policy, and state data, including plugin data. Existing
native installations need one administrator-run updated `manage.sh upgrade` to
refresh the privileged OTA helper before relying on OTA plugin-manager
provisioning. Keep the standalone RepeaterUI and backend versions compatible;
the installed UI may differ from the current `main` navigation described here.
For standalone frontend installation/development, see
[openHop RepeaterUI](https://github.com/openhop-dev/openHop_RepeaterUI) and the
[Repeater development guide](/projects/openhop-repeater/development/). Changing
frontend assets is distinct from updating the daemon or applying radio settings.

## Implementation references

- [RepeaterUI navigation](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/config/navigation.ts)
- [Keyless map implementation](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/utils/mapTiles.ts)
- [Plugins dashboard](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/views/Plugins.vue)
- [Browser Terminal](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/views/Terminal.vue)
- [Per-radio statistics](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/views/Statistics.vue)
- [Configuration-only export implementation](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/web/api_endpoints.py)
- [Database dashboard and confirmation controls](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/components/configuration/DatabaseManagement.vue)
- [SQLite table statistics, purge effects and compaction](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/data_acquisition/sqlite_handler.py)
