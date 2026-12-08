# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import unittest

from edhosts.parse import (
    format_names,
    glob_match,
    parse_entry,
    split_group_entry,
)


class ParseTests(unittest.TestCase):
    def test_glob_match(self) -> None:
        self.assertTrue(glob_match("10.*", "10.0.0.1"))
        self.assertFalse(glob_match("10.*", "11.0.0.1"))
        self.assertTrue(glob_match("foo?.bar", "foo1.bar"))

    def test_split_group_entry(self) -> None:
        s = split_group_entry("lan/10.0.0.1=gw")
        self.assertEqual(s.group, "lan")
        self.assertEqual(s.body, "10.0.0.1=gw")
        s2 = split_group_entry("/pattern")
        self.assertEqual(s2.group, "")
        self.assertEqual(s2.body, "/pattern")
        s3 = split_group_entry("my/*")
        self.assertEqual(s3.group, "my")
        self.assertEqual(s3.body, "*")

    def test_parse_entry(self) -> None:
        p = parse_entry("1.2.3.4=a,b")
        self.assertTrue(p.has_eq)
        self.assertEqual(p.addr, "1.2.3.4")
        self.assertEqual(p.names, ["a", "b"])
        p2 = parse_entry("hostname")
        self.assertEqual(p2.addr, "*")
        self.assertEqual(p2.names, ["hostname"])

    def test_format_names(self) -> None:
        self.assertEqual(format_names("1.1.1.1", ["a", "b"]), "1.1.1.1\ta\tb")


if __name__ == "__main__":
    unittest.main()
