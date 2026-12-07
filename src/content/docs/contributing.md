---
title: Contributing
description: How to add and format Markdown or MDX pages in openHop Docs.
---

This site is Markdown-first, with MDX used when a page needs components or JSX.
Adding an ordinary page should be simple.

## Add a new page

1. Create a `.md` file for ordinary content, or `.mdx` only when the page needs
   imported components or JSX, under one of these directories:
   - `src/content/docs/projects/openhop-core/`
   - `src/content/docs/projects/openhop-repeater/`
   - `src/content/docs/projects/openhop-modem/`
   - `src/content/docs/projects/openhop-ha-integration/`
   - `src/content/docs/projects/openhop-ha-addon/`
   - `src/content/docs/projects/openhop-unraid/`
2. Add frontmatter:

```md
---
title: Your Page Title
description: One-line summary shown in metadata and previews.
---
```

3. Write a task-first guide: prerequisites, exact dashboard controls, what is
   saved versus applied, how to verify it and how to recover. Inspect the
   committed implementation and UI; do not turn an uncertain chat answer into
   a product limit. See the [source baseline](/documentation-status/).
4. Add a Repeater page to the appropriate task group in `astro.config.mjs` and
   link it from the project overview/directory. Other project sections generate
   their sidebar entries automatically. Preserve existing routes and anchors.
5. Run `npm run build`, then `python3 scripts/check-docs.py`. Preview the built
   pages and check navigation, search and narrow layouts. See
   [LOCAL_DEVELOPMENT.md](https://github.com/openhop-dev/openHop_docs/blob/dev/LOCAL_DEVELOPMENT.md)
   for setup and optional YAML validation. Dev/build synchronize the OpenAPI
   spec from the reviewed revision in `docs-sources.json` when a sibling
   Repeater checkout exists; inspect any generated spec diff.
6. Open a focused pull request against `openhop-dev/openHop_docs` → `dev`.
   Include the implementation revision and verification actually performed;
   publication is a separate maintainer step.

## Naming conventions

- Use lowercase file names with hyphens.
- Keep one topic per page.
- Prefer short sections and scannable headings.

## Authoring tips

- Use admonitions for warnings and notes.

```md
:::note
This behavior depends on hardware and region settings.
:::
```

- Use fenced code blocks with language identifiers.
- Link to source repositories for deep implementation details.

## Current project sections

- openHop Core
- openHop Repeater
- openHop Modem
- openHop HA Integration
- openHop HA Add-on
- openHop Unraid
