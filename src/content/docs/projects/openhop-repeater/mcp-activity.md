---
title: MCP Activity History
description: Read incoming agent activity, distinguish control outcomes from history durability, and understand retention, recording gaps and SD-card buffering.
---

:::note[Feature-branch documentation]
This page describes the reviewed **`feat/mcp`** backend and matching UI, not the
stable-release baseline. Start with [Connect an Agent with MCP](/projects/openhop-repeater/mcp/).
:::

## Open and refresh history

Open **System → MCP → Agent activity**. Expanding the
section loads a page of **20 requests**, newest first. **Load older** replaces
that page; **Refresh** returns to the newest page. History is loaded on demand,
not continuously polled. **Refresh status** and **Refresh tokens** elsewhere on
the MCP page are separate controls. There are no per-agent, outcome or category
filters in the reviewed panel.

Each row shows its operation, outcome, category, verified/unverified actor,
request/update times, and safe target/field labels when applicable. Controls can
also show **Saved**, **Applied**, **Scheduled** and **Restart required**. Reads do
not get meaningless configuration-effect flags.

## What is recorded

When recording is available, each incoming request reaching the native MCP HTTP
edge gets its own entry. **Ordinary reads are included**, not sampled or combined.

| Category | Examples |
| --- | --- |
| Read | Status/settings/history tools, cached diagnostics and non-mutating radio previews |
| Control | Configuration saves, mode/duty changes, adverts and restart requests |
| Protocol | Initialization, discovery/tool listings, notifications, unsupported or rejected protocol requests |
| Transport | Browser preflights, unsupported HTTP methods and requests rejected before protocol classification |

An SDK's internal lookup is not another incoming request. Fixed neutral labels
are used for unknown/oversized-to-classify traffic instead of retaining arbitrary
client text. Network/HTTP-parser rejections **before** the application edge are
outside this view.

**Verified agent** means the dedicated grant was verified, not that the action
was authorized or succeeded. History records the grant's name at verification.
**Unverified client** is explicit: a client-supplied name or initialization ID is
not trusted identity evidence. Revocation/expiry do not erase past entries.

History does **not** store raw arguments, query filters, results, headers,
credentials, request IDs, URLs/paths, network addresses, owner information,
coordinates or raw exception/log text. It is bounded request metadata, not an
MCP traffic capture, returned-telemetry archive or radio packet recorder.

## Read the outcome correctly

| Outcome | What it establishes |
| --- | --- |
| Completed | A read/protocol operation returned successfully. Its telemetry can still contain unavailable/unknown data. |
| Applied | The domain owner reported live application, not independent hardware/RF verification. |
| Saved | Desired configuration persisted; a restart-required save is not a running-radio change. |
| Accepted | A notification was acknowledged, or a control was locally accepted. Neither proves handler completion or remote advert delivery. |
| Scheduled | A restart request was scheduled, not confirmed complete. |
| Rejected | Authorization, policy or argument validation refused the request. |
| Failed | An observed operation failed. HTTP 200 alone cannot turn a tool error into success. |
| Unknown | No confirmed final outcome; a control may already have taken effect. |

For control flags, **Unknown** is not **No**. A deadline-exhausted read/protocol
request is Failed; a deadline-exhausted control can be Unknown. Preserve a known
save/apply result even when its response or recording confirmation fails.
**Never automatically repeat an uncertain write, advert or restart.** Read fresh
state and decide what recovery is actually needed.

## Pending save is not a failed action

**History: Pending save** means that entry is visible in memory but not yet
confirmed on disk. It describes history durability, separately from the action's
outcome. **History: Save unconfirmed** requires checking recording health; it
does not undo an already known control effect.

To reduce small SD-card writes, the running listener batches activity updates:

- A healthy batch is saved when the oldest pending change is about **30 seconds**
  old, when **64 rows** are ready, or during orderly shutdown.
- The buffer holds at most **256 active/dirty requests** with bounded metadata
  and one writer. Multiple updates to one request can be folded together; distinct
  requests remain distinct entries. Idle timers do not write.
- A verified control attempt must be durably recorded **before** control handoff.
  If that barrier cannot commit, the control is refused. Its final outcome can
  still be pending afterward.
- Token creation/revocation, authorization and configuration persistence retain
  their durability; activity batching does not weaken SQLite synchronization.

Power loss or abrupt termination can lose pending history, including a final
control outcome. Thirty seconds is a healthy flush target, **not a guaranteed
maximum loss window**: storage delays/retries can extend it. Reserved ID blocks
prevent reuse of IDs already shown for lost pending rows; numerical ID gaps are
not a count of missing requests. Refresh after a listener restart invalidates an
old pending page/cursor.

Retention bounds disk use, not physical NAND writes or SD-card lifetime. This is
not an immutable forensic audit; a privileged filesystem owner can replace local
state. Use separately managed protected backups for longer-term evidence.

## Recording warnings and retention

A warning about unavailable or unconfirmed recording means history may have gaps.
Monitoring and protocol reads can remain usable when history alone fails; controls
still require their durable pre-handoff record. Accepted pending entries are
normal, not gap counters.

The owner response reports current-listener recording health, pending count and
oldest pending age, with an `unconfirmed_requests` counter for observed recording
problems. A later successful write does not erase that warning count. The health
metadata is in memory and resets with the listener; it cannot reconstruct prior
lifetimes. An empty page during a recording problem is **not proof of no traffic**.
If Refresh fails, retained rows are labelled **Showing the last verified page;
it may be out of date** rather than passed off as current.

History retains up to **1,000 entries and 30 days**. Reads exclude expired rows;
later writes prune them. Frequent monitoring/discovery requests can push older
controls out of the retained window. Existing history remains readable through
the owner API while MCP is disabled, even though its WebUI tab is hidden.

Advanced consumers use [the owner activity API](/projects/openhop-repeater/mcp-reference/#owner-api),
which has bounded exclusive-ID pagination and never flushes or starts a writer
merely to read history. Store the complete MCP state in a
[consistent persistent-state backup](/projects/openhop-repeater/mcp-reference/#backup-and-recovery),
not just a configuration export.

## Implementation references

- [Activity boundary, outcomes and retention](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/activity.py)
- [Buffered recording and durability](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/buffer.py)
- [Owner-visible panel and action bindings](https://github.com/openhop-dev/openHop_RepeaterUI/blob/a17e3b9dcf8ee541682d0beb7d1c0778f826c825/src/components/configuration/MCPActivityHistory.vue)
