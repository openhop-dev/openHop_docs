---
title: Backups, Updates and Recovery
description: Back up configuration and persistent state, update openHop Repeater through the right installation channel, and verify or recover the running node.
sidebar:
  order: 17
---

**Back up before updating, and verify the running node afterward.** Downloading
a file is a backup operation; a successful restore test is a separate result.
Keep a recovery path that does not depend on the Repeater being online.

## Know what you are backing up

Open **System → Configuration → Maintenance → Backup**.

| Dashboard action | What it does | What it does not establish |
| --- | --- | --- |
| **Export Settings** | Downloads the loaded configuration with selected sensitive fields removed or redacted. | Not a complete recovery backup; review custom fields before sharing even a redacted export. |
| **Full Backup → Yes, Export Full Backup** | Downloads configuration including configured secrets and identity-key values present in that configuration. | Not a filesystem archive of external identity files, policy files, history databases, ACLs or plugin data. |
| **Export Identity Key → Yes, Export Key** | Downloads the main Repeater's private identity key. | Does not back up every room-server or companion identity or their persistent state. |

A Full Backup contains plaintext credentials. Protect the downloaded file and
the connection used to retrieve it. On ordinary LAN HTTP it is not encrypted
in transit; use only a trusted network or an already established protected
access path. Never attach a full backup or identity-key file to an issue or chat.

### Persistent-state backup

For recovery from a failed host or SD card, also preserve:

- The active `config.yaml` and configured policy file (normally `policy.yaml`
  next to it), including any files referenced outside those directories.
- Main, room-server and companion identity key files, keeping their configured
  paths, ownership and restrictive permissions.
- The configured storage directory: packet/statistics databases, ACL and other
  persistent runtime state. On the native managed install the default data
  directory is `/var/lib/openhop_repeater` and configuration is under
  `/etc/openhop_repeater`; custom installations can differ.
- Plugin state, configuration and data under the configured plugin root, plus
  any external storage used by a plugin. A Repeater configuration export is not
  a backup of an application's independent database.
- Deployment information needed to recreate the service: selected channel,
  image/version, persistent mounts, device mappings, ports and host permissions.

Use a consistent stopped-service backup or a storage/application-supported
snapshot procedure. Copying actively changing SQLite files without their
consistency requirements can produce an unusable backup. Include every
persistent Docker bind mount/volume, Home Assistant app/add-on data location or
Unraid appdata mapping—not just the container's replaceable filesystem.

Keep protected backups off the device being protected. Test restoration on an
isolated installation with RF disabled, not by bringing a second copy of the
same identity online on the live mesh.

<span id="mcp-state-feature-branch"></span>

### MCP state

