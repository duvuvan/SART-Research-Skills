from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_public_package


class PublicPackageTests(unittest.TestCase):
    def test_repository_public_package_passes(self):
        result = validate_public_package.validate(ROOT)
        self.assertTrue(result["passed"], result["findings"])

    def test_personal_windows_path_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in validate_public_package.REQUIRED:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("", encoding="utf-8")
            (root / "VERSION").write_text("1.0.0\n", encoding="utf-8")
            (root / "README.md").write_text("Current version: `1.0.0`\nC:\\Users\\private-name\\file.pdf", encoding="utf-8")
            (root / "CITATION.cff").write_text('version: "1.0.0"\n', encoding="utf-8")
            result = validate_public_package.validate(root)
            self.assertIn("personal_windows_user_path", {row["code"] for row in result["findings"]})


if __name__ == "__main__":
    unittest.main()
