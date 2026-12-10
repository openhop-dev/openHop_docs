---
title: Source Baseline and Maintenance
description: The implementation revisions reviewed for openHop documentation, how stable and development instructions differ, and how contributors keep the guides current.
---

These guides describe committed implementation, not a maintainer's dirty local
experiments. **Last cross-project source review: 7 December 2026; native MCP
integration review: 10 December 2026.** Stable `main` is the default installation
path; instructions that deliberately use `dev` identify it as development code.
MCP is documented as an optional core Repeater capability for normal builds
going forward, not as a separately installed project or distribution channel.

## Reviewed implementations

| Component | Source revision |
| --- | --- |
| openhop_repeater, including native MCP | [`7ce84d8aae0e`](https://github.com/openhop-dev/openhop_repeater/tree/7ce84d8aae0e2d1df925b71df2bddce7fc420c58) |
| openHop_RepeaterUI, including MCP controls | [`a17e3b9dcf8e`](https://github.com/openhop-dev/openHop_RepeaterUI/tree/a17e3b9dcf8ee541682d0beb7d1c0778f826c825) |
| openhop_core | [`7a38fb59ef4a`](https://github.com/openhop-dev/openhop_core/tree/7a38fb59ef4aea75b8d8532e21550a1e0ecb9a33) |
| openhop_modem | [`589f3f495709`](https://github.com/openhop-dev/openhop_modem/tree/589f3f495709ba75839f7d13fef545a5b7948b2a) |
| openHop-Modem-Flasher | [`be3e9a8b4e88`](https://github.com/openhop-dev/openHop-Modem-Flasher/tree/be3e9a8b4e88a819cdaa8d78b023e26abe832c1e) |
| openHop-HA-Integration | [`8207a9ff3303`](https://github.com/openhop-dev/openHop-HA-Integration/tree/8207a9ff3303861768d93d234015ac609a9510b8) |
| openHop-HA-Add-on | [`42de78d59af0`](https://github.com/openhop-dev/openHop-HA-Add-on/tree/42de78d59af0e0066333378e2f0d0609ec55d914) |
| OpenHop-Unraid-App | [`d5d46dab94ca`](https://github.com/openhop-dev/OpenHop-Unraid-App/tree/d5d46dab94ca5dbb280d3f15c17f55d873956be9) |
| openhop-plugin-catalogue | [`0a85c0d7bbef`](https://github.com/openhop-dev/openhop-plugin-catalogue/tree/0a85c0d7bbeff80f91a0c1d402ed0086b414d046) |

The machine-readable source inventory is
[`docs-sources.json`](https://github.com/openhop-dev/openHop_docs/blob/dev/docs-sources.json).
The standalone RepeaterUI is the authority for interface labels and navigation;
the frontend bundled with a particular installed package can lag it. Check the
installed version and update normally when a control is missing. A source-review
commit records implementation provenance, not proof that every older package or
image already contains the same code.

Source review does not certify every physical board, antenna installation or
operating-system installer. In particular, RF connectivity and a tested restore
need their own real-world verification. The guides explain what to check rather
than treating a successful save as proof of hardware behavior.

## Development-channel cross-check

This **7 December 2026** comparison is retained as a historical pre-integration
baseline. It compares stable Repeater `633bced4a997` and RepeaterUI `0522d554d0e2`
with the development revisions below, not with the newer native MCP review above.

| Component | Reviewed `dev` revision | Difference from stable `main` at that review |
| --- | --- | --- |
| Repeater | [`12e3569b8e0a`](https://github.com/openhop-dev/openhop_repeater/tree/12e3569b8e0a8c7ba93cb290feabbe9f2aa40038) | The three Core dependency declarations in `pyproject.toml` track Core's Git `dev`; application code and OpenAPI were identical to that stable snapshot. |
| RepeaterUI | [`9aa488dcf979`](https://github.com/openhop-dev/openHop_RepeaterUI/tree/9aa488dcf97993d8475160d8dfae8f304f6b9f6a) | Identical source tree to that stable snapshot. |
| Core, as Repeater `dev`'s dependency | [`95fd8f0aa719`](https://github.com/openhop-dev/openhop_core/tree/95fd8f0aa719a648e5ad13fe009313530b8d6748) | Development version `1.1.5.dev0` instead of `1.1.4`, plus the matching version test; no additional feature code at that review. |

A later development install can obtain a newer Repeater or Core commit. Record
**both** installed revisions when testing or reporting a development build; a
Repeater version alone is not reproducible. The normal `dev` → `main` flow carries
new core capabilities, including MCP, into subsequent normal builds. Stable
installation instructions still use `main`.

See [Releases and development history](/projects/openhop-repeater/changelog/)
and [Backups, updates and recovery](/projects/openhop-repeater/backup-and-updates/)
before changing channels.

<span id="mcp-feature-branch"></span>

## Native MCP source review

**Reviewed 10 December 2026:** MCP is an optional built-in Repeater feature. These
guides are prepared alongside its integration into the normal `dev` → `main`
release flow; users do not select a separate MCP branch or install another
server. The exact pre-integration commits below remain the evidence for the
reviewed behavior, not an assertion that the code merge or a particular release
has already happened.

| Component | Reviewed implementation revision |
| --- | --- |
| Repeater backend, native tools and owner API | [`7ce84d8aae0e`](https://github.com/openhop-dev/openhop_repeater/tree/7ce84d8aae0e2d1df925b71df2bddce7fc420c58) |
| Standalone RepeaterUI controls and activity panel | [`a17e3b9dcf8e`](https://github.com/openhop-dev/openHop_RepeaterUI/tree/a17e3b9dcf8ee541682d0beb7d1c0778f826c825) |

The backend's tracked `frontend-build.json` identifies that same UI revision.
That establishes source provenance, not which package/image is installed on a
particular device or native-client acceptance. The guides cover manual
enablement, scoped agent tokens, secure connection setup, bounded reads/controls,
saved-versus-loaded radio management, request activity, owner-only APIs, limits,
persistence and recovery. MCP remains **strictly opt-in and local-only**.

Start with [Connect an Agent with MCP](/projects/openhop-repeater/mcp/), then use
[Tools and Radio Workflows](/projects/openhop-repeater/mcp-tools/),
[Activity History](/projects/openhop-repeater/mcp-activity/) and
[Configuration and Owner API](/projects/openhop-repeater/mcp-reference/).
`reviewed_features.mcp` in `docs-sources.json` records the scoped capability
review; the main Repeater source entry also includes this reviewed implementation.
The normal OpenAPI sync and interactive viewer therefore include MCP's owner
endpoints. Native agent-tool schemas are still discovered from the running MCP
listener, not invented as REST routes.

## Find the current task guide

- [Start here](/start-here/) identifies which project and installation path you need.
- [Multiple radios and sector antennas](/projects/openhop-repeater/multi-radio/) separates basic multi-radio from the exactly-two-radio fan-out features.
- [MCP agent setup](/projects/openhop-repeater/mcp/) explains Repeater's built-in, strictly opt-in local agent interface.
- [Backups, updates and recovery](/projects/openhop-repeater/backup-and-updates/) separates configuration exports from persistent-state backups.
- [Repeater's documentation directory](/projects/openhop-repeater/home/) lists every operator and reference topic.

Existing public routes and heading aliases are retained. Older incoming links,
including the hardware page's
[multiple-radios anchor](/projects/openhop-repeater/hardware-setup/#multiple-radios),
continue to resolve to the current task guide.

## Keep the docs current

For a feature or release change:

1. Inspect the committed implementation, configuration schema, tests and UI for
   the relevant project. Record the reviewed revision in `docs-sources.json`.
2. Update the operator task guide first: prerequisites, exact controls, save/apply
   behavior, verification and recovery. Update the YAML/API reference too when
   its contract changed. Do not hide ordinary setup inside an API tutorial.
3. Search the rest of the docs for superseded labels, commands and screenshots.
   Preserve useful old routes/anchors or leave an explicit compatibility link.
4. Add a new Repeater page to its task group in `astro.config.mjs`; other project
   sections remain auto-generated. Link the guide from the relevant overview.
5. Synchronize OpenAPI from the same reviewed Repeater revision, not an unrelated
   dirty sibling checkout. Without a sibling checkout, the build uses the
   checked-in spec. See the repository's
   [local-development guide](https://github.com/openhop-dev/openHop_docs/blob/dev/LOCAL_DEVELOPMENT.md).
6. Build the site and run `python3 scripts/check-docs.py` from the repository root.
   This checks generated internal targets/anchors and syntax of supported code
   fences; it does not run installer commands, contact radios or certify runtime
   behavior. Preview the built artifact and inspect changed routes and search.
7. Submit documentation contributions against the Docs repository's `dev`
   branch. Publication to the live site is a separate maintainer action.

When reporting a correction, include the installed version, page URL, what the
page says and what you observed. Remove credentials, private identity keys and
operational identifiers from examples and screenshots.
