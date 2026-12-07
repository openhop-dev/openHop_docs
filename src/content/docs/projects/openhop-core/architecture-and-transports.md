---
title: Architecture and Transports
description: Understand the protocol, node, companion, and hardware layers in openHop Core.
sidebar:
  order: 3
---

openHop Core separates MeshCore wire compatibility from application behavior and
physical transport. Choose the highest-level layer that fits your application.

## Layered architecture

| Layer | Main package | Responsibility |
| --- | --- | --- |
| Protocol | `openhop_core.protocol` | Packets, builders, routing fields, identities, cryptography, transport keys, and filtering |
| Node | `openhop_core.node` | Radio dispatch, serialized transmission, receive handlers, acknowledgements, and lifecycle |
| RF Fabric | `openhop_core.rf_fabric` | Optional one-or-many-radio ingress, reception metadata, and a legacy-compatible radio facade |
| Companion | `openhop_core.companion` | Contacts, channels, queues, messaging, adverts, paths, telemetry, and companion frame protocol |
| Hardware | `openhop_core.hardware` | Direct SPI, serial, USB, TCP, and WebSocket radio implementations |

`MeshNode` is intentionally a thin transport layer. Application-level contact
lookup, message construction, response correlation, and persistence belong in the
companion layer or in your application.

`RFFabric`, `FabricRadio`, `RFIngress`, and `RadioReception` provide an optional
coordination layer for applications that need one or more radios while retaining
the existing `LoRaRadio` boundary. Each physical reception produces one ingress;
Dispatcher handles cross-radio deduplication. Transmission selects one explicit,
policy-selected, or default endpoint rather than automatically fanning out to
every radio. Applications that need only one radio can keep using the normal
hardware backend directly.

### Ingress-aware transmit selection

An explicit `radio_id` wins over the RF Fabric TX selector; a selector result of
`None` falls back to the default endpoint. Legacy `selector(data)` callbacks remain
supported. To use ingress context, explicitly name a keyword-capable parameter:
`selector(data, *, rx_radio_id=None)`. Merely accepting `**kwargs` or adding an
unrelated optional positional parameter does not opt in.

`rx_radio_id` describes this packet's ingress (or is `None` for locally originated
or unknown ingress), not whichever radio received most recently. Use it rather
than mutable `last_rx_radio_id` for delayed forwarding decisions. The dispatcher
captures ingress at receive-callback entry and passes packet context to compatible
send/selection methods. Selection still sends through one endpoint, not all radios.

Source: [RF Fabric selection](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/rf_fabric/fabric.py)
and [dispatcher ingress/send handling](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/node/dispatcher.py).

### RF Fabric support limits

Fabric coordinates receive callbacks; it does not validate board compatibility,
retune all endpoints, or provide automatic failover, diversity combining, or
parallel transmission. Use unique IDs and distinct device resources. The
`FabricRadio` constructor arms registered callbacks immediately; initialize each
physical backend deliberately and keep one receive owner per device.

Unrecognized explicit/selected IDs raise `KeyError`; an empty fabric cannot send.
The first registered radio is the default unless changed. Attribute/configuration
pass-through and `wait_for_rx()` use the default endpoint, not an aggregate.
Dispatcher TX serialization still applies across the facade. Health checks visit
each registered endpoint, but do not automatically change the TX selection.

Structured ingress callbacks run at a synchronous radio edge: use a synchronous
callback that queues bounded work. Fabric does not await a returned coroutine.
`disarm()`/`unregister_radio()` detach callbacks, not physical device resources;
the application must clean up every backend it created.

## Radio contract

Radio implementations follow the `LoRaRadio` interface. They initialize the
transport, send bytes asynchronously, arm receive callbacks or waits, expose signal
metadata, and enter a low-power state when supported.

A successful `send()` returns a metadata mapping, which may be empty. `None`
indicates failure. Custom backends must preserve that distinction so the dispatcher
does not report successful transmissions as failed.

## Supported backend families

| Backend | Typical class | Install extra | Connection |
| --- | --- | --- | --- |
| Direct SX1262 | `SX1262Radio` | `hardware` | Linux SPI and GPIO |
| KISS TNC | `KissSerialWrapper` | `hardware` | Serial |
| MeshCore KISS modem | `KissModemWrapper` | `hardware` | Serial |
| openHop Modem USB | `USBLoRaRadio` | `hardware` | USB serial |
| openHop Modem TCP | `TCPLoRaRadio` | base package; no optional transport extra | TCP/IP |
| WebSocket radio | `WsRadio` | `websocket` | WebSocket (experimental) |

