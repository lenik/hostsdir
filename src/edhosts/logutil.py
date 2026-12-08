# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import sys
from typing import NoReturn

# Matches shlib cliboot defaults (LOGLEVEL=1 → _log1 visible).
LOGLEVEL = 1


def die(msg: str, code: int = 1) -> NoReturn:
    print(f"edhosts: {msg}", file=sys.stderr)
    raise SystemExit(code)


def warn(msg: str) -> None:
    if LOGLEVEL >= 0:
        print(f"edhosts: warning: {msg}", file=sys.stderr)


def log1(msg: str) -> None:
    if LOGLEVEL >= 1:
        print(f"edhosts: {msg}", file=sys.stderr)


def log2(msg: str) -> None:
    if LOGLEVEL >= 2:
        print(f"edhosts: {msg}", file=sys.stderr)
