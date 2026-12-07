---
title: Identity Management
description: Create, import, back up, and protect Repeater, room-server, and companion identities.
sidebar:
  order: 12
---

A MeshCore identity is the node's long-lived cryptographic identity. Replacing it
changes how the mesh recognizes the node; exposing its private material allows
impersonation.

## Primary repeater identity

The main identity is configured under `repeater`:

```yaml
repeater:
  identity_file: null
  # identity_key: null
```

When `identity_key` is absent, Repeater loads or creates a MeshCore-compatible
identity using `identity_file` when set. Without an explicit path it uses this
system identity **only if the file already exists**:

```text
/etc/openhop_repeater/identity.key
```

The generated file contains a base64-encoded 32-byte private scalar and is
written with mode `0600`; loading also accepts a decoded 64-byte key. When the
system file does not exist, the fallback follows
`XDG_CONFIG_HOME/openhop_repeater/identity.key` or
`~/.config/openhop_repeater/identity.key`.

`repeater.identity_key` takes precedence over `repeater.identity_file`. An inline
key makes the whole config secret, so a separate protected identity file is
usually easier to back up and handle safely. Omit `identity_key` when using a
file: an explicitly present `identity_key: null` still bypasses automatic file
loading in the current config reader. Set an explicit absolute `identity_file`
to avoid relying on the service account's home directory.

A missing or unreadable/invalid identity file can cause generation of a new
identity; a failed save is logged but the generated key can remain in memory.
If startup reports either condition on an existing node, stop and recover the
original key rather than repeatedly restarting and advertising a new identity.

## First-run behavior

The `/setup` onboarding flow can establish the node configuration and identity.
After first startup:

1. Confirm the displayed node name and public identity/hash.
2. Stop and investigate if an existing installation unexpectedly reports a new
   identity.
3. Back up the identity file and config through a secure offline process.
4. Keep the backup separate from public logs, screenshots, and support bundles.

## Importing a firmware identity

The Repeater repository includes `convert_firmware_key.sh` for converting a
MeshCore firmware private key and updating a config. Run it only on a trusted
host from a reviewed checkout, and avoid placing a real key in shell history,
terminal recordings, or process-monitoring output.

Back up the current identity and config first. The helper requires a 64-byte
firmware private key (128 hexadecimal characters) as its first argument and
accepts an optional config path (default `/etc/openhop_repeater/config.yaml`).
`--output-format=yaml` is the default and embeds binary key material in the
config. `--output-format=identity` writes the fixed system path
`/etc/openhop_repeater/identity.key`; it is not a custom key-path argument.
Check for an inline `identity_key` override before expecting that file to be used.

**Its argument-based interface can expose the key in process listings even when
shell history is disabled.** Do not run it in a shared or recorded shell, and do
not copy a real key into a support command. Use only a trusted administrative
environment; the current helper does not offer a documented hidden-input mode.

Restart only after reviewing the changed configuration securely. Confirm the
public identity after restart before deleting the old backup.

## Room-server and companion identities

Additional identities are configured under:

- `identities.room_servers` for room servers;
- `identities.companions` for companion bridges and TCP frame servers.

Each logical identity needs unique private key material. Companion settings also
include `tcp_port`, optional `bind_address`, and timeout behavior. Use a unique
port per companion and remember that one client connects to each companion TCP
port at a time.

Identity names must be unique. The first byte of each public key must also be
unique within the server class (primary Repeater plus room servers) and within
the companion class. A companion may share that one-byte prefix with a
server-class identity because current routing and persistence keep those classes
in separate namespaces and verify the full cryptographic identity.

The dashboard and authenticated API expose identity operations. Creating,
updating, deleting, or importing an identity changes persistent state and may
affect clients, contacts, queues, and advertised identity. Export a backup before
destructive changes.

### Administer a room server

