# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import builtins
import gettext
import locale
import os
from pathlib import Path

TEXT_DOMAIN = "hostsdir"

_translator: gettext.NullTranslations = gettext.NullTranslations()


def _(message: str) -> str:
    """Translate *message* using the catalog bound by ``init_i18n``."""
    return _translator.gettext(message)


def init_i18n(argv0: str) -> gettext.NullTranslations:
    """Bind gettext domain for runtime lookups via ``_``."""
    global _translator

    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass

    localedir = os.environ.get("HOSTSDIR_LOCALEDIR")
    if not localedir:
        exe = Path(argv0).resolve().parent
        for cand in (exe / "po", exe.parent / "po"):
            if cand.is_dir():
                localedir = str(cand)
                break

    _translator = gettext.translation(
        TEXT_DOMAIN,
        localedir=localedir,
        fallback=True,
    )
    builtins._ = _
    return _translator
