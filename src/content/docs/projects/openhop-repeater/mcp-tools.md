---
title: MCP Tools and Radio Workflows
description: Native MCP monitoring and control tools, bounded packet queries, saved-versus-loaded radio changes, credential references and diagnostic limits.
---

:::note[Feature-branch catalogue]
These tools are from the reviewed **`feat/mcp`** implementation. Connect using
[the MCP setup guide](/projects/openhop-repeater/mcp/) and discover the installed
server's actual tool names and strict schemas before calling anything. Client
wrappers may prefix names. A documentation example does not grant permission to
change a radio or send traffic.
:::

## Access and result contracts

Both token types can use the read tools below, including non-mutating preview.
Only a **Read/write** token with `openhop:write` can use controls. The backend
rechecks enablement, monitoring permission, expiry/revocation and scope before
domain handoff, including after queued admission. Knowing a write tool's name,
selecting an unissued token type or completing a preview does not grant access.

Monitoring responses distinguish `source`, `generated_at`, `observed_at`,
`data_source`, `availability`, `truncated` and `data`. Generation time is not the
age of a cached measurement. Missing/unavailable evidence stays unknown; empty
history is not evidence of no RF activity.

Control responses keep `status`, `saved`, `applied`, `restart_required`,
`scheduled` and `error_code` separate. Null means unknown, not false. Local
acceptance is not remote receipt; scheduled restart is not completed restart.
A timeout/disconnect after handoff can leave work running with an **unknown**
outcome. **Never automatically retry uncertain controls.** Read fresh state first.
Activity receipts, when present, describe recording rather than replacing the
known domain result; see [Activity History](/projects/openhop-repeater/mcp-activity/).

This branch registers **tools only**: no native MCP resources, resource templates
or prompt catalogue. **Copy setup prompt** in the dashboard is secret-free
onboarding text, not a server-exported MCP prompt. Read-only means no settings or
hardware mutation; reads can still update token last-use metadata and activity
history.

## Read tools

Limits can be lowered by configuration. Hard monitoring ceilings are **200 rows**
and **168 hours**; byte budgets can truncate results sooner.

| Tool | Arguments and purpose |
| --- | --- |
| `get_repeater_status` | No arguments. Public identity, allowlisted cached counters and radio state; no hardware poll. |
| `get_repeater_settings` | No arguments. Allowlisted public settings and current radio IDs before proposing edits; no complete YAML or credentials. |
| `get_radio_configuration` | No arguments. Fresh saved radio/default/fabric definitions, loaded configuration basis, opaque revision and safe TCP connection references. |
| `preview_radio_changes` | Required `operations` array. Validates a complete typed radio/fabric batch without saving, retuning, transmission, device I/O or restart. |
| `get_radio_diagnostics` | Optional exact `radio_id`, `start_time`, `end_time` and `limit` (default up to 20). Loaded-radio caches and bounded local physical-egress history. |
| `get_radio_capabilities` | Optional exact loaded `radio_id` and `limit` (default up to 20). Implemented backend fields, configuration bounds, declared limits and retained device-feature advertisements, without a probe. |
| `get_sensor_readings` | Optional `names` list and `limit` (default up to 50). Cached sensor values with their original observation times; no polling or package installation. |
| `get_neighbor_links` | Optional `active_within_seconds` (default 90, range 0–604800) and `limit` (default up to 50). Observed links; active means recent, not proven reachable. Inactive rows remain available. |
| `query_packets` | Optional aware RFC3339 `start_time`/`end_time`, `packet_type` (0–15), `route` (0–3), exact `packet_hash`, `limit` (default up to 50) and `before`. Metadata only; no payload bodies or decrypted content. |
| `get_traffic_summary` | A supported `hours` window or an explicit `start_time`/`end_time` pair, optionally `bucket_seconds`. Coherent observed traffic aggregates, not a delivery/loss measurement. |

### Packet queries and continuation

Use timezone-aware RFC3339 times, for example `2026-12-01T12:00:00Z`. Windows are
half-open **`[start,end)`** and must fit the configured history limit.
The hour limit bounds the **width of the requested interval**, not the age of its
oldest date; older retained history can be queried in bounded windows. Omitted
packet/diagnostic bounds default to the last hour. Packet hashes
match the stored value exactly and case-sensitively; do not normalize them.

For a small initial metadata request, the arguments can be:

```json
{
  "limit": 20
}
```

When `truncated` is true, use the **returned `data.window` bounds**, repeat the same
filters, and set `before` to the last visible row's `{timestamp, id}`. Both time
bounds are required on continuation. Do not start a fresh moving default window
for each page or use a timestamp alone: multiple rows can share it. Retain the
returned fractional-second timestamp and exact row ID. Stop when the bounded
request is satisfied; MCP is not an unbounded database-export interface. If even
one row cannot fit the response budget, the tool returns `response_too_large`.

### Traffic windows and buckets

Rolling `hours` accepts **1, 6, 24, 48 or 168**, not arbitrary day counts. Explicit
time bounds are an alternative to the rolling window; do not send both forms.
For example, these arguments request one hour of counts in five-minute buckets:

