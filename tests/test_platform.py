# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from edhosts import platform as plat


class ResolvTests(unittest.TestCase):
    def test_loopback_nameserver(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            resolv = Path(tmp) / "resolv.conf"
            resolv.write_text("search lan\nnameserver 127.0.0.1\n", encoding="utf-8")
            self.assertTrue(plat.resolv_uses_loopback_nameserver(resolv))
            resolv.write_text("nameserver 1.1.1.1\n", encoding="utf-8")
            self.assertFalse(plat.resolv_uses_loopback_nameserver(resolv))


class DnsmasqConfTests(unittest.TestCase):
    def test_no_hosts_detection(self) -> None:
        self.assertTrue(plat._dnsmasq_conf_has_no_hosts("expand-hosts\nno-hosts\n"))
        self.assertTrue(plat._dnsmasq_conf_has_no_hosts("# x\n--no-hosts\n"))
        self.assertFalse(plat._dnsmasq_conf_has_no_hosts("expand-hosts\naddn-hosts=/tmp/hosts\n"))


class UseEmbeddedFormatTests(unittest.TestCase):
    def test_env_override(self) -> None:
        with mock.patch.dict(os.environ, {"HOSTSDIR_PLAIN_HOSTS": "1"}):
            self.assertTrue(plat.use_embedded_hosts_format())
        with mock.patch.dict(os.environ, {"HOSTSDIR_PLAIN_HOSTS": "0"}):
            self.assertFalse(plat.use_embedded_hosts_format())

    def test_detects_dnsmasq_loopback_not_os_name(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            for k in ("HOSTSDIR_PLAIN_HOSTS", "HOSTSDIR_ONE_NAME", "EDHOSTS_ONE_NAME"):
                os.environ.pop(k, None)
            with (
                mock.patch.object(plat, "resolv_uses_loopback_nameserver", return_value=True),
                mock.patch.object(plat, "dnsmasq_available", return_value=True),
                mock.patch.object(plat, "dnsmasq_loads_etc_hosts", return_value=True),
            ):
                self.assertTrue(plat.use_embedded_hosts_format())
            with (
                mock.patch.object(plat, "resolv_uses_loopback_nameserver", return_value=True),
                mock.patch.object(plat, "dnsmasq_available", return_value=True),
                mock.patch.object(plat, "dnsmasq_loads_etc_hosts", return_value=False),
            ):
                self.assertFalse(plat.use_embedded_hosts_format())
            with (
                mock.patch.object(plat, "resolv_uses_loopback_nameserver", return_value=False),
                mock.patch.object(plat, "dnsmasq_available", return_value=True),
                mock.patch.object(plat, "dnsmasq_loads_etc_hosts", return_value=True),
            ):
                self.assertFalse(plat.use_embedded_hosts_format())


if __name__ == "__main__":
    unittest.main()
