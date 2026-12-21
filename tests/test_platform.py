# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import unittest
from unittest import mock

from edhosts import platform as plat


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

    def test_detects_running_dnsmasq_loading_hosts(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            for k in ("HOSTSDIR_PLAIN_HOSTS", "HOSTSDIR_ONE_NAME", "EDHOSTS_ONE_NAME"):
                os.environ.pop(k, None)
            with (
                mock.patch.object(plat, "dnsmasq_running", return_value=True),
                mock.patch.object(plat, "dnsmasq_loads_etc_hosts", return_value=True),
            ):
                self.assertTrue(plat.use_embedded_hosts_format())
            with (
                mock.patch.object(plat, "dnsmasq_running", return_value=True),
                mock.patch.object(plat, "dnsmasq_loads_etc_hosts", return_value=False),
            ):
                self.assertFalse(plat.use_embedded_hosts_format())
            with (
                mock.patch.object(plat, "needs_plain_hosts_for_macos", return_value=False),
                mock.patch.object(plat, "dnsmasq_running", return_value=False),
                mock.patch.object(plat, "dnsmasq_loads_etc_hosts", return_value=True),
            ):
                # Package present / conf says load hosts, but not in use.
                self.assertFalse(plat.use_embedded_hosts_format())

    def test_detects_macos_plain_hosts(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            for k in ("HOSTSDIR_PLAIN_HOSTS", "HOSTSDIR_ONE_NAME", "EDHOSTS_ONE_NAME"):
                os.environ.pop(k, None)
            with (
                mock.patch.object(plat.sys, "platform", "darwin"),
                mock.patch.object(plat, "dnsmasq_running", return_value=False),
            ):
                self.assertTrue(plat.needs_plain_hosts_for_macos())
                self.assertTrue(plat.use_embedded_hosts_format())
            with (
                mock.patch.object(plat.sys, "platform", "linux"),
                mock.patch.object(plat, "dnsmasq_running", return_value=False),
            ):
                self.assertFalse(plat.needs_plain_hosts_for_macos())
                self.assertFalse(plat.use_embedded_hosts_format())


if __name__ == "__main__":
    unittest.main()
