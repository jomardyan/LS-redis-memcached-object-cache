"""Regression cases for the repository checks. No plugin code is executed."""
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile, ZipInfo

from verify import check_log, check_version, is_runtime, read_archive

SPEC = {"entry": "my plugin/demo.php", "slug": "demo", "constant": "DEMO_VERSION"}
PHP = """<?php
 * Plugin Name: Fixture
 * Version: 1.2.3
define('DEMO_VERSION', '1.2.3');
define('DEMO_DB_VERSION', '2');
"""
README = "Stable tag: 1.2.3\n"
LOG = "# Changelog\n\n## Unreleased\n\n- First item\n\n## 1.0.0 - 2025-01-01\n- Original\n"


class VerificationTests(unittest.TestCase):
    def test_metadata(self):
        self.assertEqual(check_version(PHP, README, "DEMO_VERSION"), "1.2.3")
        with self.assertRaises(ValueError):
            check_version(PHP, README.replace("1.2.3", "1.2.4"))
        with self.assertRaises(ValueError):
            check_version(PHP, README, "DEMO_DB_VERSION")

    def test_class_constant(self):
        check_version(PHP, README, "VERSION", "public const VERSION = '1.2.3';")
        with self.assertRaises(ValueError):
            check_version(PHP, README, "VERSION", "public const VERSION = '1.2.4';")

    def test_scope(self):
        self.assertTrue(is_runtime("my plugin/lib/foo.php", SPEC))
        self.assertTrue(is_runtime("my plugin/assets/admin.js", SPEC))
        for path in ["my plugin/tests/mock.php", "docs/demo.php", "other/file.php",
                     "my plugin/readme.txt", "my plugin/vendor/lib/code.php"]:
            self.assertFalse(is_runtime(path, SPEC))

    def test_log(self):
        check_log(LOG, None, "1.2.3", "log")
        check_log(LOG.replace("- First", "### Added\n- Feature\n- First"), LOG, "1.2.3", "log")
        for text in [LOG, LOG + "- Historical edit", LOG.replace("- First item", ""),
                     LOG.replace("Unreleased", "Removed")]:
            with self.assertRaises(ValueError):
                check_log(text, LOG, "1.2.3", "log")

    def test_release(self):
        text = LOG.replace("- First", "## [1.2.3] - 2026-01-02\n- First")
        check_log(text, LOG, "1.2.3", "log", True)
        with self.assertRaises(ValueError):
            check_log(text, None, "1.2.4", "log", True)

    def test_zip(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "demo.zip"
            with ZipFile(path, "w") as archive:
                archive.writestr("demo/demo.php", PHP)
                archive.writestr("demo/readme.txt", README)
            read_archive(path, SPEC, "1.2.3")
            with self.assertRaises(ValueError):
                read_archive(path, SPEC, "1.2.4")
            Path(str(path) + ".sha256").write_text("wrong")
            with self.assertRaises(ValueError):
                read_archive(path, SPEC, "1.2.3")

    def test_forbidden_entries(self):
        link = ZipInfo("demo/link")
        link.external_attr = 0o120777 << 16
        for bad in ["elsewhere/file", "demo/../bad", "demo/.env.local", "demo/.git/config",
                    "demo/DEMO.php", "demo/MASTER_PROMPT.md", "demo/tests/file.php", link]:
            with self.subTest(path=bad), tempfile.TemporaryDirectory() as work:
                path = Path(work) / "demo.zip"
                with ZipFile(path, "w") as archive:
                    archive.writestr("demo/demo.php", PHP)
                    archive.writestr("demo/readme.txt", README)
                    archive.writestr(bad, "bad")
                with self.assertRaises(ValueError):
                    read_archive(path, SPEC, "1.2.3")


if __name__ == "__main__":
    unittest.main()
