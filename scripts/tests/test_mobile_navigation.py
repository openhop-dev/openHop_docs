"""Guard the CSS contract for Starlight's native mobile sidebar popover."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class MobileNavigationStyles(unittest.TestCase):
    def open_drawer_declarations(self):
        css = (ROOT / "src/styles/brand.css").read_text()
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        rule = re.search(r"\.sidebar-pane:popover-open\s*\{([^{}]*)\}", css)
        if rule is None:
            self.fail(
                "Starlight opens the native sidebar popover without an aria-expanded "
                "attribute; its actual :popover-open state must reveal the drawer."
            )
        declarations = dict(
            declaration.split(":", 1)
            for declaration in rule.group(1).split(";")
            if ":" in declaration
        )
        return {key.strip(): value.strip() for key, value in declarations.items()}

    def test_open_popover_reveals_the_custom_mobile_drawer(self):
        declarations = self.open_drawer_declarations()
        self.assertEqual(float(declarations["opacity"]), 1)
        self.assertIn(declarations["transform"], {"none", "translateX(0)", "translateX(0px)"})
        self.assertEqual(declarations["pointer-events"], "auto")

    def test_open_mobile_drawer_uses_the_opaque_overlay_surface(self):
        self.assertEqual(
            self.open_drawer_declarations().get("background"),
            "var(--site-dialog-bg)",
            "The native top-layer menu must not depend on backdrop blur to stop "
            "article text bleeding through the navigation labels.",
        )


if __name__ == "__main__":
    unittest.main()
