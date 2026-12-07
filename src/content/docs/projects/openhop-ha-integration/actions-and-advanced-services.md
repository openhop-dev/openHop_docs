---
title: Actions and Advanced Services
description: Advanced Home Assistant service actions exposed by the integration.
sidebar:
  order: 6
---

The integration exposes advanced service actions under the `pymc_repeater` domain.

Home Assistant labels these as actions. The compatibility service domain remains
`pymc_repeater`; preserving it keeps existing automations working.

## Radio, room, and database actions

- `ping_neighbor`
- `room_post_message`
- `room_messages_clear`
- `db_purge`
- `update_radio_config`
- `update_mqtt_config`
- `send_advert`
- `publish_neighbors` (schedule an MQTT neighbor-publication cycle)

## CAD calibration actions

- `cad_calibration_start`
- `cad_calibration_stop`
- `cad_manual_check`
- `save_cad_settings`

## Companion actions

- `companion_send_text`
- `companion_send_channel_message`
- `companion_login`
- `companion_request_status`
- `companion_request_telemetry`
- `companion_send_command`
- `companion_reset_path`
- `companion_set_advert_name`
- `companion_set_advert_location`

## Drill-down actions with response data

- `get_broker_presets`
- `get_logs`
- `get_recent_packets`
- `get_filtered_packets`
- `get_packet_by_hash`
- `get_neighbor_links`
- `get_neighbor_link_history`
- `get_neighbor_scopes` (read stored scopes)
- `query_neighbor_scopes` (query one zero-hop neighbor over RF)
- `get_adverts_by_contact_type`
- `get_adverts_count_by_contact_type`
- `get_acl_clients`
- `remove_acl_client`
- `get_room_messages`
- `get_room_clients`
- `delete_room_message` (optional response; destructive)
- `get_radio_packet_rates`
- `get_noise_floor_stats`
- `get_crc_error_count`
- `get_companion_stats` (local diagnostics, not a remote RF status request)
- `get_lbt_diagnostics`

## Plugin, sensor, and ACL management

Current **main** also provides these explicit actions:

| Area | Actions | Important behavior |
| --- | --- | --- |
| Plugin catalogue | `get_plugin_catalogue`, `install_catalogue_plugin` | Read approved catalogue metadata or explicitly install an approved wheel |
| Plugin lifecycle | `enable_plugin`, `disable_plugin`, `start_plugin`, `stop_plugin`, `restart_plugin`, `uninstall_plugin` | Start/stop differs from persistent enable/disable; uninstall defaults to `delete_data: false` |
| Plugin upgrades | `check_plugin_updates`, `update_plugin`, `update_all_plugins` | Catalogue provenance controls eligibility; no automatic schedule |
| Plugin settings | `get_plugin_settings`, `update_plugin_settings` | Full replacement `config` object, not a partial patch; optional restart defaults false |
| External sensors | `get_sensor_types`, `get_sensor_configuration`, `update_sensor_configuration` | Full sensor-section replacement; a separate Repeater restart applies saved changes |
| ACLs | `set_acl_permissions`, `get_acl_clients`, `remove_acl_client` | Scope by identity; permission byte 1–255 with low two bits nonzero (1 read-only, 2 read-write, 3 admin) |

Plugin actions and sensor-management actions require a response. ACL writes support
optional responses. Omitting both identity name and hash when removing an ACL
client retains the legacy **all-ACL** scope: select the intended identity.
A returned room ACL `persisted: false` must not be reported as durable.

Plugin writes share fail-fast admission per integration client. If completion is
unknown, a conflict occurs, or the response is lost, do **not** blindly retry.
Inspect actual Repeater state and reconcile it, then reload the HA entry to clear
the local write quarantine. A timeout or HA cancellation does not cancel a remote
operation; plugin HTTP requests can wait up to 930 seconds.

