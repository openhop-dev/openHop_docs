# Native MCP documentation coverage

## Source, delivery and scope

Reviewed 10 December 2026, separately from the dated cross-project source audit:

- Repeater implementation: `7ce84d8aae0e2d1df925b71df2bddce7fc420c58`.
- RepeaterUI: `a17e3b9dcf8ee541682d0beb7d1c0778f826c825`.
- Original documentation base: `8eabda76c2b212f118bf2b1dc9b0bd201e7e119e`.
- Both implementation snapshots were clean. No live Repeater, token, radio,
  credential, deployment or implementation changes are part of this docs task.

MCP is an optional **core feature inside openHop Repeater**, delivered through
normal `dev` → `main` integration and builds going forward. The maintainer's
intended product/release documentation is not a preview-distribution tutorial.
The exact pre-integration commits remain source provenance, not a requirement
for users to choose another branch and not a claim that integration or a release
has already happened. `docs-sources.json` now selects the reviewed native MCP
backend/UI contract for Repeater and its interactive owner-API reference.

The operator supplied the purpose and exposure policy: easy agent access to
packet history for mesh troubleshooting/diagnostics; strictly opt-in, disabled
by default, trusted local use only and not secure enough for World Wide Web
exposure. Public-internet hardening is planned but work has not started. Those
plans, bearer tokens or a public HTTPS proxy are not available public-exposure
protection. The overview and security/reference pages state this explicitly.

Evidence came from registered tools, typed/domain validation, settings,
lifecycle/storage, owner endpoints/OpenAPI, actual rendered UI paths/action
bindings, packaging and frontend provenance. Backend prose alone is not runtime
or navigation authority.

## Guide coverage

Guide paths below are within `src/content/docs/projects/openhop-repeater/`.

| Native feature/workflow | Guide | Implementation evidence |
| --- | --- | --- |
| Purpose, local-only opt-in and normal Repeater onboarding | `mcp.md` | `repeater/mcp/__init__.py`, `config.py`; operator's product/exposure requirements |
| Actual navigation, status and two-field Edit | `mcp.md` | UI `Sidebar.vue` flattens System descendants; `Configuration.vue` opt-in gate; `MCPSettings.vue` action bindings |
| Named RO/RW grants, exact scope/lifetime, one-time token and revoke | `mcp.md`, `mcp-reference.md` | `web/mcp_endpoints.py`, `mcp/tokens.py`; UI `MCPSettings.vue` |
| Secret-free prompt, secure environment references and bounded first read | `mcp.md` | Mounted prompt/bindings; official Codex/Claude references; CLI help without writing client configuration |
| All monitoring/preview and control tools | `mcp-tools.md` | `mcp/tools.py`, `controls.WRITE_TOOLS`; source-derived `catalogue.json` |
| Strict arguments, domain limits, bounded windows/cursors and aggregates | `mcp-tools.md` | `tools.py`, `controls.py`, `models.py`, `runtime.py`, `traffic.py` |
| Saved/loaded inspection, preview, revision-save and controlled restart/readback | `mcp-tools.md` | `radio_configuration.py`, `radio_pending.py`, `mcp/radio_schemas.py` |
| Radio actions, safe credential references and pending owner-edit conflicts | `mcp-tools.md` | Typed schemas, radio transaction/config-manager and owner RF/CAD/import paths |
| Cached diagnostics, physical egress/LBT and capabilities | `mcp-tools.md` | `mcp/diagnostics.py`, `capabilities.py`, engine/storage producers |
| Incoming reads, controls, protocol/transport requests and actor/outcome trust | `mcp-activity.md` | `mcp/http.py`, `traffic.py`, `activity.py`, UI `MCPActivityHistory.vue` |
| Batching, control barrier, health/gaps, retention and power loss | `mcp-activity.md` | `mcp/buffer.py`, `activity.py`, owner activity response and UI bindings |
| YAML defaults and every configurable limit | `mcp-reference.md` | `mcp/config.py` dataclasses and `_LIMIT_BOUNDS`; source reconciliation |
| Owner API, header-JWT boundary and disabled-state recovery | `mcp-reference.md`, `API-Reference.mdx` | `web/mcp_endpoints.py`, reviewed `web/openapi.yaml`, authentication/import/export code |
| Token resource/password invalidation and full-authority recovery | `mcp-reference.md` | `mcp/tokens.py`, `store.py`, authentication and credential-epoch handling |
| Normal native/Docker delivery, port/URL gates and matching UI | `mcp.md`, `mcp-reference.md` | Extras/updater selectors, Dockerfile/Compose, `frontend-build.json` |
| SDK-free versus enabled development and separate evidence layers | `mcp-reference.md` | Optional imports, package extras and backend/UI contracts |

