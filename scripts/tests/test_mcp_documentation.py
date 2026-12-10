"""Guard native MCP documentation and the reviewed owner-API contract."""
from pathlib import Path
import json
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]
REPEATER = ROOT / "src/content/docs/projects/openhop-repeater"


class NativeMCPDocumentationTests(unittest.TestCase):
    def test_operator_docs_do_not_require_a_feature_branch(self):
        candidates = [
            ROOT / "README.md",
            ROOT / "astro.config.mjs",
            ROOT / "src/content/docs/index.mdx",
            ROOT / "src/content/docs/start-here.md",
            ROOT / "src/content/docs/documentation-status.md",
            *REPEATER.glob("*.md"),
            *REPEATER.glob("*.mdx"),
        ]
        for path in candidates:
            text = path.read_text(encoding="utf-8")
            if "mcp" not in text.lower():
                continue
            # Retained incoming heading aliases have no visible branch label.
            visible = re.sub(r'<span\s+id="[^"]*"\s*>\s*</span>', "", text)
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotRegex(
                    visible,
                    r"(?i)\bfeat/mcp\b|\bfeature[- ]branch\b|\bbranch[- ](?:only|specific|scoped)\b",
                )
        overview = (REPEATER / "mcp.md").read_text(encoding="utf-8")
        self.assertIn("optional core feature of openHop Repeater", overview)

    def test_purpose_opt_in_and_local_only_policy_remain_explicit(self):
        text = (REPEATER / "mcp.md").read_text(encoding="utf-8")
        plain = " ".join(re.sub(r"[*`]", "", text).split())
        for marker in (
            "read packet history easily for mesh troubleshooting and diagnostics",
            "strictly opt-in",
            "disabled by default",
            "trusted local-network use only",
            "It is not secure enough for public exposure.",
            "that work has not started",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, plain)

    def test_reviewed_openapi_includes_all_mcp_owner_operations(self):
        spec = yaml.safe_load((ROOT / "public/openapi/repeater.yaml").read_text(encoding="utf-8"))
        actual = {
            (method, path)
            for path, operations in spec["paths"].items()
            if path.startswith("/mcp/")
            for method in operations
            if method in {"get", "post", "put", "delete", "patch"}
        }
        self.assertEqual(
            actual,
            {
                ("get", "/mcp/settings"),
                ("post", "/mcp/settings"),
                ("get", "/mcp/tokens"),
                ("post", "/mcp/create_token"),
                ("post", "/mcp/revoke_token"),
                ("get", "/mcp/activity"),
            },
        )

    def test_api_and_ui_source_refs_include_native_mcp_review(self):
        inventory = json.loads((ROOT / "docs-sources.json").read_text(encoding="utf-8"))
        mcp_sources = inventory["reviewed_features"]["mcp"]["repositories"]
        for name in ("openhop_repeater", "openHop_RepeaterUI"):
            with self.subTest(repository=name):
                self.assertEqual(inventory["repositories"][name]["ref"], mcp_sources[name]["ref"])


if __name__ == "__main__":
    unittest.main()