Configuration responses and inputs can enter HA traces. Reads redact common
credential keys by default, not every possible plugin secret. Plugin settings
have no placeholder-preservation protocol: do not submit `[REDACTED]` or sensor
password masks. Sensor edits instead preserve backend `*****` password masks and
`_original_name` hints, and require all of `enabled`, `poll_interval_seconds`,
`auto_install_packages`, and `definitions`. See the [source management contracts](https://github.com/openhop-dev/openHop-HA-Integration/blob/8207a9ff3303861768d93d234015ac609a9510b8/docs/management-actions.md).

## Current response and targeting options

- `companion_request_status` and `companion_request_telemetry` accept optional
  `response_variable` support. Calls without a requested response still work.
  Returned backend dictionaries are unwrapped; other result shapes are wrapped
  under `result`. Results do not enter normal polling or entity attributes.
- `get_neighbor_link_history` accepts optional integer `bucket_seconds`, minimum
  60. Omit it for the legacy raw `rows` response. Include it for `buckets`,
  `bucket_seconds`, and bucket `count`; `limit` then caps buckets. The backend
  must support bucketed history: there is no silent fallback to raw rows.
  `bucket_seconds` is 60–86400, `path_hash_size` 1–3, `hours` 1–168, and `limit`
  1–5000. Optional `radio_id` selects a radio; `by_radio: true` requires buckets.
- `get_lbt_diagnostics` accepts `hours` 1–168, optional `bucket_seconds` 60–3600,
  and `severe_attempt_threshold` 2–16; it has **no `radio_id` filter**.
  `get_companion_stats` selects `core`, `radio`, or `packets` (default), with an
  optional `companion_name`.
- The raw `update_radio_config` payload supports `radio_id` for multi-radio
  targeting and `direct_advert_interval_hours`. `update_mqtt_config` accepts the
  backend's custom `base_topic` and neighbor-publisher settings.
- Ping reply waits are bounded to 1–60 seconds; companion status/telemetry waits
  to 1–120 seconds. HTTP budgets include a finite margin beyond the RF wait.
  Explicit companion `sent: false` is surfaced as an action error, even inside a
  successful response envelope; older responses omitting `sent` remain supported.

Use **Developer tools → Actions** for required identifiers and current schemas.
This tracks integration main
[`8207a9f` action registration](https://github.com/openhop-dev/openHop-HA-Integration/blob/8207a9ff3303861768d93d234015ac609a9510b8/custom_components/pymc_repeater/__init__.py)
and [HTTP client](https://github.com/openhop-dev/openHop-HA-Integration/blob/8207a9ff3303861768d93d234015ac609a9510b8/custom_components/pymc_repeater/api.py).
Backend support depends on the installed image. For radio IDs and targeting, see
[Multi-radio](/projects/openhop-repeater/multi-radio/).

## Multi-repeater setups

If you have more than one openHop Repeater config entry in Home Assistant, use `config_entry_id` when calling actions so the integration knows which repeater to target.

## Response example

In a script or automation, `response_variable` belongs beside `data`, not inside it:

```yaml
service: pymc_repeater.get_companion_stats
data:
  config_entry_id: YOUR_CONFIG_ENTRY_ID
  type: packets
response_variable: companion_stats
```

This requests local diagnostics without RF transmission. Do not substitute
`companion_request_status`, which sends an RF request. `cad_manual_check` also
requires a response; CAD start/stop/save do not. The response requirement is set
by action registration, not by whether a backend happens to return JSON.

## Response and safety notes

Actions that return histories or diagnostics place their payload in the action
response. Use Home Assistant's action-response support when calling them from a
script or automation.

Some actions transmit RF, change radio/MQTT settings, alter CAD calibration,
remove ACL/message data, purge databases, or install updates. Treat them as live
administrative operations—not harmless connectivity tests. Review the action's
current fields in **Developer tools → Actions** before calling it.

## Related

- [Setup in Home Assistant](/projects/openhop-ha-integration/setup-in-home-assistant/)
