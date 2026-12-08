# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from edhosts.paths import effective_group, group_file_rel, host_files


class PathsTests(unittest.TestCase):
    def test_effective_group(self) -> None:
        self.assertEqual(effective_group("cli", "entry"), "entry")
        self.assertEqual(effective_group("cli", ""), "cli")
        self.assertEqual(effective_group("", ""), "")

    def test_group_file_rel_default(self) -> None:
        rel = group_file_rel(Path("/tmp"), "")
        self.assertTrue(rel.startswith("by-date/"))
        self.assertTrue(rel.endswith(".H"))

    def test_host_files_scope(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "example").mkdir()
            (root / "example" / "lan.H").write_text("1.1.1.1 a\n", encoding="utf-8")
            (root / "other.H").write_text("2.2.2.2 b\n", encoding="utf-8")
            all_files = host_files(root)
            self.assertIn("example/lan.H", all_files)
            self.assertIn("other.H", all_files)
            scoped = host_files(root, "example")
            self.assertIn("example/lan.H", scoped)
            self.assertNotIn("other.H", scoped)


if __name__ == "__main__":
    unittest.main()
