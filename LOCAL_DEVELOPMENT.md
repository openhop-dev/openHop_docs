# Local Development

This site runs with Astro and Starlight.

## Requirements

- Node.js `22.12.0` or newer
- `npm`

If you use `nvm`:

```bash
nvm install 22.12.0
nvm use 22.12.0
```

## Install Dependencies

```bash
npm install
```

## Run The Dev Server

```bash
npm run dev
```

Default local URL:

- `http://localhost:4321/`

## Build The Site

```bash
npm run build
```

## OpenAPI Sync Behavior

Before `dev` and `build`, the repo runs:

```bash
npm run sync:openapi
```

If a local sibling repo exists at:

```text
../openhop_repeater/repeater/web/openapi.yaml
```

the checked-in repeater OpenAPI file is refreshed with `git show` from the
reviewed Repeater revision in `docs-sources.json`, **not** from that checkout's
active branch or unpublished edits. Fetch the required upstream history when
that revision is missing. Review the full generated diff before committing.

To build against a specific Repeater Git ref without switching the sibling
checkout, set `OPENHOP_REPEATER_OPENAPI_REF`. For example, to use the fetched
development branch exactly:

```bash
git -C ../openhop_repeater fetch origin
OPENHOP_REPEATER_OPENAPI_REF=origin/dev npm run build
```

An explicitly requested ref must exist in the sibling Git checkout; the sync
fails rather than silently using a different spec.

If that local repo is not present, the docs site falls back to the checked-in spec in:

```text
public/openapi/repeater.yaml
```

## Validate the built site

```bash
python3 -m unittest discover -s scripts/tests -v
python3 scripts/check-docs.py
```

Run `npm run build` before the second command. The checker verifies generated
internal links, assets and fragment targets, required page metadata and syntax
for Bash, Python and JSON fences. It does not execute examples or contact live
radios, APIs, installers or external websites. Other fence languages are listed
as unchecked, not silently counted as passes.

YAML/frontmatter parsing additionally uses PyYAML when available. For a complete
YAML syntax pass, use a disposable validation environment:

```bash
python3 -m venv .venv-docs
.venv-docs/bin/python -m pip install PyYAML
.venv-docs/bin/python scripts/check-docs.py --require-yaml
```

Keep that environment out of Git. Preview after building (`npm run preview`),
then check the exact edited routes, search, desktop/mobile navigation and both
themes. The source inventory and maintenance process are explained on
[Source Baseline and Maintenance](https://docs.openhop.dev/documentation-status/).

## Content Locations

- Main docs content: `src/content/docs/`
- openHop Core docs: `src/content/docs/projects/openhop-core/`
- openHop Repeater docs: `src/content/docs/projects/openhop-repeater/`
- openHop Modem docs: `src/content/docs/projects/openhop-modem/`
- openHop HA Integration docs: `src/content/docs/projects/openhop-ha-integration/`
- openHop HA Add-on docs: `src/content/docs/projects/openhop-ha-addon/`
- openHop for Unraid docs: `src/content/docs/projects/openhop-unraid/`

## Common Commands

```bash
npm run dev
npm run build
npm run preview
```
