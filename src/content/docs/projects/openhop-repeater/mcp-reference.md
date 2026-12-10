---
title: MCP Configuration and Owner API
description: Advanced YAML settings, request limits, owner-only REST management, credential lifecycle, backup/recovery and native MCP development boundaries.
---

:::caution[Advanced reference for the MCP feature branch]
This is the reviewed upstream **`feat/mcp`** contract, not the stable Repeater
configuration/API baseline. Normal onboarding is dashboard-first in
[Connect an Agent with MCP](/projects/openhop-repeater/mcp/). The
[stable interactive API viewer](/projects/openhop-repeater/api-reference/)
intentionally retains its reviewed `main` specification.
:::

## Configuration

Merge this reference block into the active YAML only on an MCP-capable build.
These are the reviewed **defaults**, so it deliberately leaves MCP disabled:

```yaml
mcp:
  enabled: false
  host: "0.0.0.0"
  port: 8001
  path: "/mcp"
  public_url: ""
  allowed_origins: []
  additional_lan_cidrs: []
  permissions:
    monitoring: true
  limits:
    max_concurrent_calls: 4
    max_pending_calls: 4
    request_timeout_seconds: 15
    auth_request_timeout_seconds: 8
    max_concurrent_auth_requests: 4
    max_agent_tokens: 128
    max_rows: 200
    max_history_hours: 168
    max_request_bytes: 65536
    max_response_bytes: 65536
```

All listener/permission/limit changes need a Repeater restart. The two-field
WebUI connection editor submits only `host` and `public_url`; it cannot enable
MCP, change authentication, edit the port/path or serve as an arbitrary YAML
editor. Use actual booleans/integers, not strings. There is no `mcp.auth`, OAuth
client/grant configuration or owner-consent/registration workflow.

| Setting | Meaning and validation |
| --- | --- |
| `enabled` | Defaults false; only boolean true opts in. Disabled startup does not load the SDK, bind a socket or initialize token authority. |
| `host` | Local bind IP/hostname, default all IPv4 interfaces. It is not the advertised client destination. |
| `port` | Integer 1–65535, default 8001. Must not overlap the enabled WebUI listener. |
| `path` | Canonical nonempty absolute resource path, default `/mcp`; no traversal, query or reserved-route collision. |
| `public_url` | Empty means automatic endpoint detection at startup. An override must be a canonical absolute HTTP(S) URL with the exact configured path, no userinfo/query/fragment. It does not enable TLS or public hosting. |
| `allowed_origins` | Additional canonical browser origins, each without a path; at most 64 entries. Non-browser agents do not need an Origin header. This is separate from WebUI `web.cors_enabled`. |
| `additional_lan_cidrs` | At most 64 specific additional local-network prefixes; not an unrestricted public-network exemption. |
| `permissions.monitoring` | Defaults true. Gates **all tool admission, including controls**, independently of token write scope. Not a read/write role selector. |

URL overrides must already be canonical; the parser rejects, rather than silently
repairs, changed case/default-port spellings or extra slashes. Use the backend's
reported effective endpoint verbatim. `public_url` only advertises an address:
it does not create DNS, TLS, routing, Docker publication or a listening interface.

