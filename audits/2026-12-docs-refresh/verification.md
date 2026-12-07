# openHop documentation refresh verification

## Scope

- Reviewed every one of the 63 original documentation pages against committed upstream implementation.
- Refreshed all six project sections: Core, Repeater, Modem, HA Integration, HA Add-on and Unraid.
- Added five pages: Start Here; Multiple Radios and Sector Antennas; Traffic Policies; Backups, Updates and Recovery; Source Baseline and Maintenance.
- Source revisions are recorded in `../../docs-sources.json`; per-page coverage and source paths are in `coverage.json`.
- Retained the original routes and 475 original level-two heading targets, including compatibility anchors for moved material.

## Changes

- Task-oriented homepage, onboarding and Repeater sidebar; dedicated multi-modem/sector guide, linked from installation and platform guides.
- Correct distinction between a basic multi-radio list (no fixed four-radio cap in the reviewed factory/editor), one-other-radio bridge routing and exactly-two-radio fan-out.
- Current stable-main install/upgrade/platform instructions; explicit development-channel alternatives and platform-specific storage/device/credential behavior.
- Current Modem board/flasher/platform limits and known Ethernet-token/LAN-filter limitations. Source capability is kept separate from published release assets and physical verification.
- YAML/API/Core examples and integration action/entity references refreshed; retained useful detailed plugin, sensor and identity material.
- OpenAPI synchronization uses the reviewed revision in the source inventory rather than an unrelated active or dirty sibling checkout; explicit overrides and standalone fallback remain supported.
- Added offline built-site/example checks and disposable fixture regression tests. Corrected an inherited desktop table-of-contents sizing defect without changing branding.

## Final local verification

- Node 22.22.2, lockfile installation with `npm ci`.
- `npm run build`: exit 0, 69 generated HTML files (68 content pages plus 404).
- `python3 -m unittest discover -s scripts/tests -v`: all 9 tests passed.
- `node --check scripts/sync-openapi.mjs` and `node --check astro.config.mjs`: passed.
- `python3 scripts/check-docs.py --require-yaml`: exit 0; 8,145 same-origin target occurrences checked, no missing internal routes/assets/fragments.
- Example syntax: 90 Bash fences, 15 Python fences, 54 YAML fences and 2 JSON fences passed. Both TOML tutorial fences additionally parsed with `tomllib`; prose/Markdown/signature fences are not presented as executable tests.
- HTTP readback: all 68 content routes plus the raw OpenAPI endpoint returned 200, with expected HTML headings/content type.
- Full checked-in OpenAPI text equals the frozen Repeater main source with the sync script's three declared presentation substitutions. Checked-in and built YAML have matching SHA-256 `f073f730a6f16f68ab0e9223807fec93e3d485ca1e8302df3849e468c3e791e3`.
- Real browser: desktop/tablet/phone layouts at 390, 820, 1440 and 1920 pixels in both themes; no page overflow or clipped contents links in all 8 geometry cases. Inspected final rendered desktop, homepage, mobile table and navigation screenshots.
- Real browser search: “multiple modems” and “sector” returned the dedicated multi-radio guide first; “backup” returned the recovery guide first. Waited for rendered result links, not only the loading/summary message.
- Mobile menu opened and closed using its actual custom-element state; table-only horizontal scrolling worked without page overflow.
- Swagger UI loaded the raw spec and rendered 177 operation blocks; CDN CSS/JS loaded and server choices were inspected. No API operation was executed.
- Pure source probe exercised the real frozen Core RF Fabric registry and Repeater selectors with 2–5 registered endpoints, plus 24 fan-out validation combinations. This did not construct hardware or transmit.
- Independent bounded integration review: approved, no concrete blockers. Parent verified final build/crawl/browser gates afterward.
- Rechecked all 9 public upstream main refs at handoff; every one still matched the reviewed source inventory.
- Cross-checked newest Repeater `dev` at `12e3569b8e0a8c7ba93cb290feabbe9f2aa40038`: only the three Core dependency declarations in `pyproject.toml` differ from `main`; application code and OpenAPI are identical. RepeaterUI `dev` has an identical tree to its reviewed `main`. Core `dev`, selected by Repeater development installs, differs only in project/runtime version and the corresponding test. These refs are recorded in `docs-sources.json`; unmerged feature branches were excluded.
- Rightup's existing Docs commits `6bd32cb`, `92e4a7e` and `034d08c` are already ancestors of the refresh base; their content, CI and branded banner changes are preserved without rewriting attribution.
- Final feature-inventory follow-up filled hosted-room administration, companion contact import, Database maintenance, Modem DHCP/Wi-Fi recovery, flasher Console and third-party catalogue submission gaps; see `feature-coverage.md`. All 59 HA action IDs, 23 Modem build-environment identifiers and 11 required catalogue fields were checked against source inventories.
- Final rebuilt workflow additions passed 24 additional real-browser DOM/layout cases: six routes at phone/desktop widths in both themes; expected text present and no page overflow. All 68 final content routes and the exact raw OpenAPI were read back over HTTP successfully.
- `git diff --check`: passed.

## Remaining boundaries

This is documentation/source/static-site verification, not a claim that every installer, restore procedure, board, antenna deployment or RF path was exercised. No live Repeater, Home Assistant, modem or other service was changed by validation. The maintainer authorized publication of this refresh to the Docs `dev` branch only; promotion to `main` or production deployment is a separate action.

The pre-existing dependency audit reported 15 advisories (1 low, 3 moderate, 10 high, 1 critical). Dependency upgrades, especially major Starlight/Sharp changes, were not mixed into this content revamp. Static deployment does not run the Astro development server, but build/development dependencies still need separate maintenance; the advisories are not dismissed.
