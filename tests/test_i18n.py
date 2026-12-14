# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import unittest
from pathlib import Path
from unittest import mock

from edhosts import i18n


class I18nTests(unittest.TestCase):
    def tearDown(self) -> None:
        os.environ.pop("HOSTSDIR_LOCALEDIR", None)
        i18n._translator = i18n.gettext.NullTranslations()

    def test_system_localedir_when_default_misses(self) -> None:
        """Installed catalogs must load even if gettext's default localedir is wrong."""
        os.environ.pop("HOSTSDIR_LOCALEDIR", None)
        system = Path("/usr/share/locale")
        if not i18n._has_catalog(system):
            self.skipTest("hostsdir.mo not installed under /usr/share/locale")

        with mock.patch.object(i18n.gettext, "translation", wraps=i18n.gettext.translation) as tr:
            trans = i18n.init_i18n("/usr/bin/edhosts")
        self.assertTrue(tr.called)
        kwargs = tr.call_args.kwargs
        self.assertEqual(kwargs.get("localedir"), str(system))
        # zh_CN catalog should be a real GNUTranslations when LANGUAGE asks for it
        os.environ["LANGUAGE"] = "zh_CN"
        try:
            i18n.init_i18n("/usr/bin/edhosts")
            zh = i18n._("Usage: edhosts [OPTIONS] [--] [ENTRIES...]\n")
            self.assertNotEqual(
                zh,
                "Usage: edhosts [OPTIONS] [--] [ENTRIES...]\n",
            )
        finally:
            os.environ.pop("LANGUAGE", None)

    def test_build_po_preferred(self) -> None:
        build_po = Path(__file__).resolve().parents[1] / "build" / "po"
        if not build_po.is_dir():
            self.skipTest("build/po missing")
        os.environ.pop("HOSTSDIR_LOCALEDIR", None)
        launcher = str(build_po.parent / "edhosts")
        with mock.patch.object(i18n.gettext, "translation", wraps=i18n.gettext.translation) as tr:
            i18n.init_i18n(launcher)
        self.assertEqual(tr.call_args.kwargs.get("localedir"), str(build_po))


if __name__ == "__main__":
    unittest.main()
