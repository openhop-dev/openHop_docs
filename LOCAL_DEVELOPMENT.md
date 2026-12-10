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

Run the SVG dependency compatibility checks with the selected Node runtime:

```bash
npm run test:svg
```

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

### SVG parser security override

SVGO 4.1.0 requests `css-what` 7, while the parser's security fixes start in
[`css-what` 8.1.0](https://github.com/fb55/css-what/releases/tag/v8.1.0).
The manifest therefore overrides **only the `css-what` package** to `8.1.0` for
all consumers. Its current consumers are SVGO and SVGO's `css-select`; both must
resolve the fixed version, including when npm hoists one of them. Astro,
Starlight and unrelated dependency lines are not downgraded or
force-upgraded. Version 8 is ESM-only and requires Node 20.19 or newer, within
this project's existing Node 22.23.4 minimum.

`npm run test:svg` exercises SVGO's direct import, its CommonJS `css-select`
consumer, ordinary selector round-tripping, stylesheet application and gradient
preservation using the actual installed packages. CI runs it before the unchanged
moderate-severity audit gate. Do not use `npm audit fix --force`: its suggested
Astro downgrade is not a compatible fix for this site.

Remove the override once the selected upstream SVGO version natively accepts a
patched parser, then rerun `npm ci`, the SVG tests, full/production audits, the
documentation tests and the complete site build/checker.

### Dependency automation

Dependabot covers npm, the Python validation requirements and GitHub Actions;
version-update PRs target `dev`. GitHub reads this configuration from the
repository's default branch, so adding it only to `dev` does not activate the
schedule until it is promoted to `main`. Security updates remain associated
with the default branch and repository security settings.

### Validation and publishing

GitHub Actions validates **every file change** on `dev`/`main` pushes and all pull
requests, with no path filters or changed-file shortcuts. Every run performs
locked dependency installation, the complete documentation-tool tests, real SVG
compatibility tests, the moderate-severity dependency audit, the full site build,
and checks of all generated routes/assets/anchors and supported source examples.
Pull requests also upload the built `dist` preview artifact.

The workflow is **validation-only**: it does not push Git commits, publish a site
or require Cloudflare credentials. Its historical filename is retained so
existing workflow links continue to resolve. The existing **Cloudflare Workers
Builds** connection for `openhopdocs` handles publishing separately; its Worker
configuration and deployment settings are not changed by CI validation. A passing
GitHub check or downloadable artifact alone is not proof of production activation.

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
