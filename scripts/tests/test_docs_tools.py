"""Offline regression tests; only disposable fixture repos/files are changed."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class OpenApiSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="openhop-docs-test-", dir=os.environ.get("TMPDIR"))
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.docs = base / "docs"
        self.source = base / "openhop_repeater"
        (self.docs / "scripts").mkdir(parents=True)
        (self.docs / "public/openapi").mkdir(parents=True)
        (self.source / "repeater/web").mkdir(parents=True)
        shutil.copyfile(ROOT / "scripts/sync-openapi.mjs", self.docs / "scripts/sync-openapi.mjs")
        self.spec = self.source / "repeater/web/openapi.yaml"
        self.git("init", "-q")
        self.spec.write_text("openapi: 3.0.3\ninfo:\n  version: baseline\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture baseline")
        self.baseline = self.git("rev-parse", "HEAD").strip()
        self.spec.write_text("openapi: 3.0.3\ninfo:\n  version: newer\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture newer")
        self.newer = self.git("rev-parse", "HEAD").strip()
        self.spec.write_text("openapi: 3.0.3\ninfo:\n  version: dirty-unpublished\n")
        (self.docs / "docs-sources.json").write_text(json.dumps({
            "repositories": {"openhop_repeater": {"ref": self.baseline}}
        }))

    def git(self, *args):
        return subprocess.check_output([
            "git", "-c", "user.name=Docs Test Fixture", "-c", "user.email=fixture@example.invalid",
            "-C", str(self.source), *args
        ], text=True)

    def sync(self, override=None):
        env = os.environ.copy()
        env.pop("OPENHOP_REPEATER_OPENAPI_REF", None)
        if override is not None:
            env["OPENHOP_REPEATER_OPENAPI_REF"] = override
        return subprocess.run(["node", str(self.docs / "scripts/sync-openapi.mjs")],
                              env=env, text=True, capture_output=True)

    def test_default_uses_reviewed_ref_not_dirty_checkout(self):
        result = self.sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.docs / "public/openapi/repeater.yaml").read_text()
        self.assertIn("version: baseline", text)
        self.assertNotIn("dirty-unpublished", text)

    def test_explicit_override_uses_exact_requested_commit(self):
        result = self.sync(self.newer)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("version: newer", (self.docs / "public/openapi/repeater.yaml").read_text())

    def test_missing_explicit_ref_fails_without_overwriting_fallback(self):
        fallback = self.docs / "public/openapi/repeater.yaml"
        fallback.write_text("preserve-this-fallback\n")
        result = self.sync("a" * 40)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(fallback.read_text(), "preserve-this-fallback\n")

    def test_standalone_build_keeps_checked_in_spec(self):
        self.source.rename(self.source.with_name("hidden-source"))
        fallback = self.docs / "public/openapi/repeater.yaml"
        fallback.write_text("checked-in-spec\n")
        result = self.sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(fallback.read_text(), "checked-in-spec\n")


class StaticLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("check_docs", ROOT / "scripts/check-docs.py")
        assert spec is not None and spec.loader is not None
        cls.checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.checker)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="openhop-docs-links-", dir=os.environ.get("TMPDIR"))
        self.addCleanup(self.temp.cleanup)
        self.dist = Path(self.temp.name)
        (self.dist / "guide").mkdir()
        (self.dist / "guide/index.html").write_text('<h1 id="hello">Hello</h1>')
        (self.dist / "logo.svg").write_text("<svg></svg>")

    def inspect(self, html):
        (self.dist / "index.html").write_text(html)
        return self.checker.inspect_site(self.dist, "https://docs.openhop.dev")

    def test_relative_absolute_and_encoded_fragment_links_resolve(self):
        errors, counts = self.inspect('<a href="guide/#hello">A</a><a href="https://docs.openhop.dev/guide/#%68ello">B</a><img src="/logo.svg">')
        self.assertEqual(errors, [])
        self.assertEqual(counts["html_pages"], 2)
        self.assertEqual(counts["internal_targets"], 3)

    def test_missing_route_and_missing_fragment_are_errors(self):
        errors, _ = self.inspect('<a href="/missing/">A</a><a href="/guide/#wrong">B</a>')
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("missing target" in e for e in errors))
        self.assertTrue(any("missing fragment" in e for e in errors))

    def test_external_links_and_data_images_are_not_network_probed(self):
        errors, counts = self.inspect('<a href="https://example.invalid/">A</a><img src="data:image/png;base64,AAAA">')
        self.assertEqual(errors, [])
        self.assertEqual(counts["external_targets"], 1)

    def test_virtual_404_canonical_is_not_a_navigation_target(self):
        (self.dist / "404.html").write_text('<link rel="canonical" href="https://docs.openhop.dev/404/">')
        errors, _ = self.inspect('<a href="/guide/">Guide</a>')
        self.assertEqual(errors, [])
        (self.dist / "404.html").write_text('<link rel="canonical" href="https://docs.openhop.dev/404/"><a href="https://docs.openhop.dev/404/">Broken navigation</a>')
        errors, _ = self.inspect('<a href="/guide/">Guide</a>')
        self.assertEqual(len(errors), 1)

    def test_srcset_and_named_anchors_are_checked(self):
        (self.dist / "guide/index.html").write_text('<a name="legacy"></a>')
        errors, _ = self.inspect('<a href="/guide/#legacy">A</a><img srcset="/logo.svg 1x, /absent.svg 2x">')
        self.assertEqual(len(errors), 1)
        self.assertIn("missing target", errors[0])


if __name__ == "__main__":
    unittest.main()