If you use Repeater's built-in MCP interface, also preserve the complete
`storage.storage_dir/mcp` tree, including private token-authority keys/anchors,
database and `activity` state. A configuration export does not contain it, and
copying just one database cannot recover the authority. MCP-related imports,
secret exports and administrator credential changes have
[owner-session and invalidation rules](/projects/openhop-repeater/mcp-reference/#configuration-import-and-secret-export).
Use the [MCP recovery guidance](/projects/openhop-repeater/mcp-reference/#backup-and-recovery)
and verify a fresh authenticated read after restoration; do not treat lost tokens
as recoverable plaintext secrets.

## Choose the correct update path

| Installation | Update through |
| --- | --- |
| Native managed systemd install | The supported dashboard updater, or `manage.sh upgrade` from the managed installation; see [Installation](/projects/openhop-repeater/installation/#upgrading-a-native-installation). |
| Docker Compose | Pull the intended image and recreate the service with the same configuration/data mounts and device/port mappings; see [Docker](/projects/openhop-repeater/docker/). |
| Home Assistant app/add-on | Home Assistant's app/add-on update controls; see [HA Add-on](/projects/openhop-ha-addon/). |
| Unraid | Unraid's container update path, retaining appdata and the selected image channel; see [Unraid](/projects/openhop-unraid/). |
| Buildroot appliance | The appliance's documented upgrade/helper path, not an assumed Debian/systemd install. |

`main` is the stable source/image channel; `dev` is the development channel.
Check release notes and the installation's actual channel before changing it.
A container restart does not pull an updated image, and publishing a port does
not enable the application feature behind that port.

## Native dashboard update

1. Complete and protect both the configuration and persistent-state backups.
   Record the running version, radio settings and node identity's **public** key.
2. Open the top-bar notification bell. The Repeater update entry opens the
   update dialog. Review the current version, selected channel and available
   changes. Plugin updates are separate entries and are managed on **Plugins**.
3. Choose the intended channel deliberately. **Install Update** installs a
   newer available version; **Force Reinstall** reinstalls when no newer
   version is offered. Neither is a dry run.
4. Follow the progress log. The dashboard can disconnect while the service
   restarts; do not repeatedly submit an install because a browser request was
   interrupted. Reconnect and inspect the version/service state first.
5. The native update helper and its permissions must have been provisioned by
   the managed installer. If the updater reports missing provisioning, use the
   [native installation/upgrade guide](/projects/openhop-repeater/installation/)
   rather than broadening sudo access or running the daemon as root.
6. Verify the completed update using the checklist below. A package installed
   on disk and the code still running in memory can temporarily differ.

The update dialog and backend detect installation-specific limitations. Do not
use pip inside a container as a substitute for updating its image: the change
may disappear when it is recreated, and service restart behavior differs.

## Import configuration

1. Open **Maintenance → Backup → Import Configuration**, choose the JSON file
   and inspect **Import Preview**.
2. Choose **Review & Import**. Confirm which sections will be overwritten and
   whether the file includes secrets, then use **Yes, Import** only for the
   intended destination node.
3. Imports merge supplied sections with current configuration and preserve
   recognized redacted secret values. A secrets-bearing import can replace
   credentials and identity material. A missing or redacted key cannot
   reconstruct an external private-key file that was lost.
4. Read back the changed settings. Restart for restart-required changes,
   particularly radio membership/hardware. The imported-configuration message
   is not proof that every running subsystem has adopted it.
5. Restore separately backed-up files and persistent state using the correct
   paths, service ownership and permissions. Do not overwrite an active database
   or plugin data directory while its writer is running.

First-run onboarding also supports a restore. After onboarding is complete,
configuration import requires authentication. A redacted settings file is a
template, not a replacement for a protected recovery backup.

## Verify after an update or restore

- The expected version is running and the dashboard reconnects normally.
- The node's public identity is unchanged when you intended to preserve it.
- Every configured radio initializes; there are no new permission,
  authentication or reconnect errors. Check per-radio attribution on
  [multi-radio nodes](/projects/openhop-repeater/multi-radio/).
- RF settings, transmit mode, regions/keys and traffic policies match the
  intended configuration. Do not send a test advert until transmission is
  appropriate for the deployment.
- Existing history and ACLs are present where expected. Sensors have advancing
  timestamps, enabled GPS has a current state, and configured MQTT brokers
  settle into their expected connection state.
- Enabled room servers, companions and plugins are available with their
  original data. A loaded dashboard is not proof that an external application
  or modem works.

## Recovery if the service does not return

Use independent host/container access and inspect logs before trying another
update. For a native install, the normal service is `openhop-repeater`; for
containers, use the platform's container logs and lifecycle controls.

Restore the known-good configuration and consistent persistent-state backup,
then restore the previously recorded application package/image through that
installation's supported path. Preserve the failed state for diagnosis before
replacing files. Rolling back only the executable package may be insufficient
if the newer application changed persistent data.

Restart once the restore is staged and verify the same checklist. Do not delete
old volumes, appdata, private keys or rollback copies merely to make a failed
upgrade start cleanly. See [Troubleshooting](/projects/openhop-repeater/troubleshooting/)
and [Uninstallation](/projects/openhop-repeater/uninstallation/) for diagnostics
and explicit data-removal choices.

## Implementation references

- [Configuration export/import and identity export](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/web/api_endpoints.py)
- [Native updater and installation detection](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/repeater/web/update_endpoints.py)
- [Managed install and upgrade](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/manage.sh)
- [Dashboard backup controls](https://github.com/openhop-dev/openHop_RepeaterUI/blob/0522d554d0e26840509cea3a7b0eff55ab8facb7/src/components/configuration/BackupRestore.vue)