The canonical transport identifiers are `modem_usb` and `modem_tcp`. Preferred
TCP environment variables are `MODEM_TCP_HOST`, `MODEM_TCP_PORT`,
`MODEM_TCP_TOKEN`, and `MODEM_TCP_CONNECT_TIMEOUT`; matching `PYMC_TCP_*` names
remain compatibility fallbacks. The identifiers `pymc_usb` and `pymc_tcp` are
compatibility aliases, not preferred examples.

The current `WsRadio` implementation does not yet satisfy every dispatcher
success-return expectation, so do not present it as a drop-in production backend
without application-level verification.

### Optional modem RF controls

`KissModemWrapper`, `USBLoRaRadio`, and `TCPLoRaRadio` accept the optional
`radio_config` keys `agc_reset_interval_seconds`, `fem_rx_gain`, `fem_tx_gain`,
and `rx_boosted_gain`. Omitted keys preserve modem defaults. The host reapplies
saved settings after reconnect; `applied_hardware_config` records settings
confirmed on the current link.

Check `supports_agc_reset_control()`, `supports_fem_rx_gain()`,
`supports_fem_tx_gain()`, and `supports_rx_boosted_gain()` before applying
controls. Use `set_agc_reset_interval()`, `set_fem_state()`, or
`set_rx_boosted_gain()` and check their returned effective state. External FEM
RX gain and the radio chip's boosted RX gain are separate controls. Validate
board and legal power limits before changing FEM TX gain.

USB/TCP frame modems preserve whole-second AGC intervals; KISS rounds down to
four-second steps. See [KISS RF controls](/projects/openhop-core/kiss-modem-protocol/#optional-rf-controls)
and the [USB/TCP shared implementation](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/hardware/frame_rf_frontend.py)
for transport-specific behavior and capability queries.

### Keep the three frame protocols separate

- MeshCore KISS modem serial uses escaped `0xC0` delimiters and SetHardware
  commands; the generic KISS wrapper does not imply those extensions.
- openHop Modem USB/TCP uses `0xAA | command | length_u16_le | payload | CRC16`.
  CRC-16/CCITT-FALSE covers command, length, and payload, not the sync byte.
  The framing length is 16-bit, but the modem LoRa payload limit is 255 bytes.
- The [companion TCP server](/projects/openhop-core/companion-frame-server/) is
  a client-facing protocol with directional prefixes and a 16-bit length; it
  is neither a raw modem socket nor KISS.

Do not connect a companion client to a modem port merely because both use TCP.
Wire definitions: [modem protocol constants](https://github.com/openhop-dev/openhop_core/blob/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/hardware/protocol_constants.py).

## Lifecycle ownership

`MeshNode.start()` blocks in the dispatcher until `stop()` is called. Run it in an
async task when the application needs to do other work. Calling `node.stop()` stops
the dispatcher and disarms receive handling, but the caller still owns the radio's
shutdown and cleanup.

The companion layer offers a higher-level lifecycle. `CompanionRadio` owns a
`MeshNode` and starts its dispatcher internally; `CompanionBridge` shares an
existing dispatcher through a packet-injection callback.

## Hardware safety

Examples and constructors can open serial ports, GPIO chips, SPI devices, network
connections, and transmit RF. Before running one:

1. Match the backend to the actual device and board revision.
2. Verify GPIO numbering, SPI bus/chip select, TCXO, and RF-switch requirements.
3. Match frequency, bandwidth, spreading factor, coding rate, preamble, and sync
   settings with the mesh.
4. Attach an antenna suitable for the configured band.
5. Follow regional frequency, duty-cycle, and transmit-power limits.

Do not treat example frequencies or pin maps as universal presets.

## Related resources

- [Quick Start](/projects/openhop-core/quick-start/)
- [Node Usage](/projects/openhop-core/node-usage/)
- [Companion Applications](/projects/openhop-core/companion-applications/)
- [Direct SX1262 Hardware Setup](/projects/openhop-core/direct-sx1262-hardware/)
- [MeshCore KISS Modem Protocol Compatibility](/projects/openhop-core/kiss-modem-protocol/)
- [API Reference](/projects/openhop-core/api-reference/)
- [openHop Repeater Hardware Setup](/projects/openhop-repeater/hardware-setup/)
- [Source hardware package](https://github.com/openhop-dev/openhop_core/tree/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33/src/openhop_core/hardware)
