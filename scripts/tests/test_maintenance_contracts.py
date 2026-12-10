"""Guard full-project validation and the external publishing boundary."""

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

    def test_all_file_changes_trigger_full_validation(self):
        config = workflow()
        self.assertEqual(set(config["on"]["push"]["branches"]), {"dev", "main"})
        self.assertIn("pull_request", config["on"])
        for event in ("push", "pull_request"):
            trigger = config["on"][event] or {}
            self.assertNotIn("paths", trigger)
            self.assertNotIn("paths-ignore", trigger)
        job = config["jobs"]["validate"]
        self.assertEqual(job["permissions"], {"contents": "read"})
        self.assertNotIn("if", job)
        self.assertNotIn("continue-on-error", job)
        steps = job["steps"]
        # These commands validate the complete project, not a changed-file subset.
        self.assertEqual(
            [step["run"] for step in steps if "run" in step],
            [
                "npm ci",
                "python -m pip install -r requirements-dev.txt",
                "python -m unittest discover -s scripts/tests -v",
                "npm run test:svg",
                "npm audit --audit-level=moderate",
                "npm run build",
                "python scripts/check-docs.py --require-yaml",
            ],
        )
        for step in steps:
            if "run" in step:
                self.assertNotIn("if", step)
                self.assertNotIn("continue-on-error", step)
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

    def test_github_workflow_does_not_publish_or_require_cloudflare_secrets(self):
        config = workflow()
        text = (ROOT / ".github/workflows/deploy-cloudflare-pages.yml").read_text()
        for forbidden in (
            "cloudflare/wrangler-action@",
            "pages deploy",
            "wrangler deploy",
            "versions upload",
            "git push",
            "secrets.CLOUDFLARE_",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, text)
        for job in config["jobs"].values():
            self.assertEqual(job["permissions"], {"contents": "read"})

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
