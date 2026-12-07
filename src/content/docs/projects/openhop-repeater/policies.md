---
title: Traffic Policies
description: Create, validate and apply ordered packet-handling rules in the openHop Repeater dashboard, including groups, logging, recovery and policy-file backups.
sidebar:
  order: 14
---

Use policies to decide which matching traffic this Repeater should allow, drop
or log. Open **System → Configuration → Access → Policies**. Normal operation
does not require editing JSON or calling the API.

Policies are separate from [Regions/Keys](/projects/openhop-repeater/transport-keys/),
radio settings and the Repeater's operating mode. An **Allow** decision does not
override duplicate suppression, hop checks, `no_tx`, airtime limits or radio
failures. A **Drop** decision is local to this node; it does not remove the packet
from the rest of the mesh.

## How rules are evaluated

- The engine is disabled by default. With enforcement disabled, it allows
  packets through to the normal processing rules.
- Enabled rules run **top to bottom**. The **first matching rule wins**.
- Within a rule, **ALL** means every condition must match; **ANY** means at
  least one condition must match.
- If no enabled rule matches, **Default Action** is used; its initial value
  is **Allow**.
- **Log Only** records a matching decision without blocking it. It is still a
  terminal match: a later Drop rule will not also run on that packet.

Changing Default Action to Drop is a broad change. It can affect management,
protocol replies and companion behavior, not only the chat traffic you had in
mind. Keep host access and a known-good policy before trying an allow-list.

## Add a rule safely

1. Back up the current policy file as well as your configuration. The normal
   policy file is `policy.yaml` next to `config.yaml`; an explicit
   `policy.policy_file` can point elsewhere.
2. Open **Policies → Edit Settings**. Keep **Default Action: Allow** while
   introducing a narrow rule.
3. Click **Add Rule**, give it a descriptive **Rule Name**, and choose **ALL**
   or **ANY**.
4. Add a condition using **Field**, **Operator**, **Source**, **Type** and its
   value. The available operators depend on the field. For example, a rule can
   match an RSSI threshold or a specific numeric Payload Type. Select values
   from **Lookup value...** when available; do not put a display name into a
   numeric condition.
5. Start with **Action: Log Only** when you need to observe what matches before
   blocking. Click **Save Rule** to put it into the page's draft table.
6. Review the rule order and the enabled state. **Save Rule** is not the final
   persistence step. Use **Validate** at the bottom of the **Policy** tab to
   check the draft's structure without saving or transmitting. Validation is not a
   simulation against your live traffic.
7. Select **Enable policy enforcement** when ready, then **Save Changes** to
   persist the policy and request a live engine refresh. Read back the page
   and check **Analytics → Logs** and packet outcomes; a success message alone
   is not proof that your conditions match the traffic you intended.
8. After an observation period, change only the intended rule to **Drop** and
   save again if blocking is required. Check a matching case **and** an
   unrelated allowed case. Do not generate test RF traffic without considering
   airtime and the local network.

Leaving an edit without saving should use **Cancel** or the unsaved-changes
prompt. A saved policy is applied live on the normal running daemon; this is
different from radio-stack membership changes that require restarting.

## Groups and packet fields

The **Objects** tab manages named **Channel Hash Groups** and **Pubkey Groups**.
Create a group, add its named entries, then choose **Source: Group** in a
condition that supports that group kind. Save the page after editing groups;
they share the policy document with the rules.

A short channel hash is not a unique authenticated channel identity. Conditions
that inspect decrypted channel message bodies require suitable channel secret
material and a successful decode; they cannot inspect arbitrary encrypted
traffic. Put a channel/hash or **Channel Decryptable** condition before a
message-body condition, using **ALL** when both are required. Treat full
channel secrets as credentials, not shareable example values.

Path-hash conditions need consistent widths. Preserve leading zeroes and use
one-, two- or three-byte hexadecimal hashes as appropriate for the mesh; do not
mix widths inside one condition.

**Advanced JSON** is for rule structures that you need to inspect directly.
**Apply JSON To Table** updates the draft table; it does not replace **Save
Changes**. Keep operator rules understandable rather than hiding a broad drop
behind an elaborate condition chain.

## Recover from an overbroad rule

- If the dashboard is available, edit the offending rule, disable it or turn
  off enforcement, then **Save Changes** and verify normal behavior returns.
- If remote mesh management is blocked, use independent LAN/host access. Restore
  the known-good `policy.yaml` at the configured path and restart through your
  installation's normal controls so it is loaded again.
- Keep the policy file in the [persistent backup](/projects/openhop-repeater/backup-and-updates/).
  Do not assume the dashboard's configuration export is a complete filesystem
  backup of policies, identities, databases and plugins.

## Implementation references

- [Ordered rule evaluation and defaults](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/policy_engine.py)
- [Policy persistence, validation and runtime refresh](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/web/api_endpoints.py)
- [Dashboard rule and group editor](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/components/configuration/PolicyEngineSettings.vue)
- [Configuration reference](/projects/openhop-repeater/config-file/#policy)
