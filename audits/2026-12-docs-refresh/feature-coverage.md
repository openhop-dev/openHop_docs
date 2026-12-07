# Feature-to-guide coverage

## Review scope

This supplements the all-page ledger in `coverage.json`: reviewing every existing
page alone does not establish that every current feature has a usable guide.
The feature inventory was checked against committed upstream `main` across the
six documented projects and supporting UI, flasher and catalogue repositories.
Newest Repeater `dev`, its Core dependency and matching RepeaterUI `dev` were
compared separately. Exact reviewed revisions are in `../../docs-sources.json`.
The `mcp` branch and other unmerged/dirty feature work were excluded.

Evidence came from runtime configuration, public exports, UI navigation/views,
platform schemas, packaging and release highlights. The mapping is at feature
family/operator-workflow level, not a claim that every API member needs a page
or that every installer/physical RF path was executed. No known substantive
feature-family gaps remain within this reviewed snapshot after the follow-up
additions below.

Guide names below are relative to `src/content/docs/projects/`.

## Core

| Feature family | Guide coverage |
| --- | --- |
| Package/install, safe lifecycle and development | `openhop-core/quick-start.md`, `node-usage.md`, `development.md` |
| Protocol, identity/crypto, routing, regions and flood scope | `openhop-core/protocol-api.md`, `api-reference.md` |
| Dispatcher, handlers, ACKs, callbacks and events | `openhop-core/node-and-dispatcher-api.md`, `node-usage.md` |
| RF Fabric and ingress-aware single-endpoint selection | `openhop-core/architecture-and-transports.md`, `api-reference.md` |
| SPI/CH341, KISS, USB/TCP, experimental WebSocket, RF controls | `openhop-core/architecture-and-transports.md`, `direct-sx1262-hardware.md`, `kiss-modem-protocol.md`, `examples.md` |
| Companion messaging, contacts/channels, persistence and frame server | `openhop-core/companion-applications.md`, `companion-recipes.md`, `companion-frame-server.md` |

## Repeater

All filenames in this table are within `openhop-repeater/`.

| Feature family | Guide coverage |
| --- | --- |
| Install/onboard/native/Docker/LXC | `Installation.md`, `setup.md`, `First-Boot.md`, `docker.md`, `proxmox-lxc.md` |
| SPI/CH341/KISS/USB/TCP/null hardware | `Hardware-Setup.md`, `KISS-Setup.md`, `openhop-usb-and-tcp-setup.md`, `config-file.md` |
| Multi-radio/default/sticky/bridge and two-radio fan-out | `multi-radio.md`, `Hardware-Setup.md`, `Web-Dashboard.md` |
| Forward/monitor/no-TX, duty cycle, delays, adverts and ACKs | `config-file.md`, `Performance-Tuning.md`, `Network-Planning.md`, `Web-Dashboard.md` |
| Regions/transport keys and forwarding policies | `Transport-Keys.md`, `policies.md`, `config-file.md` |
| CAD, per-radio analytics, RF correlation and neighbour scopes | `CAD-Calibration.md`, `Web-Dashboard.md`, `API-Reference.mdx`, `Troubleshooting.md` |
| Packet archive, live dashboard, logs and browser Terminal | `Web-Dashboard.md`, `Troubleshooting.md` |
| GPS sources, position/privacy and time synchronization | `config-file.md`, linked Modem integration |
| Sensors, discovery, modem telemetry and driver authoring | `sensors.md`, `config-file.md`, `Development.md` |
| MQTT/observer/Glass and rolling network usage | `letsmesh-integration.md`, `config-file.md`, `Web-Dashboard.md`, `API-Reference.mdx` |
| Dashboard/API security, mesh ACLs and identity recovery | `security-and-authentication.md`, `Identity-Management.md`, `API-Reference.mdx` |
| Hosted rooms, messages/ACLs/adverts; companion contact import/history | `Identity-Management.md`, `config-file.md`, `Web-Dashboard.md` |
| Plugin consumption, settings/UI, supervision and authoring | `plugins.md`, `plugin-administration.md`, `plugin-development.md` |
| Backup/restore/update/removal, releases, language/mobile and maps | `backup-and-updates.md`, `uninstallation.md`, `changelog.md`, `Web-Dashboard.md` |
| Supported Database inspection, purge and compaction | `Web-Dashboard.md#database-maintenance`, with backup and offline-maintenance references |

## Modem and Flasher

| Feature family | Guide coverage |
| --- | --- |
| Board/profile/transport matrix and physical limitations | `openhop-modem/device-setup.md`, `flasher.md`, `repeater-integration.md` |
| HTTP configuration, telemetry, RF controls, Repeater telemetry/GPS | `openhop-modem/api.md`, `device-setup.md`, `repeater-integration.md` |
| Published release selection, browser limits, full/app/P4 admission, custom uploads, nRF52 DFU and Console | `openhop-modem/flasher.md` |
| Network OTA/recovery, credential/source filtering, DHCP classless routes and Wi-Fi outage recovery | `openhop-modem/flasher.md`, `device-setup.md`, `api.md` |

