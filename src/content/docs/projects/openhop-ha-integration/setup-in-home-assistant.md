---
title: Setup in Home Assistant
description: Configure the integration from the Home Assistant UI and understand its setup flow.
sidebar:
  order: 3
---

After installation:

1. Open **Settings → Devices & services**.
2. Select **Add integration**.
3. Search for **openHop Repeater**.
4. In **Connect to openHop Repeater**, enter:
   - **Repeater IP address or hostname**: the Repeater host, not the modem
   - **HTTP API port**: default `8000` (use the published host port for a container)
   - **Admin password**: the current Repeater web admin password
5. Submit the form.

## What happens during setup

The integration will:

1. connect to the repeater API
2. sign in as `admin`
3. create a dedicated API token for Home Assistant
4. store the token in the config entry
5. stop using the admin password for normal polling (the password is not saved)

This is a **Repeater API token**, not a Home Assistant long-lived token, a modem
TCP token, or an RF owner/ACL credential. Use the current admin password rather
than a factory example. The form does not accept an existing API token in the
password field. Although host normalization accepts a URL, the client always
constructs plain HTTP; entering `https://` does not enable TLS.

If authentication expires, **Reconnect to openHop Repeater** asks for the current
admin password and creates a replacement token. An unreachable API and failed
login are separate setup errors; check the correct host/HTTP port before
resetting credentials.

## Options

The integration options let you change:

- **Integration refresh interval (seconds)**: 5–300; default `15`
- **System uptime display unit**: seconds, minutes, hours (default), or days
- **Data size display unit**: bytes, kibibytes, mebibytes (default), or gibibytes
- radio ID aliases (JSON), for explicitly preserving an existing radio identity
  when its backend ID changes

Changing an option reloads the integration automatically. One integration-wide
poll drives the normal entities; GPS updates use a separate server-sent-event
stream when the Repeater exposes it.

With multiple Repeaters, each host and port is a separate config entry. Advanced
actions should include `config_entry_id` so Home Assistant targets the intended
Repeater.

## Update checks

Normal polling reads cached update status; it does not discover GitHub branches
or start a version check on every poll. A separate non-forced check runs at
`HH:01:00` in Home Assistant's configured timezone. It respects Repeater's cache
and rate-limit hold, skips overlapping checks/installations, and does not check
immediately at startup or install anything automatically. The manual **Check for
updates** button still requests a forced check. Channel choices use `main`,
`dev`, and the current channel without querying GitHub for a branch list.

## Preserve radio identities

Home Assistant display names are not radio identities. If you deliberately change
a backend radio ID, use **Radio ID aliases (JSON)** to map the new runtime ID to
the existing HA ID. For example, `{"local": "radio0"}` preserves the old `radio0`
device when the same physical radio is now called `local`. Use `{}` to clear the
mapping. Only map confirmed identities; duplicate targets, chains, cycles, and
simultaneously present source/target IDs are rejected.

The original target ID may return when the alias source is absent, allowing a
single/multi-radio round trip without replacing the HA device. See
[radio lifecycle behavior](/projects/openhop-ha-integration/entities-and-controls/#radio-child-devices)
before permanently removing a device. For backend topology and stable IDs, read
[Multi-radio](/projects/openhop-repeater/multi-radio/).

## Authentication after a Repeater restart

The integration stores an API token, while Repeater stores its matching hash in
SQLite. Preserve both Repeater's JWT secret and database. In the HA add-on,
`storage.storage_dir` should use the mapped `/var/lib/openhop_repeater` path, not
the legacy unmapped `/var/lib/pymc_repeater`. Lost authentication state can require
reauthentication even when the integration's saved token has not changed.

Source: integration main
[`8207a9f`](https://github.com/openhop-dev/openHop-HA-Integration/tree/8207a9ff3303861768d93d234015ac609a9510b8/custom_components/pymc_repeater),
including `coordinator.py` and `config_flow.py`.

## Naming

The integration tries to use the repeater node name from openHop Repeater instead of showing only the host and port.

## Related

- [Entities and Controls](/projects/openhop-ha-integration/entities-and-controls/)
- [Actions and Advanced Services](/projects/openhop-ha-integration/actions-and-advanced-services/)