```json
{
  "hours": 1,
  "bucket_seconds": 300
}
```

Buckets start at the selected window's start, arrive oldest first and omit empty
buckets. Choose a width that fits the configured row limit. Local TX counts do
not prove remote delivery; packets not locally transmitted are not proven lost.
These are **radio packet** aggregates, not the dashboard's network/MQTT byte-usage
history or carrier billing totals.

## Explicit control tools

Inspect current settings and obtain approval for the intended action. Use native
typed tools, not a shell, raw-YAML editor or owner-REST workaround.

| Tool | Input | Effect to verify |
| --- | --- | --- |
| `set_repeater_mode` | `mode`: `forward`, `monitor` or `no_tx` | Persists and requests live application. `monitor` stops forwarding but still permits local TX; `no_tx` blocks Repeater TX, not physical hardware access. Read back saved and effective mode. |
| `update_repeater_settings` | Nonempty `settings` patch | Allowlisted node/location/hop/advert changes; inspect saved and applied separately. |
| `update_radio_settings` | Nonempty RF `settings`, optional `radio_id`; null/omitted selects the current default | Saves RF for **restart**, not live retuning. Inspect IDs before selection. |
| `set_duty_cycle` | Nonempty `settings` with `enforcement_enabled` and/or `max_airtime_percent` | Persists/requests application through the normal configuration manager. Do not disable enforcement or exceed local limits merely because input validates. |
| `send_advert` | `mode`: `direct` or `flood` | One advert through the normal send path; reports local acceptance, not delivery. Consumes RF airtime when admitted. |
| `restart_repeater` | No arguments | Uses the installation's restart scheduler. Reconnect and verify a new healthy process; scheduling/disconnection alone is not completion. |
| `apply_radio_changes` | Current `expected_revision` and the same complete `operations` reviewed in preview | One validated saved radio/default/fabric transaction, **restart-required**. Does not change live routing or restart automatically. |

The node patch permits only `node_name` (up to 31 UTF-8 bytes), `owner_info` (up to
1024 UTF-8 bytes), `latitude`, `longitude`, `max_flood_hops`, `send_advert_interval_hours`,
`advert_interval_minutes` and `direct_advert_interval_hours`. Empty, null or
unknown fields are refused. These are public node fields, not owner credentials.
Advert intervals are zero (disabled) or their supported minimum through maximum:
`send_advert_interval_hours` **3–168**, `advert_interval_minutes` **1–10080** and
`direct_advert_interval_hours` **1–168**. The domain can therefore reject a value
inside a broader advertised numeric schema.

The older RF patch permits `frequency` and `bandwidth` in **Hz**,
`spreading_factor` and `coding_rate` as integers, and `tx_power` in **dBm**.
The typed radio-batch
RF definition also permits `preamble_length` and `sync_word`. MCP input bounds
are not a hardware compatibility or regulatory approval statement: inspect
capabilities, the exact device and regional rules first.
Bandwidth must be one of **7800, 10400, 15600, 20800, 31250, 41700, 62500,
125000, 250000 or 500000 Hz**, not any arbitrary integer between the endpoints.

## Radio topology: inspect → preview → save → verify

1. Call `get_radio_configuration`. `saved` is read afresh from the authoritative
   file. `loaded` is a daemon configuration snapshot with an explicit
   `loaded_basis`, **not independent hardware/RF readback**. Preserve its opaque
   `revision`; do not decode it or reuse it after a restart.
2. Construct a bounded typed `operations` batch from the advertised schema. Call
   `preview_radio_changes`; both grants may preview. Review complete resulting
   IDs, default, RF settings, fabric behavior, changed fields and restart needs.
   Preview validates configuration relationships, not wiring, credentials or RF.
3. With operator approval and an actual write grant, call `apply_radio_changes`
   with **the identical batch** and the preview's `revision` as
   `expected_revision`. The file is reread and the batch revalidated. A stale
   revision returns `configuration_changed`, not permission to overwrite another
   editor. Inspect and preview again before a new intentional attempt.
4. Read `get_radio_configuration` again. Confirm the desired save and pending
   restart without claiming the running radio changed.
5. Only when authorized, request a restart. Reconnect and compare fresh saved
   versus loaded IDs, default, fabric and RF definitions. Check status and
   cached diagnostics separately; do not send an advert to test onboarding.

A batch has **1–16 operations**, with at most **32 radios** accepted by this MCP
inspection/edit interface. That is an interface safety bound, not certification
of a 32-radio physical installation or a new basic-Repeater radio limit.

| `action` | Required fields and behavior |
| --- | --- |
| `add` | New `id`, `radio_type` and matching effective transport/hardware fields. Types: `sx1262`, `sx1262_ch341`, `kiss`, `modem_tcp`, `modem_usb`, `none`. RF can inherit existing defaults; SX1262 still needs a complete effective definition including preamble. New TCP entries do not implicitly inherit a token. |
| `remove` | Existing `id`. The final radio cannot be removed; removing the default requires selecting another in the same batch. |
| `rename` | Existing `id`, `new_id`. Updates configured ID/default aliases, not historical packet/egress IDs. |
| `update` | Existing `id`, nonempty `radio` RF patch. Preserves another radio's effective settings against accidental inherited-default changes. |
| `set_default` | Existing `id`. Selects the configured default. |
| `configure_fabric` | Nonempty `settings`: `tx_mode` (`default`, `sticky`, `bridge`), `repeat_on_ingress` and/or `origin_tx` (`default`, `all`). Final topology must satisfy the factory rules. |
| `restore_loaded` | Must be the **sole** operation. Discards pending radio-owned saved settings by restoring the loaded definition, preserving unrelated saved settings. |