All **23 build-environment identifiers** declared by the frozen Modem
`firmware/platformio.ini` occur in Device Setup. This is a build-target count,
not a claim of 23 distinct physical boards or 23 independently tested devices.

## Home Assistant, Unraid and catalogue

| Feature family | Guide coverage |
| --- | --- |
| Integration HACS/manual install, bootstrap/token auth/reauth, targeting/options | `openhop-ha-integration/installation.md`, `setup-in-home-assistant.md` |
| All seven entity platforms, monitoring and controls | `openhop-ha-integration/entities-and-controls.md`, `dashboard-template.md` |
| Radio child identities, aliases and missing/returning lifecycle | `openhop-ha-integration/setup-in-home-assistant.md`, `entities-and-controls.md` |
| Action families, management, targeting and response semantics | `openhop-ha-integration/actions-and-advanced-services.md` |
| Dashboards/scripts and opt-in alert blueprints | `openhop-ha-integration/dashboard-template.md` |
| Add-on Main/Dev channels, requirements/architectures, host access and direct UI | `openhop-ha-addon/installation.md`, `host-access.md` |
| Add-on actual YAML, bootstrap, hardware, supervision, persistence/backup | `openhop-ha-addon/configuration.md`, `installation.md`, `host-access.md` |
| Unraid channels, network/ports, process/storage contract and backup/update | `openhop-unraid/installation.md` |
| Unraid TCP versus explicit serial device mapping and multiple radios | `openhop-unraid/installation.md`, `usb-device-setup.md` |
| Approved schema-2 wheel consumption, checksum/provenance and lifecycle | `openhop-repeater/plugins.md`, `plugin-administration.md`, `plugin-development.md` |
| Plugin packaging/testing and third-party catalogue submission/updates | `openhop-repeater/plugin-development.md` |

All **59 action IDs** in the frozen HA Integration `services.yaml` are explicitly
named in the integration guides. All **11 required catalogue entry fields** are
present in the publishing table; their labels were compared programmatically
with `schema/catalogue.schema.json`.

## Gaps found and resolved before publication to Docs dev

| Follow-up | Resolution and primary source evidence |
| --- | --- |
| Hosted-room administration | Added exact room creation/edit/restart, public QR/adverts, message paging/posting/deletion and ACL-client workflow. `RoomServers.vue`, backend room handlers/API. The current dialog has no clear-all button: selected-room clear-all is accurately identified as API-only. |
| Companion contact seeding | Added Import contacts filters, recency, request limit versus capacity, local persistence/hot reload and trimming/overwrite cautions. `ImportRepeaterContactsModal.vue`, `companion_endpoints.py`, SQLite import/trim helpers. |
| Database maintenance | Added inspection, Unlock/Empty/Purge All Data confirmations, exact ten-table all-purge scope and related deletions, partial-result/readback cautions, protected tables and Compact Database. `DatabaseManagement.vue`, `api_endpoints.py`, SQLite implementation. |
| DHCP classless routing | Added option 121 precedence over 249, accepted-lease installation/lifecycle, limits/default-route behavior and read-only network diagnostics. Modem `dhcp_routes.cpp`, `ota_manager.cpp`. |
| Wi-Fi outage recovery | Added asynchronous deadlines/backoff, initial-failure versus later-outage AP behavior within the current boot, reconnection and normal reboot versus reset/erase. `wifi_manager.cpp`, AP-only portal admission. |
| Flasher Console utility | Added exact Console controls, 115200-baud log capture, connector selection and exclusive serial ownership/disconnect. Flasher `index.html`, `js/app.js`, `lib/console.js`. |
| Required catalogue submission metadata | Corrected category from optional to required and added logo, distribution and exact source revision; all required labels checked against schema. |
| Third-party catalogue release path | Added metadata-only PR to catalogue main, published-byte digest/testing evidence and manual maintainer approval/merge for each third-party release. Catalogue `docs/third-party-apps.md` and `docs/plugin-testing.md`. |

## Development and contributor preservation checks

- Repeater `dev` differs from reviewed `main` only in three Core dependency
  declarations in `pyproject.toml`; application code and OpenAPI are identical.
- Core `dev`, used by that dependency, differs only in project/runtime version
  and its matching version test. RepeaterUI `dev` has the same tree as `main`.
  These are snapshot findings, not a promise about future moving-branch installs.
- Rightup's existing Docs commits remain in ancestry, with original authorship;
  the refresh is based on `034d08cbe6684bd78500cc479a82a3c4d0202525`, not on an
  older tree that would overwrite those contributions.
- Build, fixture tests, complete internal-target crawl, original route/anchor
  compatibility, real HTTP readback and browser verification are recorded in
  `verification.md`. Static/source checks are not installer, restore or RF
  certification. Production promotion remains separate from this Docs-dev update.
