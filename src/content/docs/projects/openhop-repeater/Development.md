---
title: Development
description: Set up a virtual environment and run the Repeater test, lint, security, and OpenAPI checks.
sidebar:
  order: 18
---

Development targets the `dev` branches of openHop Repeater and openHop Core. Use
an isolated virtual environment; the Repeater dependency currently resolves Core
from its moving `dev` branch.
This differs from stable Repeater 1.1.5, which pins published Core 1.1.4.

## Setup

```bash
git clone https://github.com/openhop-dev/openhop_repeater.git
cd openhop_repeater
git switch dev
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pip install pre-commit
pre-commit install
```

Python 3.10 is the declared minimum and has its own CI test job. Python 3.12
runs the main quality checks and wheel smoke test.

## Project map

- `repeater/main.py`: daemon composition and lifecycle
- `repeater/engine.py` and `packet_router.py`: routing and forwarding
- `repeater/handler_helpers/`: packet and command handlers
- `repeater/data_acquisition/`: storage, GPS, sensors, MQTT, Glass, and statistics
- `repeater/web/`: CherryPy API, authentication, WebSockets, and OpenAPI
- `repeater/plugins/`: external plugin manager, IPC, package installation, and process supervision
- `tests/`: mocked unit and regression tests
- `config.yaml.example`: canonical commented configuration

`repeater/web/html/` contains generated frontend assets. Do not hand-edit them;
the active frontend source lives in the sibling openHop Repeater UI repository.

## Frontend and release content

Build from a reviewed, clean RepeaterUI commit and include the complete generated
bundle when preparing a backend release. The backend's `frontend-build.json`
records the source commit, lockfile digest and asset hashes; a dirty source build
fails release verification. Follow the
[frontend packaging guide](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/docs/frontend-packaging.md)
for build, provenance and installed-wheel checks.

The **What’s new** popup reads `repeater/release_notes.json` from the backend
package. Update its release ID, target stable version, English/German content and
credits for each release; rebuilding only the frontend does not change those
notes. Development builds can preview them manually and do not announce stable
notes automatically. See
[Maintaining release notes](https://github.com/openhop-dev/openhop_repeater/blob/633bced4a9971b69a43ac5b9efe680b8426abf99/docs/release-notes.md).

To contribute another dashboard language, follow
[Translating the UI](https://github.com/openhop-dev/openHop_RepeaterUI/blob/dev/TRANSLATING.md)
and submit the change to the UI repository. Preserve message keys, placeholders
and protocol/configuration identifiers, and check narrow screens with longer text.

## Verification

Focused and full tests:

```bash
python -m pytest -q tests/<relevant_test>.py
python -m pytest -q
```

Read-only lint and format checks:

```bash
python -m ruff check .
python -m ruff format --check .
```

API changes must update code, tests, and `repeater/web/openapi.yaml`:

```bash
python scripts/check_openapi_contract.py
python scripts/check_openapi_contract.py --strict-methods
```

The complete contributor gate may rewrite files:

```bash
pre-commit run --all-files
```

It runs YAML/Python safety hooks, Ruff fixes/checks, format verification, Bandit,
the strict-method OpenAPI contract checker, and pytest. Review all resulting
changes. The pytest hook uses `scripts/precommit-pytest.sh` to select the
repository environment.

CI also runs the tests on Python 3.10, validates Actions and shell scripts, and
builds and installs a wheel in a clean Python 3.12 job. The wheel smoke test
checks packaged web/OpenAPI/preset files and command entry points; it does not
replace runtime or hardware testing. See the
[PR checks workflow](https://github.com/openhop-dev/openhop_repeater/blob/dev/.github/workflows/pr-checks.yml).

## Safe local runtime

Do not start development with a production config. A startup can generate an
identity and JWT secret, open hardware, connect to services, or transmit. Use
temporary config/storage and `radio_type: null` unless hardware testing is
explicitly intended.

## Native MCP (feature branch)

For **`feat/mcp`**, the native implementation lives in `repeater/mcp/`; it is not
an application plugin or an independently installed server. Its enabled test
suite requires `.[dev,mcp]`, whereas SDK-free configuration/disabled tests have
their own boundary. Follow [MCP development and packaging](/projects/openhop-repeater/mcp-reference/#packaging-and-development)
for the feature checkout, optional dependencies, owner-OpenAPI versus native-tool
schemas, matching UI delivery and separate runtime/client verification layers.
The generic `dev` setup above does not install unmerged feature code.

## Managed application and service plugins

External plugins are packaged wheels supervised by `openhop-plugin-manager`,
not imports inside the Repeater process. Start with
[Plugin Development](/projects/openhop-repeater/plugin-development/) for the
manifest, runtime environment, UI packaging, and local validation workflow.
For installation and recovery, use [Plugins](/projects/openhop-repeater/plugins/).

## Built-in sensor modules

New sensors subclass `SensorBase`, use a lowercase registry key matching
`sensor_type`, keep optional imports lazy, return flat results quickly, include a
config example, and add mocked tests. Disable runtime package auto-install in
controlled, offline, or immutable deployments.

See the [Repeater repository](https://github.com/openhop-dev/openhop_repeater/tree/dev)
and its `docs/adding_sensors.md` guide for current implementation details.
