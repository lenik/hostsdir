# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

FRAGMENT_EXTS = (".H", ".h", ".com", ".net", ".org", ".cn")
MODELINE_MARKERS = ("filetype=hosts", "mode: hosts")
FILETYPE_HEADER = (
    "# -*- mode: hosts -*-\n"
    "# vim: set filetype=hosts :\n"
)


def find_pkg_root(start: Path) -> Path | None:
    d = start.resolve()
    while True:
        if (d / "meson.build").is_file() and (d / "VERSION").is_file():
            return d
        if d.parent == d:
            return None
        d = d.parent


def resolve_hostsdir(script_path: Path | None = None) -> Path:
    """EDHOSTS_DIR, else /etc/hosts.d (or package root samples in a checkout)."""
    env = os.environ.get("EDHOSTS_DIR")
    if env:
        return Path(env)

    candidates: list[Path] = []
    if script_path is not None:
        root = find_pkg_root(script_path.parent)
        if root is not None:
            candidates.append(root)
    root = find_pkg_root(Path.cwd())
    if root is not None and root not in candidates:
        candidates.append(root)

    for root in candidates:
        # Source checkout: example/ + hosts.local at package root → install to /etc/hosts.d
        if (root / "example").is_dir() and (root / "hosts.local").is_file():
            return root
        # Legacy layout (etc/hosts.d samples)
        sample = root / "etc" / "hosts.d"
        if sample.is_dir():
            return sample

    return Path("/etc/hosts.d")


def effective_group(cli_group: str, entry_group: str = "") -> str:
    if entry_group:
        return entry_group
    return cli_group or ""


def group_file_rel(hostsdir: Path, cli_group: str, entry_group: str = "") -> str:
    g = effective_group(cli_group, entry_group)
    if g:
        g = g.lstrip("./")
        if not (g.endswith(".H") or g.endswith(".h")):
            g = f"{g}.H"
        return g
    return f"by-date/{date.today().strftime('%Y%m%d')}.H"


def group_file(hostsdir: Path, cli_group: str, entry_group: str = "") -> Path:
    return hostsdir / group_file_rel(hostsdir, cli_group, entry_group)


def write_filetype_header(path: Path) -> None:
    path.write_text(FILETYPE_HEADER, encoding="utf-8")


def ensure_groupfile(hostsdir: Path, cli_group: str, entry_group: str = "") -> Path:
    path = group_file(hostsdir, cli_group, entry_group)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file() or path.stat().st_size == 0:
        write_filetype_header(path)
        return path
    head = path.read_text(encoding="utf-8", errors="replace").splitlines()[:5]
    joined = "\n".join(head)
    if not any(m in joined for m in MODELINE_MARKERS):
        body = path.read_text(encoding="utf-8", errors="replace")
        path.write_text(FILETYPE_HEADER + body, encoding="utf-8")
    return path


def _is_fragment(path: Path) -> bool:
    return path.is_file() and path.suffix in FRAGMENT_EXTS


def host_files(hostsdir: Path, scope: str = "") -> list[str]:
    """Relative fragment paths, optionally scoped to a group name."""
    hostsdir = hostsdir.resolve()
    out: list[str] = []

    if not scope:
        for p in sorted(hostsdir.rglob("*")):
            if _is_fragment(p):
                out.append(p.relative_to(hostsdir).as_posix())
        return out

    scope = scope.lstrip("./")
    if scope.endswith(".H") or scope.endswith(".h"):
        scope = scope.rsplit(".", 1)[0]

    for ext in FRAGMENT_EXTS:
        cand = hostsdir / f"{scope}{ext}"
        if cand.is_file():
            out.append(cand.relative_to(hostsdir).as_posix())

    scopedir = hostsdir / scope
    if scopedir.is_dir():
        for p in sorted(scopedir.rglob("*")):
            if _is_fragment(p):
                out.append(p.relative_to(hostsdir).as_posix())

    # de-dupe preserving order
    seen: set[str] = set()
    uniq: list[str] = []
    for rel in out:
        if rel not in seen:
            seen.add(rel)
            uniq.append(rel)
    return uniq
