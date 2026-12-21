# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path

from .i18n import _
from .logutil import die, log1
from .parse import tokenize_hosts_line
from .paths import host_files
from .platform import use_embedded_hosts_format


def expand_one_name_lines(line: str) -> list[str]:
    """Split ``ADDR a b c`` into one hostname per line; leave other lines as-is."""
    tok = tokenize_hosts_line(line)
    if tok is None:
        return [line]
    addr, names = tok
    if len(names) <= 1:
        return [line]
    leading = line[: len(line) - len(line.lstrip())]
    return [f"{leading}{addr}\t{name}" for name in names]


def _emit_lines(line: str, *, one_name: bool) -> list[str]:
    if one_name:
        return expand_one_name_lines(line)
    return [line]


def build_a_out(srcdir: Path, out: Path | None = None) -> None:
    """Concatenate hosts.local + fragment tree into OUT (default: SRCDIR/a.out)."""
    if not srcdir.is_dir():
        die(_("not a directory: {srcdir}").format(srcdir=srcdir))

    out = out if out is not None else (srcdir / "a.out")
    log1(_("compile {path} ...").format(path=out))

    # OpenWrt dnsmasq requires address at column 0 (no leading indent).
    embedded = use_embedded_hosts_format()
    line_prefix = "" if embedded else "    "
    if embedded:
        log1(_("plain hosts format (dnsmasq; no indent)"))

    chunks: list[str] = []
    local = srcdir / "hosts.local"
    if local.is_file():
        chunks.append("# source: hosts.local\n")
        for line in local.read_text(encoding="utf-8", errors="replace").splitlines():
            for out_line in _emit_lines(line, one_name=embedded):
                chunks.append(f"{line_prefix}{out_line}\n")
        chunks.append("\n")

    for rel in host_files(srcdir):
        chunks.append(f"# source: {rel}\n")
        text = (srcdir / rel).read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            for out_line in _emit_lines(line, one_name=embedded):
                chunks.append(f"{line_prefix}{out_line}\n")
        chunks.append("\n")

    fd, tmp_name = tempfile.mkstemp(prefix="edhosts-", dir=str(out.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("".join(chunks))
        if out.is_symlink():
            out.unlink()
        elif out.exists():
            out.chmod(0o644)
            out.unlink()
        os.replace(tmp_name, out)
        out.chmod(0o444 if out.name == "a.out" else 0o644)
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
