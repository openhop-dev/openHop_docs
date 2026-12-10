"""Guard maintenance coverage and the dev-versus-production boundary."""

import json
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]


def workflow():
    # BaseLoader retains the YAML-1.2 Actions key `on` as a string, unlike
    # PyYAML's default YAML-1.1 boolean handling. BaseLoader constructs only
    # strings/containers and cannot instantiate Python objects from YAML tags.
    return yaml.load(
        (ROOT / ".github/workflows/deploy-cloudflare-pages.yml").read_text(),
        Loader=yaml.BaseLoader,
    )


class MaintenanceContracts(unittest.TestCase):
    def test_dependabot_covers_manifests_and_targets_dev(self):
        config = yaml.safe_load((ROOT / ".github/dependabot.yml").read_text())
        self.assertEqual(config["version"], 2)
        updates = config["updates"]
        self.assertTrue(
            {"npm", "pip", "github-actions"}
            <= {entry["package-ecosystem"] for entry in updates}
        )
        for entry in updates:
            with self.subTest(ecosystem=entry["package-ecosystem"]):
                self.assertEqual(entry["target-branch"], "dev")
                self.assertEqual(entry["directory"], "/")
                self.assertEqual(entry["schedule"]["interval"], "weekly")
                self.assertGreater(entry["open-pull-requests-limit"], 0)

    def test_dev_is_validated_but_only_main_push_can_deploy(self):
        config = workflow()
        self.assertEqual(set(config["on"]["push"]["branches"]), {"dev", "main"})
        self.assertIn("pull_request", config["on"])
        job = config["jobs"]["deploy"]
        self.assertEqual(job["permissions"], {"contents": "read"})
        steps = job["steps"]
        deploy = next(s for s in steps if s.get("uses", "").startswith("cloudflare/wrangler-action@"))
        self.assertEqual(
            deploy["if"],
            "github.event_name == 'push' && github.ref == 'refs/heads/main'",
        )
        self.assertTrue(deploy["with"]["command"].startswith("pages deploy dist "))
        self.assertEqual(deploy["with"]["packageManager"], "npm")
        self.assertNotIn("gitHubToken", deploy["with"])
        # No untracked CLI input may override the installed, locked npm version.
        self.assertNotIn("wranglerVersion", deploy["with"])
        deploy_index = steps.index(deploy)
        for required in (
            "npm ci",
            "python -m pip install -r requirements-dev.txt",
            "python -m unittest discover -s scripts/tests -v",
            "npm run test:svg",
            "npm audit --audit-level=moderate",
            "npm run build",
            "python scripts/check-docs.py --require-yaml",
        ):
            matching = [i for i, step in enumerate(steps) if step.get("run") == required]
            self.assertEqual(len(matching), 1, required)
            self.assertLess(matching[0], deploy_index, required)
        checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
        self.assertEqual(checkout["with"]["persist-credentials"], "false")
        node = next(s for s in steps if s.get("uses", "").startswith("actions/setup-node@"))
        self.assertEqual(node["with"]["node-version-file"], ".nvmrc")
        self.assertNotIn("node-version", node["with"])
        artifact = next(s for s in steps if s.get("uses", "").startswith("actions/upload-artifact@"))
        self.assertEqual(artifact["if"], "github.event_name == 'pull_request'")
        self.assertEqual(artifact["with"]["path"], "dist")
        self.assertEqual(artifact["with"]["archive"], "true")
        self.assertEqual(artifact["with"]["if-no-files-found"], "error")

    def test_runtime_assets_and_deploy_cli_are_lock_managed(self):
        manifest = json.loads((ROOT / "package.json").read_text())
        lock_root = json.loads((ROOT / "package-lock.json").read_text())["packages"][""]
        self.assertEqual(manifest["engines"], lock_root["engines"])
        self.assertEqual(manifest["dependencies"], lock_root["dependencies"])
        self.assertEqual(manifest["devDependencies"], lock_root.get("devDependencies"))
        self.assertIn("wrangler", manifest["devDependencies"])
        self.assertIn("swagger-ui-dist", manifest["dependencies"])
        viewer = (ROOT / "src/components/OpenApiViewer.astro").read_text()
        self.assertIn("swagger-ui-dist/swagger-ui.css?url", viewer)
        self.assertIn("swagger-ui-dist/swagger-ui-bundle.js?url", viewer)
        self.assertNotIn("https://unpkg.com/", viewer)
        self.assertIn("tryItOutEnabled: true", viewer)


if __name__ == "__main__":
    unittest.main()