## Exhaustive contract reconciliation

`catalogue.json` records all 17 registered tools: ten read/preview tools and seven
controls, all seven radio actions, six owner method/path pairs across five paths,
and ten configurable limit keys. Tool/action tables, defaults and limit ranges
are reconciled against source. No native resources/templates/prompt catalogue
are registered; the copied dashboard setup prompt is onboarding text.

Saved configuration, loaded configuration, cached diagnostics, actual hardware
state and RF/remote-delivery evidence remain distinct. Domain UTF-8/discrete
bandwidth constraints can be tighter than broad input schemas. History interval
limits bound window width, not the oldest retained date. Pending activity is not
durable history or a missing-request counter. The 30-second flush target is not
a guaranteed power-loss window or SD-card lifetime promise.

## Integration and maintenance

`crosslinks.json` records all 21 required existing-page additions and 14
contextual-component decisions. MCP is presented as native throughout navigation,
overviews, setup, configuration, diagnostics, security, persistence and development.
Other components' manifests or installed images are not assumed updated merely
because Repeater supports MCP. Historical release notes remain historical.

The normal interactive API viewer and checked-in `public/openapi/repeater.yaml`
now include MCP's owner endpoints from the reviewed source. Native tools still
use Streamable HTTP discovery; no `/api/mcp/<tool-name>` routes are invented.
Existing routes and invisible heading aliases preserve incoming links without
showing obsolete availability labels.

## Verification

- The pinned-runtime build completed with 73 HTML pages and Pagefind search.
- All 16 documentation tests passed, including four native-MCP regressions for
  core-feature wording, purpose/opt-in/local-only policy, every owner operation
  and matching source refs. The owner-API test first failed against the older
  specification, then passed after normal reviewed-source synchronization.
- The required-YAML checker reported 8,987 internal targets and no errors.
  Supported Bash/Python/YAML/JSON examples parsed; the new client TOML and literal
  secret/environment references are checked separately without credentials.
- Source reconciliation still accounts for every native tool/action/owner
  operation, configuration default and limit, and the bundled UI provenance.
- All 25 revised article routes returned HTTP 200 with native MCP wording and no
  preview-distribution labels. All 73 prior route/anchor inventories survived,
  including invisible aliases for older incoming links.
- All four guides passed 16 desktop/mobile/theme combinations without horizontal
  page overflow. The normal Swagger viewer rendered all 183 reviewed operations,
  including the six MCP owner operations, without parser errors or duplicates.
  No API operation was executed. A docs build is not package-install, native-
  client, RF or production acceptance.
- The original MCP content review preserved the dependency and publishing
  settings. A subsequent authorized CI repair overrides only `css-what` to 8.1.0;
  every other locked package, framework version and runtime pin remains unchanged.
  Both SVGO and its CommonJS selector consumer use the fixed parser.
- Full and production-only audits now report zero vulnerabilities. Four real
  parser/SVG compatibility tests run in CI before the unchanged moderate-severity
  audit gate; all 16 documentation tests still pass. All 187 generated files are
  byte-identical to the approved pre-repair build. That parser repair did not
  change publishing settings or the production-promotion boundary.
- A later authorized workflow cleanup removes the redundant GitHub Actions Pages
  publisher. GitHub now performs full-project, read-only validation for every
  file change on `dev`/`main` and pull requests; tests, SVG checks, audit, build,
  complete route/example checks and PR artifacts remain. Regression contracts
  prohibit path filtering, skipped required checks and Git/Cloudflare publishing
  commands. The actual Workers publisher and `wrangler.toml` remain unchanged.
