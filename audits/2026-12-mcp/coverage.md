# MCP feature-to-guide coverage

## Source and scope

Reviewed 10 December 2026, separately from the earlier stable cross-project audit:

- Repeater `feat/mcp`: `7ce84d8aae0e2d1df925b71df2bddce7fc420c58`.
- RepeaterUI `feat/mcp`: `a17e3b9dcf8ee541682d0beb7d1c0778f826c825`.
- Documentation base: `8eabda76c2b212f118bf2b1dc9b0bd201e7e119e` (`dev`).
- Both source snapshots were clean. No implementation, live-device, token, radio,
  service, publishing or deployment changes form part of this documentation task.
- `docs-sources.json` records these under `reviewed_features.mcp`; existing stable
  refs and the stable OpenAPI sync target remain unchanged.

The operator supplied the purpose and current exposure policy: easy agent access
to packet history for mesh troubleshooting/diagnostics; strictly opt-in, local
use only, not secure enough for World Wide Web exposure. Public-internet hardening
is planned but work has not started. The overview and security reference state
that policy explicitly; it is not misrepresented as implemented protection.

Implementation evidence came from registered tools, typed/domain validation,
configuration readers, lifecycle/storage, owner endpoints/OpenAPI, actual rendered
UI paths/action bindings, packaging and frontend provenance. Backend prose alone
was not treated as implementation or navigation authority.

## New guides

All paths below are within `src/content/docs/projects/openhop-repeater/`.

| Feature/workflow | Guide | Implementation evidence |
| --- | --- | --- |
| Purpose, local-only opt-in, branch availability and onboarding | `mcp.md` | `repeater/mcp/__init__.py`, `config.py`; operator's exposure-policy requirement |
| Correct visible navigation, status and two-field Edit | `mcp.md` | UI `Sidebar.vue:185–200` flattens System descendants; `Configuration.vue` gates mounting; `MCPSettings.vue` binds Edit/Save/Refresh |
| Named RO/RW tokens, exact scope, lifetime, one-time copy and revoke | `mcp.md`, `mcp-reference.md` | `repeater/web/mcp_endpoints.py`, `repeater/mcp/tokens.py`; UI `MCPSettings.vue` |
| Secret-free prompt, secure environment references and bounded first read | `mcp.md` | UI copied prompt/bindings; current official Codex and Claude Code references; CLI help read without writing client configuration |
| All registered monitoring/preview and write tools | `mcp-tools.md` | AST inventory of `repeater/mcp/tools.py`, `controls.WRITE_TOOLS`; see `catalogue.json` |
| Strict arguments, domain-specific limits, windows, packet continuation, aggregates | `mcp-tools.md` | `tools.py`, `controls.py`, `models.py`, `runtime.py`, `traffic.py` |
| Inspect/preview/revision-save/authorized restart/readback | `mcp-tools.md` | `repeater/radio_configuration.py`, `radio_pending.py`, `mcp/radio_schemas.py` |
| Seven radio operations, safe TCP credential references and pending-owner conflicts | `mcp-tools.md` | `radio_schemas.py`, `radio_configuration.py`, `config_manager.py`, owner RF/CAD/import paths |
| Cached diagnostics, egress/LBT evidence and implementation/device capability distinctions | `mcp-tools.md` | `mcp/diagnostics.py`, `capabilities.py`, engine/storage producers |
| Every incoming read/control/protocol/transport request, actor trust and actual outcomes | `mcp-activity.md` | `mcp/http.py`, `traffic.py`, `activity.py`, UI `MCPActivityHistory.vue` |
| Pending versus durable, batching, control barriers, health/gaps, retention, power loss | `mcp-activity.md` | `mcp/buffer.py`, `activity.py`, owner activity response and mounted UI bindings |
| YAML settings and every configurable request limit | `mcp-reference.md` | `mcp/config.py` dataclasses and `_LIMIT_BOUNDS`; reference YAML/table reconciled programmatically |
| Every owner method/path, header-JWT boundary and disabled-state recovery | `mcp-reference.md` | `web/mcp_endpoints.py`, feature `web/openapi.yaml`, shared authentication/import/export paths |
| Token-resource/password invalidation and complete-authority backup | `mcp-reference.md` | `mcp/tokens.py`, `store.py`, `authentication.py`, credential-epoch handling |
| Native first-upgrade extras, Docker SDK/port/URL gates and bundled UI provenance | `mcp.md`, `mcp-reference.md` | `pyproject.toml`, updater/helper selectors, Dockerfile/Compose/publishing workflow, `frontend-build.json` |
| SDK-free versus enabled development lanes and evidence boundaries | `mcp-reference.md` | optional imports, tests, package extras and separate backend/UI contracts |

