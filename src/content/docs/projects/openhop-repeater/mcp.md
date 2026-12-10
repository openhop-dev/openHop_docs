---
title: Connect an Agent with MCP
description: Why openHop MCP exists for packet-history troubleshooting, its strictly opt-in local-only boundary, and how to connect an agent safely.
---

## Why MCP exists

MCP was created to let an agent **read packet history easily for mesh
troubleshooting and diagnostics**. Instead of manually copying packet records
into a chat, a compatible agent can query bounded, structured history and relate
it to the Repeater's status, observed links and cached radio diagnostics. That
gives the agent evidence to help investigate mesh behavior without treating a
guess as a diagnosis.

This is **strictly opt-in**. MCP is disabled by default and stays off unless the
operator explicitly enables it in configuration and restarts Repeater. You do
not need MCP to use openHop Repeater normally. Read-only access is the starting
point; configuration and control tools require a deliberately issued Read/write
token and an explicit operator request.

:::danger[Local use only — do not expose MCP to the World Wide Web]
The current implementation is for **trusted local-network use only**. **Do not
publish this MCP server on the public internet or forward its port from the
WAN. It is not secure enough for public exposure.** Tokens and LAN checks do
not make it an internet-facing service, and adding a public HTTPS proxy does
not remove that limitation.

There are plans to secure it for broader exposure, but **that work has not
started**. Those plans are not protection available in the current implementation.
:::

