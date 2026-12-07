---
title: Companion Recipes
description: Apply CompanionRadio and CompanionBridge to chat, gateways, diagnostics, channels, and frame-server integrations.
sidebar:
  order: 11
---

These recipes map the use cases from the legacy Core companion guide onto the current
companion classes. They are architecture patterns, not copy-and-run radio presets.
Initialize and verify a transport first, then apply the lifecycle in
[Companion Applications](/projects/openhop-core/companion-applications/).

## Chat application

Use `CompanionRadio` when the application owns its radio. Register callbacks before
startup, load contacts/channels from application storage, then start the companion.

Typical operations:

- `advertise()` to announce the node;
- `send_text_message()` for direct messages;
- `send_channel_message()` or `send_channel_data()` for channels;
- message/channel callbacks for received traffic and confirmations;
- `sync_next_message()` for queued offline messages.

Persist identity, contacts, channels, preferences, and messages explicitly. The base
stores are in memory and persistence hooks are no-ops until the application implements
them.

### Send results and CLI text

In Core v1.1.4, `send_text_message()`, `send_channel_message()`, and
`send_raw_packet(priority, packet_bytes)` return `SentResult`. Check `.success`
or use the result's truthiness. Raw-packet parse failures use
`error="illegal_arg"` and send failures use `error="send_failed"`. Text and channel
results include `.packet_hash` when the packet was built; the hash is bytes and
can be displayed with `.hex()`. A hash identifies the packet, not successful
delivery.

Both `TXT_TYPE_CLI_DATA` and `TXT_TYPE_CLI_COMMAND` bypass delivery-ACK waiting in
`send_text_message()` and report `expected_ack=0`. Do not wait for a normal text
ACK for a CLI operation. `send_repeater_command()` defaults to `TXT_TYPE_CLI_DATA`
for older repeater compatibility; use its `txt_type=TXT_TYPE_CLI_COMMAND` option
when addressing a newer companion that requires explicit command messages.
Replies still use CLI_DATA. At the low-level node layer, `TextMessageHandler`
delivers CLI_COMMAND (`3`) to the application without executing it. The companion
layer adds privileged execution: a known contact with `CONTACT_FLAG_REMOTE_CLI`
(`0x10`) set runs the companion CLI through `run_cli_command()` instead of entering
the normal message queue or firing `message_event`. Other senders' CLI_COMMAND
messages remain ordinary queued/callback messages. Grant that contact flag only to
trusted operators; it authorizes command execution, not just message delivery.
Nonempty command replies are sent asynchronously as CLI_DATA without delivery-ACK
waiting, using a known direct path or the companion's flood scope. Stopping the
companion cancels delayed remote replies.

Source: [companion message processing](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/companion/base_events.py).

Source: [current send operations](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/companion/base_send.py).

## Sensor or automation gateway

A gateway can use `CompanionRadio` to discover contacts and issue telemetry or binary
requests. Keep polling bounded and asynchronous:

1. maintain an application-owned contact allow-list;
2. schedule requests with per-device timeouts and backoff;
3. correlate responses through companion callbacks/results;
4. persist only the fields required by the application;
5. avoid flooding the mesh with synchronized polling bursts.

Telemetry may contain location or environmental data. Apply retention and access
controls before forwarding it to MQTT, databases, or external APIs.

## Repeater-hosted companion

Use `CompanionBridge` when another service already owns the radio and dispatcher. Feed
received packets into `process_received_packet()` and provide a packet-injection
callback for outbound companion traffic.

Do not create another radio receive loop. The host and bridge must agree on:

- contact/channel stores and identity ownership;
- outbound packet serialization;
- ACK and response callbacks;
- path updates and flood-copy observations;
- host-supported radio/tuning mutations;
- startup and shutdown ordering.

Avoid delivering the same packet through both a dispatcher subscriber and a manual
bridge path; that produces doubled messages and callbacks.

## Companion frame service

Wrap a bridge with `CompanionFrameServer` when standard companion clients need a TCP
frame protocol:

```python
server = CompanionFrameServer(
    bridge,
    companion_hash,
    device_model="openHop-Companion",
    bind_address="127.0.0.1",
    port=5000,
)
await server.start()
```

The frame server accepts one active client and provides no automatic durable storage,
TLS, or user authentication. Read
[Companion Frame Server](/projects/openhop-core/companion-frame-server/) before
binding beyond loopback.

## Network diagnostics

Use path discovery and trace methods through the companion API rather than manually
parsing response packets. Register response callbacks first, keep request tags scoped
to the initiating component, and handle timeouts as normal network outcomes.

Diagnostics transmit mesh traffic. Rate-limit repeated probes, avoid synchronized
fleet-wide tests, and do not present one path observation as a permanent route.

## Group chat and channels

Channels are indexed records with a name and secret. The channel secret is security
material and also participates in channel identification/decryption.