Open **Rooms, Companions → Room Servers**. For a new room, choose **Add Room
Server**, enter a unique **Name** and its **Node Name**, and leave **Identity Key
(Optional)** empty to generate a new key. Set the room's location and deliberate
access rules: **Admin Password (Optional)** grants administration, **Guest
Password (Optional)** permits non-admin posting, and **Allow blank-password
read-only login** permits read-only guests. If both passwords are set, they must
be different. These are the room's mesh credentials, not dashboard accounts.
Despite the **Optional** labels, set at least one nonempty room password: if
both are blank, room login registration is skipped even when read-only access
is allowed.

**Flood Advert Interval (hours)** and **Direct Advert Interval (hours)** are
independent: `0` disables that stream; enabled values are whole hours from `1`
through `168`. Choose **Create**, or **Edit → Update** for an existing room, and
check the result. The dashboard requests a service restart after saving. The
backend can register some identity changes immediately, but **Active** and
**Synced** describe registration, not proof that every changed setting has taken
effect or that another radio heard the room. Complete the prompted restart,
reopen the page, and verify the name, public key, settings and **Active** status.

Use the room card's **QR** button (tooltip **Show MeshCore add-contact QR**) to
share its public contact with a MeshCore app; do not share the private **Identity
Key**. **Send Advert** advertises this room, not the primary Repeater identity.
It and **Messages** are disabled while the room is inactive. Sending an advert
consumes RF airtime; check its result and, when needed, confirm reception from a
separate mesh client rather than treating registration as delivery evidence.

For an active room, choose **Messages** and confirm the selected room name in
**Room Messages**:

- The initial page defaults to 50 stored messages, newest first. **Load More
  Messages** retrieves older stored rows; close and reopen the dialog to reload
  its current contents. This is not an unlimited archive: periodic room cleanup
  keeps at most the newest 32 messages per room, or a smaller configured limit.
- Type a message and choose **Send**, or press **Ctrl+Enter** / **Command+Enter**.
  The post uses the room server's identity and is stored for asynchronous client
  distribution. The list reloads after success; that is not proof every client
  received it. Text is limited to **151 UTF-8 bytes**, with longer text truncated
  at a character boundary, and each author is limited to **10 posts per minute**.
  Check the stored text after sending, especially with non-ASCII characters.
- To delete one stored post, use its trash button, **Delete this message**, and
  confirm the browser prompt. Check that the post disappears after the reload.
  Deletion is immediate and irreversible without a state backup; it cannot
  retract a copy already delivered to a client. The current dialog has no
  clear-all button. Advanced automation can clear only the selected room with
  authenticated `DELETE /api/room_messages_clear?room_name=NAME`; confirm the
  selector and back up first, then reopen **Messages** to verify the result.
- Choose **Sessions** (tooltip **View active sessions**) to inspect this room's
  ACL clients, permissions, public keys and available login/activity times.
  Despite the **Active Sessions** heading, these are ACL entries, not proof of
  currently connected clients. **Remove** (tooltip **Remove client from ACL**)
  asks for confirmation and removes that room's grant; check the refreshed list.
  Close and reopen **Messages** to reload the client snapshot.

