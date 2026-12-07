# Local Development

This site runs with Astro and Starlight.

## Requirements

- Node.js `22.23.4` or newer (the tested Node 22 patch is pinned in `.nvmrc`)
- `npm` `9.6.5` or newer
- Python `3.10` or newer for the offline documentation checks

If you use `nvm`:

```bash
nvm install
nvm use
```

## Install Dependencies

```bash
npm ci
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
python3 -m venv .venv-docs
.venv-docs/bin/python -m pip install -r requirements-dev.txt
.venv-docs/bin/python -m unittest discover -s scripts/tests -v
.venv-docs/bin/python scripts/check-docs.py --require-yaml
```

Run `npm run build` before the final command. The checker verifies generated
internal links, assets and fragment targets, required page metadata and syntax
for Bash, Python, JSON and YAML fences. It does not execute examples or contact live
radios, APIs, installers or external websites. Other fence languages are listed
as unchecked, not silently counted as passes.

The validation requirement includes PyYAML for frontmatter, example syntax and
the maintenance-contract tests. Keep that environment out of Git. Preview after building (`npm run preview`),
then check the exact edited routes, search, desktop/mobile navigation and both
themes. The source inventory and maintenance process are explained on
[Source Baseline and Maintenance](https://docs.openhop.dev/documentation-status/).

## Dependency maintenance and CI

Astro, Starlight and their Markdown integration are updated together. The
configuration explicitly preserves the previous Markdown pipeline, HTML
whitespace and CSS scoping so a toolchain upgrade is not a redesign. Swagger UI
is installed from npm and served as local build assets rather than fetched from
a floating CDN version.

Dependabot covers npm, the Python validation requirements and GitHub Actions;
version-update PRs target `dev`. GitHub reads this configuration from the
repository's default branch, so adding it only to `dev` does not activate the
schedule until it is promoted to `main`. Security updates remain associated
with the default branch and repository security settings.

CI validates pushes to `dev`/`main` and pull requests. Only a `main` push can run
the existing Cloudflare deployment step; a successful `dev` check or PR artifact
is not a production deployment.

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