## Reconciled inventories and corrections

`catalogue.json` records the actual source-derived 17-tool catalogue: ten
read/preview tools and seven controls, all seven radio actions, all six owner
method/path pairs across five paths, and ten configurable limit keys. The tool
and action tables were compared with the source sets; defaults and every limit
range were compared with the pure settings definitions. No native resources,
resource templates or prompt catalogue are registered. Dashboard setup text is
not an exported MCP prompt.

The source audit corrected several easy-to-copy mistakes:

- The visible feature UI is **System → MCP**, not the logical nested
  Configuration/Access hierarchy still used in backend prose. Direct route:
  `/configuration?tab=mcp`; opt-in gating still applies.
- Both RF writers save for restart. Loaded configuration, cached diagnostics,
  hardware registers and RF/remote-delivery evidence are separate.
- The history-hour cap limits interval width, not the oldest retained date.
  UTF-8/domain limits and discrete bandwidth validation can be tighter than the
  broad input schema.
- Reads are included in activity; normal buffered Pending save is not a gap.
  Thirty seconds is not a hard power-loss window or SD-lifetime claim.
- Feature Docker source declares the SDK and port, but Compose defaults to
  `:main` and feature pushes do not automatically publish an MCP image.
- The backend's bundle provenance identifies the reviewed UI commit. This does
  not establish an installed image, every client, live endpoint or RF acceptance.

## Existing-page integration

`crosslinks.json` retains the page-census decisions. All 21 required MCP-related
existing pages received scoped additions/links, with stable installation defaults,
release claims, routes and existing heading anchors preserved. Fourteen contextual
pages in surrounding components were deliberately left unchanged: a Core/modem,
HA or Unraid page is not proof of an MCP-capable distribution, and they do not
need a duplicate agent guide. The new guides centralize the conditional contract.

The homepage has a task link, not an MCP hero redesign. The explicit Repeater
sidebar includes all four new guides. The stable interactive REST viewer and raw
`public/openapi/repeater.yaml` stay on the reviewed stable source; the MCP owner
reference links its exact feature OpenAPI separately. There are no invented
`/api/mcp/<native-tool-name>` endpoints.

## Validation boundary

Documentation validation builds the real site and checks generated routes,
anchors/assets and supported Bash/Python/YAML/JSON examples. The new client TOML
example is parsed separately with `tomllib`, and its environment-variable name
and Claude's literal secret reference are checked without credentials. Existing
fixture tests cover the sync/link/maintenance tools. Baseline generated targets
are compared against the finished build, including old external bookmark anchors.

Local preview verification checks the four new routes, overview purpose and
public-exposure warning, sidebar, search, both themes and narrow/wide layouts.
It must not execute Swagger operations, connect an actual agent, rotate tokens,
restart a Repeater or send RF. A successful docs build is not implementation,
package-install, native-client or production-deployment acceptance.

### Verified local result

- The final pinned-runtime build completed: 73 HTML pages with Pagefind search.
- All 12 documentation-tool fixture tests passed.
- The final required-YAML checker reported 8,986 internal targets and no errors;
  supported Bash/Python/YAML/JSON examples parsed. The new client TOML was parsed
  separately, without executing client configuration or supplying credentials.
- Source reconciliation covered every registered tool, action, owner operation,
  configuration default and request-limit range in `catalogue.json`.
- All 25 changed/new rendered routes returned HTTP 200 with MCP content in the
  main article, not merely in the shared sidebar. The six overview-purpose and
  exposure-policy markers were verified in both HTTP and the browser DOM.
- All 69 baseline route/anchor inventories were retained. The raw stable OpenAPI
  served by the preview matches the unchanged reviewed checked-in specification.
- All four new guides were checked at desktop/mobile widths in both themes
  (16 route/size/theme combinations), with no page-width overflow; all four
  were found through rendered search results. Mobile menu-to-guide navigation
  and automatic menu closure were exercised.
- The desktop overview/tools and mobile local-only warning were visually
  inspected. Final rebuilt text and correct RF units were read back afterward.
- `git diff --check` passed. No dependency, workflow, stable-specification or
  publishing configuration changes were introduced. At this pre-publication
  verification checkpoint, the work was local and uncommitted; the remote Docs
  `main` and `dev` refs were read back unchanged. Later branch publication and PR
  checks are separate from these local validation results.