Automatic detection first uses the local outbound-route source address without
sending a probe; otherwise it chooses a single unambiguous up LAN interface or
falls back to loopback. Multihomed/VPN/container installations should verify the
result instead of assuming it is agent-reachable. For Docker bridge mode, see
[host publication and URL selection](/projects/openhop-repeater/mcp/#docker-publish-the-port-and-advertise-the-host).

## Network and credential boundaries

**The current MCP implementation is strictly opt-in and for trusted local use
only. Do not expose it to the World Wide Web: it is not secure enough for public
exposure.** Public-internet hardening is planned, but work has not started.
HTTP(S) URL syntax, bearer tokens or a public HTTPS proxy do not establish that
hardening or authorize internet-facing deployment.

The native listener checks the **actual socket peer**, not forwarded-header
claims. Built-in admitted ranges are loopback, RFC1918 IPv4, IPv6 unique-local
`fc00::/7` and CGNAT `100.64.0.0/10`. Host and Origin protections remain active.
Specific extra local prefixes can be configured when needed, without making an
untrusted/public network safe. Plain HTTP still exposes bearer headers and results
to anyone able to observe that network path.

Browser preflights can request `Authorization`, `Content-Type`,
`MCP-Protocol-Version`, `Mcp-Method` and `Mcp-Name`; other requested headers are
refused. Do not enable broad WebUI CORS or weaken global client security to work
around an MCP Host/Origin or LAN-reachability failure.

Tokens have creation-time `read_only` (`openhop:read`) or `read_write`
(`openhop:read openhop:write`) grants. Authority is separate from owner Web JWTs,
ordinary administrator-equivalent API keys and modem credentials. Agent tokens
cannot upgrade their own access or administer credentials.

- Tokens are hashed in private persistent state, not stored as plaintext YAML.
- Automatic-mode authority follows the local store and MCP path, not a transient
  DHCP address. A newly detected IP after restart does not itself require token
  replacement.
- Explicit URL overrides are exact resource bindings. Changing an override or
  switching between automatic and explicit mode requires new tokens; revoke
  retired ones. Changing only the bind address does not change that resource.
- Every committed administrator password change invalidates existing Web sessions
  and MCP agent tokens through device-local credential authority. Returning to an
  old password does not revive old tokens, even if MCP was disabled during the
  changes. The local credential-epoch marker is not exported/imported.
- Expiry/revocation and loaded enablement/permissions are rechecked before tool
  handoff, including after waiting for admission. A successful discovery is not a
  lasting authorization to write.

## Request limits

| `mcp.limits` key | Default | Allowed integer range |
| --- | --- | --- |
| `max_concurrent_calls` | 4 | 1–32 |
| `max_pending_calls` | 4 | 0–128 |
| `request_timeout_seconds` | 15 | 1–120 |
| `auth_request_timeout_seconds` | 8 | 1–60 |
| `max_concurrent_auth_requests` | 4 | 1–32 |
| `max_agent_tokens` | 128 | 1–4096 |
| `max_rows` | 200 | 1–200 |
| `max_history_hours` | 168 | 1–168 |
| `max_request_bytes` | 65536 | 1024–1048576 |
| `max_response_bytes` | 65536 | 1024–1048576 |

These are bounded admission/response budgets, not promises of processing capacity.
A control can still be running after the response deadline. Do not turn a timeout
into automatic retry. `401 invalid_token` means verification checked and refused
the credential; `503 temporarily_unavailable` means verification could not be
completed, for example due to busy workers/storage. Keep the credential in the
latter case instead of treating overload as token expiry.

Tool definitions are larger than simple read results. `tools/list` uses standard
MCP `nextCursor` pagination when needed; clients must follow it to see all tools.
A response budget smaller than one definition returns `503 response_too_large`
instead. Keep the default byte budget unless you understand the client/schema
requirements. Row/history ceilings do not authorize an unbounded export.
`max_history_hours` bounds a query's interval width, not the oldest date that may
be requested from retained storage.

## Owner API

These operations run on the existing **WebUI/API listener**, normally port
`8000`, **not the agent listener** on `8001`. Each requires an actual owner Web
JWT in the **Authorization header**. Ordinary `X-API-Key` credentials, agent
bearers and query-string JWTs do not qualify; refusal uses
`owner_session_required`. Responses are `no-store`.

| Method and route | Contract |
| --- | --- |
| `GET /api/mcp/settings` | Safe desired settings and effective runtime state/endpoint/restart requirement. No secrets. |
| `POST /api/mcp/settings` | Requires **both** `host` and `public_url`, and no other fields. Saves connection overrides only for an already enabled installation. Inspect `success`, `data.saved` and runtime restart state; then confirm with a fresh settings GET. |
| `GET /api/mcp/tokens` | Grant metadata only; never raw tokens or hashes. |
| `POST /api/mcp/create_token` | Required `name` (nonblank, at most 128 characters) and explicit `access` (`read_only` or `read_write`); optional integer `expires_days` (1–365, default 365). Returns the raw secret **once** after readiness checks. |
| `POST /api/mcp/revoke_token` | Requires the metadata `id`. Confirm absence with a fresh token-list read, not just a mutation response. |
| `GET /api/mcp/activity` | Newest-first retained/pending history. Optional `limit` (1–50, default 20) and exclusive `before_id`; when `has_more`, use `next_before_id`. It is not an offset. |

Use a supported secure client for owner automation; do not put real JWTs in
copyable curl arguments or share raw token-creation responses. If a creation or
settings response is uncertain, read back before another intentional write.
`save_unconfirmed` can accompany known `saved: true`; it is not proof nothing
changed.

Existing-only token list/revoke and activity reads work while the listener is
disabled, without loading the SDK or creating/repairing a fresh authority. A
missing/invalid store is an error, **not an empty successful list**. This is the
recovery path when YAML disablement hides the MCP panel. Enabling/repairing the
listener is separate from revoking existing credentials.

Activity times are fractional Unix **seconds**, not milliseconds. Recording
health is scoped to the current listener. Consumers must preserve nullable effects,
verified/unverified actor metadata and pending/durable/unconfirmed recording
states rather than interpreting HTTP 200 as tool success. Response headers
`X-OpenHop-MCP-Activity-Recorded` and `X-OpenHop-MCP-Activity-State` confirm only
history recording. `false` with `pending` is normal buffered activity. See
[Activity History](/projects/openhop-repeater/mcp-activity/) for retention, gaps
and power-loss semantics.

The MCP branch's complete [owner OpenAPI contract](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/web/openapi.yaml)
is separate from native tool schemas advertised through `tools/list`. Do not
invent `/api/mcp/<tool-name>` REST endpoints or assume the stable viewer contains
these feature-branch routes.

### Configuration import and secret export

On this branch an actual owner header-JWT session is also required to export
`include_secrets=true`, import an added/changed MCP section or replace the admin
password/JWT secret, and execute the web CLI `password` command. API keys cannot
be exchanged for an owner session through `/auth/refresh`.

Redacted exports and imports that leave those protected values unchanged remain
available to API-key automation. First-run restore may ignore an MCP section
that only repeats disabled defaults, retaining the local section; enabled or
customized MCP requires a logged-in owner. Configuration import cannot recover
lost token secrets or the external token authority.

## Backup and recovery

Preserve the **complete `storage.storage_dir/mcp` tree**, together with matching
configuration, identities and deployment information, in a consistent stopped-
service or storage-supported backup. Token authority has private keys/anchors
as well as its database; copying just one database or recreating a missing key
is not credential recovery. Activity state is separate under `mcp/activity`.
A dashboard config export, even **Full Backup**, does not collect these files.

Preserve service-readable ownership and restrictive modes. The storage root may
resolve through a symlink to another volume, but `mcp`, `mcp/activity` and their
files must not themselves be symlinks. Do not loosen permissions, delete the
whole state directory, rotate all tokens or repair an unknown database merely
to make startup pass. Diagnose the actual store/permission error and use a
protected matching backup or deliberately replace affected credentials.

Backups are not tested restores. Test recovery off-air and verify owner access,
listener readiness, a bounded authenticated read and retained history separately.
For an exposed/lost single token, revoke that grant and issue a replacement;
there is no plaintext-secret retrieval operation.

## Packaging and development

The implementation belongs to `repeater/mcp/` in the Repeater repository.
The reviewed branch pins optional SDK **`mcp==2.3.0`** in the `mcp` extra; Linux
native `hardware` installs include it too, including the extra requested by the
older native WebUI updater. Missing defaults are added disabled and preserve
explicit operator settings. This delivery support does **not** make the feature
available through the ordinary `main`/`dev` channel before it is integrated.

Docker defaults `INSTALL_MCP=1`, includes the SDK and declares/publishes the
listener port in its Dockerfile/Compose files. `INSTALL_MCP=0` remains an SDK-free
custom build; rebuild it with the SDK before opting in. Image contents, port
publication and YAML enablement are three independent gates. The reviewed backend
bundle records the matching UI source commit in `frontend-build.json`; installers
and the Dockerfile ship those built assets rather than fetching/building UI source.

For feature development, use an isolated checkout/environment and install the
enabled-suite dependencies:

```bash
git clone --branch feat/mcp https://github.com/openhop-dev/openhop_repeater.git
cd openhop_repeater
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,mcp]"
python -m pytest -q tests/test_mcp_config.py tests/test_mcp_disabled.py tests/test_mcp_token_only_contract.py
python scripts/check_openapi_contract.py --strict-methods
```

This clones the moving feature branch for development; record the resolved SHA.
It is not a production deployment recipe. An SDK-free `.[dev]` environment can
test disabled/configuration paths, but does not establish enabled MCP acceptance.
Use disposable storage and null/no-TX fixtures; do not run the daemon against
production YAML/radios for a documentation check.

Run the [normal development gates](/projects/openhop-repeater/development/) as
well as relevant MCP tests. Owner-REST changes require OpenAPI and generated UI
client updates. Native-tool changes require their actual advertised schema and
RO direct-call-denial coverage, not only discovery tests. Keep UI controls in
the standalone RepeaterUI source and generate matching bundles deliberately.
A source test, built wheel/image, installed endpoint, native-client call and RF
behavior are **different verification layers**; none should be inferred from
another or from historical acceptance of an earlier branch snapshot.

## Implementation references

- [SDK-free settings parser and bounds](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/config.py)
- [Owner handlers](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/web/mcp_endpoints.py)
- [Private authority store](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/repeater/mcp/store.py)
- [Packaging extras](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/pyproject.toml) and [Dockerfile](https://github.com/openhop-dev/openhop_repeater/blob/7ce84d8aae0e2d1df925b71df2bddce7fc420c58/dockerfile)