Use IDs exactly as returned: they are case-sensitive, not labels to trim,
renumber or guess. Domain validation also rejects blank/control-character IDs
and IDs exceeding 128 UTF-8 bytes even if the schema's character count fits.
Duplicate IDs/endpoints, conflicting ID aliases, unknown
defaults and invalid whole-fabric combinations are rejected. Definition-level
endpoint checks cannot prove that two different hostnames/device aliases do not
refer to one physical device. Ordinary bridge is not all-sector fan-out; see
[Multiple Radios and Sector Antennas](/projects/openhop-repeater/multi-radio/)
for the exactly-two-radio ingress-repeat/originated-all restrictions.

`restore_loaded` is **not a historical backup, package rollback or host-recovery
facility**. After restart, the newly loaded definition becomes the basis. New
connection/hardware definitions use explicit replacement; `update` does not hide
an arbitrary transport rewrite inside an RF patch.

### Reuse TCP credentials without retrieving them

`get_radio_configuration.data.connections` offers supported saved TCP sources as
an opaque `ref`, endpoint metadata and `credential_present`, never the secret.
For a new `modem_tcp` entry, use a freshly discovered `connection_ref` when reusing
that stored connection. It is bound to the validated host/TCP port; substituting
a destination returns `credential_endpoint_mismatch`. Stale or incompatible
references return `invalid_connection_reference`.

References are process-local and can change after restart/credential rotation;
rediscover rather than construct them. A source does not prove the device will
accept its credential. Modem **sensor HTTP Basic passwords are not TCP-radio
tokens**. MCP does not install new secrets; use the owner's secure interface for
new credentials.

### Pending changes and other editors

While a native radio change is pending, unrelated saves preserve the saved
radio definition without publishing it into live routing. Conflicting owner
RF/CAD/front-end edits and radio-bearing configuration imports return HTTP `409`
with `pending_radio_configuration`. Complete the controlled restart or deliberately
preview/apply `restore_loaded` before another radio edit. Mode/duty controls and
unrelated settings can remain available.

Writes use the existing atomic configuration writer. YAML comments/formatting
may change. Its shared lock coordinates cooperating writers **inside the
process**, not arbitrary external file editors; avoid concurrent manual edits.
`save_unconfirmed` with `saved: true` means persistence happened but confirmation
failed. Read fresh state; do not replay the batch automatically.

## Diagnostics and capabilities: what they prove

`get_radio_diagnostics` selects loaded dispatcher radio IDs, not pending desired
IDs, with labelled boot-metadata fallback. It uses cached scalar observations
and a bounded read-only SQLite history query, **not modem commands or hardware
property probes**. Selection is capped at 64 radio rows and the normal row/byte
limits; physical-egress aggregation reads at most 10,000 matching records.

- Missing readiness/authentication/timestamps remain unknown. A TCP socket object
  is not proof of connection or successful authentication.
- Accepted noise-floor samples retain observation time and age; a failed poll
  leaves the old time intact. Legacy scalar caches can have unknown age.
- Reasons such as `reconnecting`, `transport_closed`, `link_degraded` and
  `initialization_incomplete` describe current cached state, **not a last-error
  log**. Raw exceptions, logs and credentials are excluded.
- Physical-egress counts cover recorded local attempts/success/failure/unknown.
  Truncated counts are labelled `latest-bounded-rows`/`counts_complete: false`,
  not full-window totals. Single-radio/older paths can have no such rows.
- Retired/unattributed IDs are not assigned to current radios; renaming does not
  rewrite history. Zero/missing stored LBT values can be ambiguous; nonzero
  values are lower bounds, not a complete contention measurement.

`get_radio_capabilities` reports the **loaded implementation's** applied versus
configuration-only fields, `legacy_update_fields`, new-definition fields and
restart requirements. Application input bounds are separate from a driver's
explicitly declared chip ceiling and actual device/regional limits. External PA
output is not a chip-power setting. Unknown/Null drivers do not inherit capability
claims merely from desired YAML.

Cached AGC/FEM/boosted-RX advertisements distinguish `supported`,
`not_advertised`, `not_implemented` and `unknown`; retained bits do not prove a
current link. An encoding range is not tested hardware support.
`mcp_write_exposed: false` means discovery has **not** introduced a control for
that feature. Capabilities never grant additional write authority.

## Implementation references

- [Registered tools and strict arguments](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/tools.py)
- [Typed radio operations](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/radio_schemas.py)
- [Radio transaction and pending-state implementation](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/radio_configuration.py)
- [Diagnostics](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/diagnostics.py) and [capabilities](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/capabilities.py)
