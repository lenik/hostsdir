# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from edhosts.build import build_a_out, expand_one_name_lines
from edhosts.platform import use_embedded_hosts_format


class ExpandOneNameTests(unittest.TestCase):
    def test_split_aliases(self) -> None:
        self.assertEqual(
            expand_one_name_lines("1.2.3.4\ta\tb\tc"),
            ["1.2.3.4\ta", "1.2.3.4\tb", "1.2.3.4\tc"],
        )

    def test_preserve_indent_and_single(self) -> None:
        self.assertEqual(expand_one_name_lines("  10.0.0.1 gw"), ["  10.0.0.1 gw"])
        self.assertEqual(expand_one_name_lines("10.0.0.1\tonly"), ["10.0.0.1\tonly"])
        self.assertEqual(
            expand_one_name_lines("  1.2.3.4 a b"),
            ["  1.2.3.4\ta", "  1.2.3.4\tb"],
        )

    def test_comments_unchanged(self) -> None:
        self.assertEqual(expand_one_name_lines("# 1.2.3.4 a b"), ["# 1.2.3.4 a b"])
        self.assertEqual(expand_one_name_lines(""), [""])


class PlatformDetectTests(unittest.TestCase):
    def test_env_force(self) -> None:
        with mock.patch.dict(os.environ, {"HOSTSDIR_ONE_NAME": "1"}, clear=False):
            self.assertTrue(use_embedded_hosts_format())
        with mock.patch.dict(os.environ, {"HOSTSDIR_ONE_NAME": "0"}, clear=False):
            self.assertFalse(use_embedded_hosts_format())


class BuildEmbeddedFormatTests(unittest.TestCase):
    def test_build_plain_no_indent_when_forced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hosts.local").write_text(
                "127.0.0.1\tlocalhost\n"
                "::1\tlocalhost\tip6-localhost\tip6-loopback\n"
                "172.17.0.1\tme\n",
                encoding="utf-8",
            )
            with mock.patch.dict(os.environ, {"HOSTSDIR_ONE_NAME": "1"}):
                build_a_out(root)
            text = (root / "a.out").read_text(encoding="utf-8")
            # dnsmasq-safe: records start at column 0 (no 4-space indent).
            self.assertIn("\n172.17.0.1\tme\n", text)
            self.assertNotIn("\n    172.17.0.1", text)
            self.assertIn("\n::1\tlocalhost\n", text)
            self.assertIn("\n::1\tip6-localhost\n", text)
            self.assertNotIn("ip6-localhost\tip6-loopback", text)

    def test_build_keeps_indent_on_desktop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hosts.local").write_text("172.17.0.1\tme\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"HOSTSDIR_ONE_NAME": "0"}):
                build_a_out(root)
            text = (root / "a.out").read_text(encoding="utf-8")
            self.assertIn("\n    172.17.0.1\tme\n", text)


if __name__ == "__main__":
    unittest.main()
