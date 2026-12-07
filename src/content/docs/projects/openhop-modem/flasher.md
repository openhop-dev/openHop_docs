---
title: Firmware Flasher
description: Flash, update, and recover openHop Modem devices with platform-specific firmware assets.
---

The **openHop MeshCore Flasher** flashes supported modem firmware locally in your browser. The browser talks directly to the device; a small same-origin release-discovery service supplies the catalogue, not a remote flashing server.

Open [flasher.openhop.dev](https://flasher.openhop.dev/). Its [audited source](https://github.com/openhop-dev/openHop-Modem-Flasher/tree/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e) is separate from modem firmware. This guide describes those source capabilities, not independent proof of the currently deployed site or a particular release's assets.

## Browser requirements

Use desktop Chrome or Edge with Web Serial, a USB data cable, and permission to access the port. HTTPS is required outside loopback development. Close Repeater, terminal monitors, and other applications holding the serial port before flashing.

Android Chromium has a WebUSB serial polyfill for some USB CDC ACM devices; it is not universal USB-serial support or a hardware-compatibility guarantee. Firefox, Safari, and iOS are not implied to work. Use desktop Web Serial or the board's supported manual tool when browser/driver support is missing.

## Firmware source

The catalogue selects **published stable release tags**, newest eligible semantic version first. `main` is an internal file-layout template, not a selectable branch build. Successful discovery is cached for 15 minutes; configured fallback tags are used on discovery failure. A fallback entry is not proof that all remote assets exist. Devices with no eligible releases are hidden.

In the audited flasher configuration, EtherMesh-1W and ESP32-P4 Nano require **v1.4.2 or newer** for their silicon metadata contract; LilyGO T-Beam 1W requires **v1.4.0 or newer**. These are compatibility floors, not a claim that a release has been published or the public site updated. Do not bypass an absent release by substituting `main` or an older P4 bundle.

Obtain matching assets from [modem releases](https://github.com/openhop-dev/openhop_modem/releases). Release distribution packages are named `openhop-modem-<environment>-<tag>.zip`; extract them first. An outer distribution ZIP is **not** the inner nRF52 DFU `firmware.zip`.

| File | Used for |
| --- | --- |
| `firmware.factory.bin` | Complete ESP32 first install/recovery image at `0x0`; can overwrite configuration/NVS. |
| `bootloader.bin`, `partitions.bin` | Board/toolchain-specific components, not interchangeable across layouts. |
| `firmware.bin` | ESP32 app-only update at `0x10000`; requires compatible installed bootloader/partitions. |
| `manifest.json` | Web manifest on targets that generate one; not the universal flash planner. |
| `firmware.json` | P4 board/silicon/build/update compatibility sidecar. |
| `SHA256SUMS.txt` | Asset integrity checks; not a publisher signature. |

P4 bundles additionally contain `boot_app0.bin`. Their bootloader is at `0x2000`, partitions at `0x8000`, OTA initialization at `0xe000`, and application at `0x10000`; the complete factory image is still written at `0x0`. Never copy a generic ESP32 component-offset command to P4.

nRF52 targets generate `firmware.hex`, `firmware.zip`, `firmware.uf2`, and checksums. Actual recovery options depend on the installed bootloader. The RAK4631 Ethernet target also stages `firmware.ota`, but that is disabled Ethernet-update groundwork, **not** an installable update route. Do not apply ESP32 offsets to nRF52.

## Flash a device

1. Confirm the exact physical board, revision, power requirements, suitable antenna/load, and a USB recovery path. Preserve configuration before any erase/full install.
2. Connect USB and open the flasher. Select the exact device, **openHop Modem** role, and eligible release under **openHop Modem Firmware**. The current Photon label is **Photon-1W XAIO ESP32 C6**; match the `photon_1w_xiao_esp32c6` environment, not a similarly named board.
3. For configured ESP32 targets, review **Erase Device**: it starts **checked** when a full-install plan exists. **Uncheck it explicitly for a compatible firmware-only update.** Leave it checked only for an intentional first install/recovery/layout replacement.
4. Click **Flash** and select the correct serial port in the browser chooser. There is no separate prerequisite connect action for the normal ESP32 flash flow. Review detected P4 board/profile information if applicable.
5. For nRF52, use **Enter DFU mode** with the application port, or quickly double-tap RESET if needed. Then click **Flash** and select the newly enumerated bootloader port. Do not hold RESET. No erase action is configured for the current nRF52 entries.
6. Wait for completion without unplugging. Reset/power-cycle if the application does not restart, then verify boot and transport separately; a completed write is not proof of working Ethernet or RF.

### ESP32-P4 silicon selection

The two physical-board entries each select a profile after reading the connected chip:

| SDK revision encoding | Profile | Matching environment |
| --- | --- | --- |
| `1–199` (v0.1–v1.99) | `pre_v3` | `esp32_p4_nano` or `ethermesh_1w` |
| `301–399` (v3.1–v3.99) | `v3` | `esp32_p4_nano_v3` or `ethermesh_1w_v3` |

These are compiled SDK limits, not proof every revision was tested. Literal v3.0 and v2.x are unsupported. Unknown/unreadable revisions, mismatched chips/metadata, restricted reads, and absent matching artifacts stop before erase/write; there is no legacy fallback.

The flasher validates the chosen bundle's metadata/checksums and layout. An app-only update additionally reads the installed bootloader and partition table and requires their hashes to match the update contract. If it cannot prove compatibility, stop and choose an **explicit** matching full install instead of forcing an application write. Updated download-tool support alone does not make an older bootloader/application compatible with new silicon.

## Which flash action to choose

| Action | Meaning | When to use |
| --- | --- | --- |
| **Flash**, **Erase Device off** | Writes the matching ESP32 application at `0x10000`, or the nRF52 DFU package. | Compatible app update; P4 requires installed-layout verification. |
| **Flash**, **Erase Device on** | Erases ESP32 flash and installs the complete configured layout. P4 and T-Beam 1W use their factory image; other targets can use explicit component plans. | Intentional fresh install/recovery/layout change; settings are erased. |

**Erase Device** is a selection controlling **Flash**, not a harmless diagnostic button. An ordinary update normally preserves configured credentials; a full erase/factory image may reset them.

### Custom firmware and manual recovery

**Custom Firmware** is in the device list. For nRF52 choose the inner DFU `firmware.zip` with its `manifest.json` and referenced `.bin`/`.dat` entries. Do not upload an outer release archive or `firmware.ota`.

Custom P4 uploads require the matching BIN **and** `firmware.json` selected together. The flasher identifies factory versus application from exact size/hash matching, then asks for physical-board/install-mode confirmation. Renaming a BIN cannot change its admitted role. A matching factory image installs at zero and erases; a matching application still requires the installed update contract.

For ordinary non-P4 custom BINs, `-merged.bin` is treated as an erase/address-zero image; ordinary BINs use `0x10000`. Do not rename arbitrary files to force a mode. Confirm the producer's exact layout first.

Manual tools are alternatives, not prerequisites for browser flashing:

- ESP32: use the matching environment's checksummed factory image for recovery, with a chip-aware esptool. P4 v3.2 requires esptool **5.3.0 or newer** and the correct silicon profile.
- nRF52: use matching serial DFU with Adafruit nRF52 tooling, or copy UF2 **only if the installed bootloader actually exposes the appropriate mass-storage volume**. Do not assume the production RAK4631 Ethernet gateway exposes a UF2 disk.
- Source builds and exact manual commands: [frozen installation guide](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/INSTALL.md). Building an environment is distinct from staging/publishing flasher assets.

## Board bootloader notes

- Many ESP32 boards: hold **BOOT**, tap **RESET**, release **RESET**, then release **BOOT**. Follow the exact board's recovery sequence if it differs.
- WaveShare ESP32-P4-Nano: use native USB-Serial-JTAG USB-C for flashing, not the CH343P debug UART port. To force ROM download, hold **BOOT (Key1)**, tap/release **RESET (Key2)**, then release BOOT.
- EtherMesh-1W: use its CH343P USB-UART bridge for flashing/debug; do not copy the Nano port instruction.
- Station G3: the MCU daughterboard USB-C carries data but does **not** power the motherboard. Maintain the documented motherboard supply; hold the firmware-download button, tap/release reset, wait about five seconds, then release the download button. Attach the antenna before powering. RF jumper/control details are board-specific; see the frozen installation guide rather than copying another Station variant's settings.
- LilyGO T-Beam 1W: distinct from T-Beam-S3 Supreme. The source guide recommends a 7.4 V pack rated for at least 2 A for sustained operation; USB-C power may be marginal. This is a power requirement, not an instruction to transmit.

## After flashing

For supported USB modem deployments, reconnect to the Repeater host and configure `radio_type: modem_usb`. Flash/debug ports on P4 do not automatically mean USB packet transport is supported.

For fresh Wi-Fi deployments:

1. Connect to the open setup AP `openHop-Modem-XXXX`.
2. Open `http://192.168.4.1` and choose **Save & Restart** after entering network settings.
3. Find the assigned hostname/IP, change the default HTTP password, and set the TCP token where enforced.
4. Configure Repeater with `radio_type: modem_tcp`.

Wired targets normally use DHCP. RAK4631 Ethernet has no mDNS and no HTTP `/update`; its supported remote update uses **Enter Bluetooth DFU**, followed by a Nordic-compatible DFU app and the matching `firmware.zip`. The bootloader defines the advertised BLE name. The action disconnects Ethernet/TCP and does not upload firmware itself; keep USB serial DFU for interrupted-transfer recovery.

ESP32 network builds provide authenticated HTTP application upload at `POST /update` and ArduinoOTA. Upload only a matching **application** image, not a factory image. ArduinoOTA uses the effective TCP token when nonempty, otherwise the HTTP password; HTTP `/update` always uses HTTP Basic Auth. Do not assume automatic rollback; keep USB recovery and verify the new runtime after updating.

See [Device Setup](/projects/openhop-modem/device-setup/) for credential/filter limitations and [Repeater Integration](/projects/openhop-modem/repeater-integration/) for host configuration.

### Capture boot logs with Console

The flasher's device-list header has **Console** (button title **USB Serial
Console**), which opens **Serial Console** at **115200 baud**. This terminal is
separate from a flash transaction and from the host's binary modem transport;
its baud rate is not a new `modem_usb` configuration recommendation.

1. Wait for any flash to finish. Use **Close** on the completed flash screen,
   then the in-app back arrows as needed to return to **Choose device**. Never
   navigate away from an active write to open a console.
2. Arrange exclusive ownership of the **same serial port**: stop/disconnect its
   Repeater transport for the maintenance window, close other terminal monitors,
   and close any other browser tab holding it. This interrupts that transport's
   service; do not stop unrelated devices merely to read logs.
3. Choose **Console**, then select the board's **application/debug** serial port
   in the browser chooser, not an nRF52 DFU bootloader port. Keep the command
   input empty for log capture; generic MeshCore command suggestions are not
   proof that openHop Modem supports those text commands.
4. Where the selected connector carries boot logs, briefly tap the board's
   **RESET** button during the maintenance window and capture the startup output.
   Do not hold a user/setup-reset button or select **Erase Device** for this.
   A restart interrupts packets; it is not a factory reset. If native USB
   disconnects/re-enumerates, reopen Console and reselect the port. Early boot
   output may require the board's separate debug UART: P4 Nano's flashing and
   debug connectors are different, as described above.
5. Use the **back-arrow button in Serial Console** to disconnect, and let the port
   close before flashing again or resuming the Repeater/terminal connection.

Record the firmware/board identification, repeated resets, radio-init errors and
link/DHCP messages. Remove credentials and identifying network details before
sharing logs. Missing or garbled text can mean the wrong connector, binary
protocol output or missing debug output; it is not by itself a failed flash or
proof of a missing radio. A boot log is one diagnostic layer, not proof of TCP or
RF operation. This procedure is source-verified, not a claim of hardware execution.

Sources: [Console and Serial Console controls](https://github.com/openhop-dev/openHop-Modem-Flasher/blob/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e/index.html#L265-L353),
[port chooser and disconnect handlers](https://github.com/openhop-dev/openHop-Modem-Flasher/blob/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e/js/app.js#L186-L218),
and [115200-baud serial lifecycle](https://github.com/openhop-dev/openHop-Modem-Flasher/blob/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e/lib/console.js#L35-L82).

## Troubleshooting

- No serial port: confirm a data cable, power, OS driver/permissions, correct board USB connector, and that another process does not hold it.
- P4 compatibility rejection: obtain the complete matching published bundle. Do not force a revision or bypass installed-layout verification.
- DFU port disappears: re-enter the bootloader and choose its newly enumerated port, not the old application port.
- Wi-Fi works but Repeater fails: test authenticated `/api/stats` and the configured TCP endpoint independently. HTTP success does not verify TCP authentication or modem protocol operation.
- Wi-Fi outage or wrong saved credentials: allow the documented automatic
  [retry/backoff and setup-AP recovery](/projects/openhop-modem/device-setup/#wi-fi-retries-and-recovery).
  Later outages in the same boot do not open a fresh setup AP. Restore the
  network/check its lease first; use a planned normal reboot for initial-failure
  recovery if needed, not a full erase or factory reset.
- After a successful transfer, distinguish boot-console output, sustained uptime, link/DHCP, protocol handshake, and RF reception; do not infer a missing radio solely from a missing DHCP lease.

Sources: [flasher catalogue](https://github.com/openhop-dev/openHop-Modem-Flasher/blob/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e/config.json), [flash orchestration](https://github.com/openhop-dev/openHop-Modem-Flasher/blob/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e/js/app.js), [P4 admission](https://github.com/openhop-dev/openHop-Modem-Flasher/blob/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e/js/p4.js), [modem P4 contract](https://github.com/openhop-dev/openhop_modem/blob/589f3f495709ba75839f7d13fef545a5b7948b2a/docs/p4-silicon.md).
