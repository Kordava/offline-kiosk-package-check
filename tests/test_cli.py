"""Verify kiosk archive checks against real generated ZIP files."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipapp
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class KioskTest(unittest.TestCase):
    """Exercise the installed command with independent ZIP member lists."""

    def check_members(self, members):
        """Install the CLI, create a ZIP, and report the process outcome."""
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            app, bundle = home / "kiosk", home / "case.zip"
            zipapp.create_archive(ROOT / "src", app, interpreter=sys.executable)
            with ZipFile(bundle, "w") as archive, warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="Duplicate name:")
                for name in members:
                    archive.writestr(name, "")
            return subprocess.run([app, ROOT / "examples/manifest.json", bundle],
                                  cwd=home, capture_output=True, text=True, timeout=5)

    def test_required_paths(self):
        """Require the full file path and permit an omitted optional member."""
        self.assertEqual(self.check_members(["screen/theme.css", "screen/index.html"]).returncode, 0)
        for substitute in ("backup/index.html", "screen/index.html/"):
            result = self.check_members(["screen/theme.css", substitute])
            self.assertEqual((result.returncode, result.stdout), (1, "missing screen/index.html\n"))

    def test_duplicate_path(self):
        """Reject a ZIP containing two members with the same path."""
        result = self.check_members(["screen/index.html", "screen/index.html"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate ZIP path", result.stderr)
