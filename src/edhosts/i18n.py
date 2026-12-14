# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import builtins
import gettext
import locale
import os
from pathlib import Path

TEXT_DOMAIN = "hostsdir"

# Installed catalogs live under the system prefix. Do not rely on
# gettext's default localedir — under conda/venv ``python3`` that points at
# the interpreter prefix, missing /usr/share/locale.
_SYSTEM_LOCALEDIRS = (
    "/usr/local/share/locale",
    "/usr/share/locale",
)

_translator: gettext.NullTranslations = gettext.NullTranslations()


def _(message: str) -> str:
    """Translate *message* using the catalog bound by ``init_i18n``."""
    return _translator.gettext(message)


def _has_catalog(localedir: Path) -> bool:
    return any(localedir.glob(f"*/LC_MESSAGES/{TEXT_DOMAIN}.mo"))


def init_i18n(argv0: str) -> gettext.NullTranslations:
    """Bind gettext domain for runtime lookups via ``_``."""
    global _translator

    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass

    localedir: str | None = os.environ.get("HOSTSDIR_LOCALEDIR")
    if localedir and not _has_catalog(Path(localedir)):
        localedir = None

    if not localedir:
        exe = Path(argv0).resolve().parent
        for cand in (exe / "po", exe.parent / "po"):
            if cand.is_dir():
                localedir = str(cand)
                break

    if not localedir or not _has_catalog(Path(localedir)):
        for cand in _SYSTEM_LOCALEDIRS:
            if _has_catalog(Path(cand)):
                localedir = cand
                break

    _translator = gettext.translation(
        TEXT_DOMAIN,
        localedir=localedir,
        fallback=True,
    )
    builtins._ = _
    return _translator
