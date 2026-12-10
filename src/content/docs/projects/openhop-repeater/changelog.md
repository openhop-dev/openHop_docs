---
title: Releases and Development History
description: Read release highlights and track openHop Repeater changes through releases, tags, commits, and container identifiers.
sidebar:
  order: 18.5
---

Use [GitHub Releases](https://github.com/openhop-dev/openhop_repeater/releases)
for published release notes. The dashboard also bundles release highlights,
fixes, complete changes and contributor credits in English and German. Open
**What’s new** from the user menu to read them without fetching GitHub.
Matching stable notes appear automatically once per release ID in each browser;
development or mismatched builds offer a labelled manual preview instead.
See [Web Dashboard](/projects/openhop-repeater/web-dashboard/#whats-new).

## Repeater 1.1.5 and Core 1.1.4

The [Repeater 1.1.5 tag](https://github.com/openhop-dev/openhop_repeater/tree/1.1.5)
pins Core 1.1.4. Highlights include English/German dashboard translations,
mobile scrolling and dialog improvements, the release popup, network/MQTT usage
tracking, and complete selected-window CRC correlation history. Core 1.1.4
includes CH341 latched-interrupt handling, preamble-aware companion response
timeouts and TCP modem power-reporting fixes. See the
[Core release notes](https://github.com/openhop-dev/openhop_core/releases/tag/v1.1.4)
and the installed dashboard for the detailed changes and credits.

Development builds again resolve Core from its moving `dev` branch. A Repeater
version alone therefore does not identify the Core revision used by a dev build.
Track unreleased changes through the branch and commit history:

- [`dev` branch commits](https://github.com/openhop-dev/openhop_repeater/commits/dev/)
- [`main` branch commits](https://github.com/openhop-dev/openhop_repeater/commits/main/)
- [Repository tags](https://github.com/openhop-dev/openhop_repeater/tags)
- [openHop Repeater source](https://github.com/openhop-dev/openhop_repeater)

<span id="mcp-feature-branch"></span>

## Native MCP

Repeater's optional built-in agent interface is documented in [MCP setup](/projects/openhop-repeater/mcp/)
and its [source review](/documentation-status/#native-mcp-source-review).
It follows the normal `dev` → `main` release flow rather than an independent MCP
installation. The historical 1.1.5 highlights above remain unchanged; record the
actual Repeater version/package or image when testing MCP or reporting a problem.

## Record the exact version you run

A branch name is not a fixed version. Record the commit before testing, upgrading,
or reporting a problem:

```bash
git branch --show-current
git rev-parse HEAD
```

Container publication emits moving `main`/`dev` tags, a
`v<setuptools-scm-version>` tag, and a short-SHA tag. Also record the immutable
image digest; moving tags can point to different builds later.

## Review changes before upgrading

Fetch the target branch, then inspect the commits and file-level change summary from
your currently deployed commit. Replace `CURRENT_COMMIT` with the commit you recorded
from the running installation or deployment artifact.

```bash
git fetch origin --prune
git log --oneline CURRENT_COMMIT..origin/main
git diff --stat CURRENT_COMMIT..origin/main
```

Use `origin/dev` instead only when the deployment intentionally tracks development. Read the
actual changed configuration, migration, packaging, and hardware files before
upgrading; commit subjects alone are not an operational migration guide.

## Before changing commits

1. Back up configuration, identities, and persistent application data, including
   the plugin storage root if plugins are installed. Record each plugin's version
   and enabled state as well as the Repeater version; plugins have their own
   release and update lifecycle.
2. Confirm whether the deployment is native, Docker, Home Assistant, or Unraid.
3. Follow the matching upgrade path in [Installation](/projects/openhop-repeater/installation/)
   or [Docker Deployment](/projects/openhop-repeater/docker/).
4. Keep the previous commit or container digest and backup until the service,
   dashboard, storage, and radio backend have been verified.

For removal rather than an upgrade, see
[Uninstallation](/projects/openhop-repeater/uninstallation/).