:::caution[Feature branch, not a stable-release feature]
This guide describes the upstream **`feat/mcp`** implementation reviewed on
10 December 2026. It is not in the reviewed Repeater `main` or `dev` baseline.
Use a build containing that branch and its matching RepeaterUI; selecting the
ordinary development channel alone does not supply it. See the
[source baseline](/documentation-status/#mcp-feature-branch).
:::

MCP (Model Context Protocol) runs **inside the existing Repeater daemon**, with a separate
**Streamable HTTP** listener. There is no separate MCP service, plugin or Core
change to install just to connect an agent.

## Before you start

- Have administrator access to the Repeater dashboard and its authoritative
  `config.yaml`, plus a recovery path for restarting the installation.
- Use the matching MCP-capable backend **and bundled UI**. A change in the
  standalone UI repository alone does not update an installed package or image.
- Run the agent's **tools** on a machine that can reach your trusted LAN. The
  model may be cloud-hosted while its tools run locally; a hosted connector
  without LAN access cannot use this profile.
- Choose a client that supports Streamable HTTP and a bearer header sourced
  securely from its secret store or runtime environment. This server does not
  offer stdio, a legacy SSE endpoint or an OAuth login flow.

**HTTP does not encrypt the token or results.** Use a trusted network, restrict
access with your firewall, and never forward the MCP port from the WAN. A proxy,
certificate, public hostname or tunnel is not a normal setup prerequisite.
Separately consider which monitoring data your agent sends to its model provider.

## 1. Enable MCP in configuration

Back up the working configuration and [persistent state](/projects/openhop-repeater/backup-and-updates/).
In the active configuration file, merge this fragment into the existing `mcp`
section rather than adding a duplicate section:

```yaml
mcp:
  enabled: true
```

For a native managed install, the file is normally
`/etc/openhop_repeater/config.yaml`. For Docker, edit the configuration in the
persistent config volume. Restart through the installation's normal service or
container controls. This is a daemon restart, not a browser reload.

The default bind is **`0.0.0.0:8001`**, with MCP at **`/mcp`**, separate from the
WebUI/API on port `8000`. A normal native installation detects its LAN connection
URL at startup. Detection uses local route/interface information, not a public-IP
website or a transmitted radio/network probe. Ambiguous/offline detection can
fall back to loopback; use an explicit connection override when necessary.

MCP stays off unless the loaded `mcp.enabled` is the actual YAML boolean `true`.
There is **no dashboard enable switch**. Installing the SDK, publishing a port,
or saving a file without restarting does not enable the listener or reveal its
tab. Enabling MCP does not change ordinary forwarding or put the radio in a
no-transmit mode.

### Docker: publish the port and advertise the host

The reviewed MCP branch's Dockerfile installs the SDK by default and its Compose
file declares `8001:8001`. **That Compose file still defaults to the stable
`:main` image, and feature-branch pushes do not automatically publish an MCP
image.** Select an explicitly verified MCP-capable artifact or build from the
intended feature source first. An older image or Compose file may not contain
the feature. In a custom Compose service,
retain the WebUI mapping and add the MCP mapping:

```yaml
ports:
  - "8000:8000"
  - "8001:8001"
```

Restrict the publication to the trusted LAN with an appropriate interface bind
or host firewall. For bridge networking, use the **Docker host's LAN address**
in the configuration, not the container's bridge address:

```yaml
mcp:
  enabled: true
  host: "0.0.0.0"
  public_url: "http://192.168.1.50:8001/mcp"
```

`192.168.1.50` is illustrative; replace it with your Docker host. Keep `host` on a
container-local interface, normally `0.0.0.0`: the Docker host's address is not an
interface inside the container. If you publish a different host port, use that
port in `public_url`. Changing the container listener port also requires changing
the mapping's container port.

Recreate the selected service to apply a new port mapping while preserving both
persistent volumes. The repository's service name is `openhop-repeater`:

```bash
docker compose up -d --force-recreate openhop-repeater
```

For an intentional local source build, retain the same build override:

```bash
docker compose -f docker-compose.yml -f docker-compose.build.yml up -d --build --force-recreate openhop-repeater
```

Use the intended MCP-capable image/build; these commands do not make an old
image support MCP. A plain container restart cannot add a published port. Do not
use `down -v`, which removes data volumes. See [Docker Deployment](/projects/openhop-repeater/docker/)
for persistence and hardware mappings.

## 2. Check the running endpoint

Open **System → MCP** in the administrator dashboard.
The reviewed UI flattens the underlying Configuration/Access grouping into
System's menu; **Search menu… → MCP** or `/configuration?tab=mcp` also reaches
the enabled panel. A direct URL does not bypass the opt-in gate.
Confirm **Effective status: running** and the expected **Running URL**, with no
pending restart or monitoring-permission blocker. Use **Refresh status** after
an operator-controlled restart. An opted-in listener that fails remains visible
so you can read its status; disabled/absent MCP is hidden from navigation, search
and direct configuration tabs.

The **Edit** button offers only:

- **Bind address:** the local interface to listen on; default `0.0.0.0`.
- **Connection URL:** the URL clients use; leave blank for **Automatic** LAN
  detection. YAML calls this `public_url`; it means *advertised URL*, not public
  hosting. `0.0.0.0` is never a client destination.

Choose **Save** or **Cancel**. Saving does **not** restart or live-rebind the
listener. Restart separately and check the effective status again. If saving is
unconfirmed, use a fresh status read before attempting another save.

Set an explicit URL **before** issuing tokens. Changing an explicit URL or
switching between automatic and explicit URL mode requires replacement tokens.
A newly detected address in automatic mode does not by itself invalidate tokens.
A bind-only edit does not change token authority. Advanced port/path, origin,
network and limit settings are in the [MCP reference](/projects/openhop-repeater/mcp-reference/),
not this two-field editor.

## 3. Create one token per agent

Under **Agent tokens**:

1. Choose **Token type**: **Read-only** is the default; choose **Read/write** only
   when this agent should have explicit control authority.
2. Enter an **Agent name** of at most 128 characters. Use a descriptive name,
   not a password or token value.
3. Set **Expires in (days)** to an integer from **1–365**; the default is **365**.
4. Choose **Create token**. Creation is disabled until the running listener and
   saved configuration agree and monitoring is permitted.
5. In **Save this agent token now**, use **Copy token** or manually select the
   field. Store it through the client's secure credential input or as
   `OPENHOP_MCP_TOKEN` in the **tool runtime's** environment. Then choose
   **I've stored it — close**.

The secret is shown **once**; later lists contain only name, access/scope,
creation, expiry and last-use metadata. Do not put the token in a URL, YAML,
source, chat, setup prompt, shell arguments or diagnostic output. A desktop
application, background gateway or container may not inherit your shell's
environment; provision its actual runtime rather than printing the variable to
check it.

| Token type | Scope | Allowed actions |
| --- | --- | --- |
| Read-only | `openhop:read` | Bounded monitoring, saved/loaded inspection and non-mutating radio preview |
| Read/write | `openhop:read openhop:write` | The same reads plus the explicit configuration/control tools |

Read-only tokens cannot call write tools directly even if the agent knows their
names. Discovery hides them and the backend checks authority again before
handoff. Neither token can create credentials, run shell commands, install
plugins, access arbitrary REST endpoints or export full configuration/private
keys. Web JWTs, ordinary API keys and MCP tokens are different credentials.
See the [complete tool catalogue](/projects/openhop-repeater/mcp-tools/).

## 4. Connect and verify the agent

Under **Connect your agent**, choose **Copy setup prompt**. It contains the
running endpoint and connection instructions, **not the token**. Use **View or
manually copy setup prompt** if clipboard access is blocked on ordinary LAN HTTP.
Copy the token separately through the client's supported secure mechanism.

The generated prompt is the preferred starting point because it uses the
backend's actual endpoint. This shorter, secret-free example illustrates the
same initial verification; replace only the example URL:

```text
Connect this agent to my existing openHop Repeater MCP listener:
URL: http://192.168.1.50:8001/mcp
Transport: MCP Streamable HTTP
Authentication: dedicated agent bearer token from the supported secret store
or OPENHOP_MCP_TOKEN in the local tool runtime environment.

Reuse or update this client's existing connection without changing unrelated
settings. Use a native secret/environment reference for the Authorization
header; never print or embed the token in chat, argv, logs, URLs or source.
If secure credential handling or LAN access is unavailable, stop and explain.
Do not install another server, use OAuth, expose ports, change RF or restart
Repeater during connection setup.

Discover the running tools and their schemas. Make one bounded harmless read,
such as get_repeater_status when advertised, and report its actual nonsecret
status/availability. Discovery or a connected indicator alone is not enough.
Do not call a write tool or send radio traffic to test the connection.
Later controls require my explicit request and an actual write grant. For
radio topology changes, inspect saved versus loaded state, preview, save the
same batch with the current revision, and verify after an authorized restart.
Never automatically retry a write with an unknown outcome.
```

A successful setup means **configured → authenticated → discovered → an actual
read completed**. Report unavailable subsystems honestly. Status/cache values
do not prove RF reception or remote delivery. Only test other tools, controls
or clients when that additional work is intended.

### Codex CLI

With the credential already supplied securely to the Codex process, this writes
only its environment-variable **name** into the connection configuration:

```bash
codex mcp add openhop --url http://192.168.1.50:8001/mcp \
  --bearer-token-env-var OPENHOP_MCP_TOKEN
```

Alternatively, merge this entry into the client's TOML configuration:

```toml
[mcp_servers.openhop]
url = "http://192.168.1.50:8001/mcp"
bearer_token_env_var = "OPENHOP_MCP_TOKEN"
```

Choose one method; do not create duplicate entries. Do not use `codex mcp login`
for this token-only profile. See the [official Codex MCP guide](https://developers.openai.com/codex/mcp/).

### Claude Code

Merge this entry into the appropriate `.mcp.json`; retain the **literal** variable
reference and have Claude Code resolve it inside its process:

```json
{
  "mcpServers": {
    "openhop": {
      "type": "http",
      "url": "http://192.168.1.50:8001/mcp",
      "headers": {
        "Authorization": "Bearer ${OPENHOP_MCP_TOKEN}"
      }
    }
  }
}
```

Do not replace the reference with a literal token or expand it into a CLI
`--header` argument. Inspect `/mcp`, then require the actual harmless tool call.
See [Claude Code's environment expansion reference](https://code.claude.com/docs/en/mcp#environment-variable-expansion-in-mcp-json).
These are configuration examples, not a claim of end-to-end acceptance for every
client/version. Other agents should use their own native Streamable HTTP and
secure header-reference support, not copy another client's format blindly.

## Revoke, replace or disable

Use **Refresh tokens** to obtain current metadata. For the intended entry, choose
**Revoke…**, check the name/access in **Revoke agent token?**, then choose
**Revoke token** or **Cancel**. The UI confirms absence with a fresh metadata
read. Revoking one token does not revoke other agents or erase retained activity.

If token creation times out or returns an unverified result, **do not repeat it
blindly**: issuance may have succeeded. Refresh tokens and revoke the uncertain
entry before creating a replacement. Lost secrets cannot be recovered from their
stored hashes.

Set `mcp.enabled: false` and restart to stop MCP and hide its dashboard panel.
This does not implicitly revoke stored tokens. Existing-only owner list/revoke
and activity APIs remain available for [disabled-listener recovery](/projects/openhop-repeater/mcp-reference/#owner-api).
An administrator password change invalidates existing agent-token authority;
changing back to an earlier password does not revive those tokens.

## Troubleshooting

| Symptom | Check next |
| --- | --- |
| No MCP tab | The installed backend and bundled UI must contain the feature; merge boolean `mcp.enabled: true` into the active YAML and restart. `main`/`dev` alone do not contain the reviewed feature. |
| Starting or failed status | Read the actual readiness reason, service/container logs, SDK availability, bind/port conflicts and configuration validation. Use **Refresh status** after repair/restart, not another enable switch. |
| Token creation or prompt disabled | Resolve failed/loading status, monitoring disabled or pending restart; saved and running settings must match. |
| Connection URL is loopback or a container address | Use **Edit → Connection URL** with a reachable trusted-LAN endpoint; save, restart and issue replacements when the URL mode/resource changes. |
| Client cannot connect | Test reachability from the tool runtime, not the model provider; check Docker publication/firewalls and Streamable HTTP/header support. Do not expose the port to the internet. |
| `401 invalid_token` | Check expiry, revocation, administrator credential changes and resource URL changes. Use a dedicated replacement MCP token, not an API key/Web JWT/OAuth login. |
| `503 temporarily_unavailable` during verification | The server could not check the token, for example because storage/workers are busy. Keep the token; this is not a confirmed credential rejection. |
| Read works but writes are absent/refused | Confirm the issued token's actual Read/write grant and the operator's request. A form selection or successful preview does not upgrade an existing token. |
| Incomplete discovery or `response_too_large` | Follow MCP `nextCursor` pages; response limits can be too small for a single schema. See [limits](/projects/openhop-repeater/mcp-reference/#request-limits). |
| Activity appears missing or pending | Open **Agent activity**, use its own **Refresh**, and inspect recording health; see [MCP Activity History](/projects/openhop-repeater/mcp-activity/). |

## Next steps and source

- [MCP tools and radio workflows](/projects/openhop-repeater/mcp-tools/)
- [MCP activity history](/projects/openhop-repeater/mcp-activity/)
- [MCP configuration, owner API and development](/projects/openhop-repeater/mcp-reference/)
- [Reviewed native MCP source](https://github.com/openhop-dev/openhop_repeater/tree/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp)
- [Reviewed dashboard implementation](https://github.com/openhop-dev/openHop_RepeaterUI/blob/a17e3b9dcf8ee541682d0beb7d1c0778f826c825/src/components/configuration/MCPSettings.vue)
