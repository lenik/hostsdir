# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

from .i18n import _
from .logutil import die, log1
from .paths import host_files


def build_a_out(srcdir: Path) -> None:
    """Concatenate hosts.local + fragment tree into SRCDIR/a.out."""
    if not srcdir.is_dir():
        die(_("not a directory: {srcdir}").format(srcdir=srcdir))

    out = srcdir / "a.out"
    log1(_("compile {path} ...").format(path=out))

    chunks: list[str] = []
    local = srcdir / "hosts.local"
    if local.is_file():
        chunks.append("# source: hosts.local\n")
        for line in local.read_text(encoding="utf-8", errors="replace").splitlines():
            chunks.append(f"    {line}\n")
        chunks.append("\n")

    for rel in host_files(srcdir):
        chunks.append(f"# source: {rel}\n")
        text = (srcdir / rel).read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            chunks.append(f"    {line}\n")
        chunks.append("\n")

    fd, tmp_name = tempfile.mkstemp(prefix="edhosts-", dir=str(srcdir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("".join(chunks))
        if out.exists():
            out.chmod(0o644)
            out.unlink()
        os.replace(tmp_name, out)
        out.chmod(0o444)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise

    nonempty = re.compile(r"^\s*$")
    records = sum(
        1
        for line in out.read_text(encoding="utf-8", errors="replace").splitlines()
        if not nonempty.match(line)
    )
    log1(_("found {n} records.").format(n=records))


def rebuild(hostsdir: Path) -> None:
    build_a_out(hostsdir)