- load channel records before receiving channel traffic;
- avoid logging or embedding real secrets in examples;
- handle channel message and binary-data events separately;
- persist changes after successful updates;
- consider collision handling when looking up channels by a short hash.

Removing a local channel does not revoke data already shared with other members.
Rotate and redistribute secrets when membership changes require it.

## Contacts and paths

The contact store supports lookup, add/update, removal, import/export, transient
contacts, and capacity handling. The path cache records recent advertisement paths.

Application policy should decide:

- which advert types are auto-added;
- maximum hops for automatic additions;
- whether a full store rejects or overwrites entries;
- when learned paths expire or are reset;
- which contacts are persisted.

Transient anonymous-request contacts are intentionally not durable frame-server
contacts.

## Callbacks

Current callback families include:

- direct messages, channel messages, and channel data;
- adverts, node discovery, and contact path changes;
- outgoing text messages and send confirmations;
- trace, login, telemetry, status, and binary responses;
- raw data/RX logging;
- contact deletion/capacity and channel updates.

Callbacks can be synchronous or awaitable through the companion callback layer. Keep
them fast, isolate failures, and hand database/network work to bounded queues.
Registration through `add_push_callback(event_name, callback)` is idempotent.
Use `remove_push_callback(event_name, callback)` to retract only subscriptions
owned by the component being stopped. `clear_push_callbacks()` removes every
subscriber, including other applications, SSE streams, or plugins sharing the
companion; reserve it for whole-companion teardown.

`on_message_sent(callback)` receives one `SentMessageEvent` for an outgoing
non-CLI direct text or channel text message. It fires after packet construction,
before awaiting the transport, so it also reports sends that later fail. Use it
to record outgoing history, not as delivery confirmation. Direct events carry
`recipient_key` and `expected_ack`; channel events carry `channel_idx`. Both
include `packet_hash` as bytes. CLI text and channel binary data do not emit this
event; `send_confirmed` remains the separate acknowledgement notification.

Source: [callback ownership](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/companion/base_callbacks.py).

## Preferences, scope, and radio controls

Companion preferences cover advert identity/location, auto-add policy, path hash mode,
flood/default scope, tuning, custom variables, and other device behavior. Some radio
mutations are available only when the selected transport or bridge host supports
them.

Check capability methods before changing frequency, modulation, TX power, or client
repeat behavior. Validate region, hardware, antenna, and mesh compatibility in the
host application.

Companion-originated flood requests, including a forced-flood retry after a
direct-path failure, use the companion's own scope policy. They are not forced
unscoped merely because they are retries; a bridge's host must not overwrite the
companion's resolved region decision.

### Per-message channel scope

Both companion classes support
`send_channel_message(channel_idx, text, timestamp=None, *, flood_scope_key=None)`
returning `SentResult`. A supplied key must be exactly 16 bytes and not all zeros; malformed keys raise
`ValueError` before packet construction rather than returning a failed
`SentResult`. The key is attached to that packet alone and does not change
preferences,
transient scope, the sticky unscoped flag, or dispatcher defaults. Concurrent sends
can therefore use different keys safely.

```python
from openhop_core.protocol import get_auto_key_for

sent = await companion.send_channel_message(
    1, "hello", flood_scope_key=get_auto_key_for("#USA")
)
if not sent.success:
    # Handle the failed send.
    ...
```

Region names are case-sensitive: `#USA` and `#usa` produce different keys. With
`None`, the existing resolution remains force-unscoped, transient override,
persisted default, then plain flood. Omitting the key does **not** force unscoped
when a scope is configured, and an all-zero override is rejected. There is no
per-message force-unscoped option; changing sticky unscoped state affects other
sends.

Source: [send implementation](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/companion/base_send.py)
and [complete OHREG2 frame extension contract](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/docs/openhop-frame-extensions.md).

## Models

The current public data models include:

| Model | Role |
| --- | --- |
| `Contact` | Identity, name/type, paths, timestamps, and routing metadata |
| `Channel` | Indexed channel name and secret |
| `NodePrefs` | Companion configuration/preferences |
| `SentResult` | Success, route mode, expected ACK/tag, timeout hint, and optional packet hash |
| `SentMessageEvent` | Outgoing text and recipient/channel metadata, emitted before transport |
| `QueuedMessage` | Offline message queue entry |
| `AdvertPath` | Recently observed advertisement path |
| `PacketStats` | Packet counters |
| `MessageEvent`, `ChannelMessageEvent`, `ChannelDataEvent` | Structured callback payloads |

Inspect the pinned
[`models.py`](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/companion/models.py)
for exact fields. Do not serialize object internals as a stable external schema unless
the application owns and versions that schema.

## Related guides

- [Companion Applications](/projects/openhop-core/companion-applications/)
- [Companion Frame Server](/projects/openhop-core/companion-frame-server/)
- [API Reference](/projects/openhop-core/api-reference/#companion-apis)
- [Node Usage](/projects/openhop-core/node-usage/)
- [Protocol API](/projects/openhop-core/protocol-api/)