Each room defaults to 50 ACL clients unless its `settings.max_clients` overrides
that value. Read [Mesh client permissions](#mesh-client-permissions-and-stored-acls)
for persistent admin grants, session-only roles and the difference between a
stored ACL entry and an active client. Message and ACL actions do not require a
separate settings save or restart.

### Import contacts into a companion

Open **Rooms, Companions → Companions**. If needed, use **Add Companion → Create**
with a unique **Name**, **Node Name**, **TCP Port** and **Bind Address**; leave the
optional key empty to generate it. Creation saves the definition and attempts
immediate activation. Read its result and reopen the page to check **Active**;
a saved definition alone is not a running bridge. If activation requires a
restart, complete it before importing. **Edit → Update** saves configuration
changes and prompts for a restart. Keep the TCP listener on a trusted network
and use a unique port; only one client connects to each companion port at once.

On the intended companion card, choose **Import contacts**. Confirm its name in
**Import repeater contacts** before selecting:

| Control | Behavior |
| --- | --- |
| **Contact types → All types** | Default: no type filter. Uncheck it and select at least one of companion, repeater, room server or sensor to filter. |
| **Recency** | **All time** (default), **Last 24 hours**, **Last 7 days**, **Last 30 days**, or **Custom** with a whole number of hours of at least `1`. This filters when the Repeater last saw the advert, not when the companion connected. |
| **Max contacts (optional)** | Blank adds no request-level limit; otherwise enter a whole number of at least `1`. A supplied limit above the companion's `settings.max_contacts` is reduced to that cap; the resulting store must also fit it. This does not change the configured capacity. |

Review the **Import:** summary, then choose **Import** and wait for the result
(**Cancel** closes an unsubmitted dialog). This is a one-time local seed from
stored Repeater adverts, most recently seen first—not a new RF discovery or
continuous synchronization. It writes the companion's SQLite contacts and
reloads the active bridge immediately; no separate **Update** or restart is
needed for the import itself. An empty result cannot recover adverts that were
never observed or have already expired from Repeater storage.

:::caution[Import can replace existing contact data]
Back up persistent state before importing into an established companion. Matching
public keys are updated, including names, favourite flags and saved paths; this
is not an add-only merge. If the resulting list exceeds `max_contacts`, the
backend trims the oldest non-favourite entries. Trimming cannot evict favourites
that remain marked as such; if those alone exceed the cap, it fails. Import and
trimming are not one rollback transaction, so an error does not prove nothing
was written. Inspect the contact list before retrying.
:::

The success dialog reports imported rows, including updated matches, not the
final number of retained contacts; trimming can remove entries after that count
was calculated. Refresh the connected client's contacts and verify expected
names/keys and the capacity limit. For read-only automation, use authenticated
`GET /api/companion/contacts?companion_name=NAME`. If the companion is inactive
or not found, resolve activation first instead of repeatedly importing. Keep
this contact store separate from the optional conversation history below.

### Optional companion message history

An existing companion can opt in with `settings.message_history: true`. This is
off by default and requires the actual YAML boolean `true`. It records sent and
received conversation messages in SQLite independently of the offline delivery
queue; enabling it does not recover older messages. CLI traffic is excluded.
Sent entries record an attempted send, not proof of RF delivery or an ACK.

Restart after editing the companion settings. The authenticated
`GET /api/companion/messages?companion_name=NAME&since=0&limit=100` endpoint
returns rows oldest first by increasing `id`; keep each client's last-seen ID
and pass it as `since` on the next request. The limit defaults to 100 and is
bounded to 1–500. A companion with history disabled returns HTTP 404.
History can contain private messages: include it in protected state backups.
See [API Reference](/projects/openhop-repeater/api-reference/#companion-message-history).

## Mesh client permissions and stored ACLs

Mesh client access lists are separate from dashboard accounts, JWTs, and API
keys. Each repeater or room-server identity has its own ACL, stored under its
full public key rather than only the one-byte identity hash.

An administrator can grant a client access using the MeshCore remote CLI:

```text
setperm <full-client-public-key-hex> 3
get acl
```

Replace the placeholder with the client's complete 64-character hexadecimal
**public** key, not a private key or a shortened identity hash. The permissions
byte's low two bits select the role: `1` read-only, `2` read-write, `3` admin.
`get acl` lists permission bytes in hexadecimal. In `setperm`, a role of `0`
removes a matching entry; use a full key to avoid ambiguous prefix removal.
An invalid nonnumeric permissions argument can also become zero, so check the
command carefully before sending it.

- The primary repeater stores nonzero-permission entries across restarts.
- Room servers store admin entries only; other room roles are session state and
  do not survive a restart.
- A stored client can log in with a blank password while retaining its granted
  role. Blank login still requires the client's cryptographic identity; it is
  not permission for an arbitrary client to become an administrator.
- Removing a stored entry removes its persistent grant too. Changing a shared
  password is not a substitute for revoking already stored client permissions.

For automation, authenticated `POST /api/acl_set_permissions` takes
`identity_name`, `client_pubkey`, and `permissions`. Its `persisted` result tells
whether that entry survives restart. Use `POST /api/acl_remove_client` for
removal; prefer an explicit `identity_name` to a potentially colliding hash.
Omitting both identity selectors removes the client from every ACL. See the
[API Reference](/projects/openhop-repeater/api-reference/) for request schemas.

A provisioned or reloaded ACL entry may have `last_activity: 0` until used.
Consequently the ACL entry count can exceed the authenticated/active-client
count. A `store_error` or `store_errors` response means the stored ACL could not
be read—not that it is empty. Investigate database access and recover the store
before replacing grants. Include the persistent database in identity backups;
config and key files alone do not preserve these permissions.

:::caution[Blank-password guest access]
For the primary repeater, an empty guest password permits a new client's blank
login as a guest even when `allow_read_only` is false. A configured guest password
and the separate read-only setting change this path. Room servers retain their
own password and read-only rules. Set deliberate access policy rather than
assuming that an empty guest password disables guest access.
:::

## Plugins and identity access

Installing an external [Plugin](/projects/openhop-repeater/plugins/) does not
automatically create a MeshCore identity. Configure any required companion or
room-server identity explicitly, following the application's instructions.
Plugin settings and persistent data are separate from the primary identity
file. Plugins run with service-account access, not in a security sandbox: trust
them before granting credentials or access to hosted identities.

## Permissions and backups

For a native install, verify that the service can read the identity while other
users cannot. Do not make the file world-readable to fix a startup problem.

```bash
sudo stat /etc/openhop_repeater/identity.key
sudo journalctl -u openhop-repeater -n 100 --no-pager
```

The `stat` output should show restrictive permissions. Do not print or validate a
private key with commands that echo its contents.

A usable backup plan includes:

- `/etc/openhop_repeater/identity.key` when present;
- `/etc/openhop_repeater/config.yaml` after secret-aware handling;
- policy and runtime state needed by hosted identities;
- an encrypted/offline destination and a tested restore procedure.

Container installations persist identity/config in the config volume. A container
recreation without that volume can generate a new identity.

## Troubleshooting identity changes

If the node identity changes unexpectedly:

1. Stop the service to avoid advertising the wrong identity.
2. Determine which config path and service unit are active.
3. Check whether an `identity_key` overrides the file.
4. Check the current and legacy openHop/pyMC config directories after migration.
5. Restore only from a verified private backup.
6. Restart and confirm the public identity before transmitting.

Never post the private key while asking for help. A public key/hash and redacted
logs are sufficient for most identity investigations.

See [First Boot](/projects/openhop-repeater/first-boot/),
[Configuration Reference](/projects/openhop-repeater/config-file/), and
[Web Dashboard](/projects/openhop-repeater/web-dashboard/).

## Implementation references

- [Identity config loading](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/config.py)
- [Identity collision regression tests](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/tests/test_identity_collision_preflight.py)
- [ACL persistence and login rules](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/handler_helpers/acl.py)
- [Remote CLI permissions](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/handler_helpers/mesh_cli.py)
- [Room Servers dashboard](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/views/RoomServers.vue)
- [Companions dashboard](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/views/Companions.vue)
- [Contact import dialog](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/components/modals/ImportRepeaterContactsModal.vue)
- [Room and identity operations](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/web/api_endpoints.py)
- [Room message limits and distribution](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/handler_helpers/room_server.py)
- [Companion import and hot reload](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/web/companion_endpoints.py)
- [Stored contacts and message operations](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/data_acquisition/sqlite_handler.py)
