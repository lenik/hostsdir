# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .parse import ParsedEntry, glob_match, parse_entry, tokenize_hosts_line
from .paths import host_files


@dataclass
class MatchPats:
    addr_pats: list[str] = field(default_factory=list)
    name_pats: list[str] = field(default_factory=list)
    list_or: bool = False

    def addr_matches(self, addr: str) -> bool:
        return any(glob_match(p, addr) for p in self.addr_pats)

    def name_matches(self, name: str) -> bool:
        if not self.name_pats:
            return True
        return any(glob_match(p, name) for p in self.name_pats)

    def line_matches(self, addr: str, names: list[str]) -> bool:
        if self.list_or:
            if self.addr_matches(addr):
                return True
            return any(self.name_matches(n) for n in names)
        if not self.addr_matches(addr):
            return False
        if not self.name_pats:
            return True
        return any(self.name_matches(n) for n in names)


def pats_from_parsed(parsed: ParsedEntry, list_or: bool = False) -> MatchPats:
    return MatchPats(
        addr_pats=[parsed.addr],
        name_pats=list(parsed.names),
        list_or=list_or,
    )


def pats_from_entries(entries: list[str]) -> MatchPats:
    if not entries:
        return MatchPats(addr_pats=["*"])
    addr_pats: list[str] = []
    name_pats: list[str] = []
    for e in entries:
        p = parse_entry(e)
        addr_pats.append(p.addr)
        name_pats.extend(p.names)
    return MatchPats(addr_pats=addr_pats, name_pats=name_pats)


def addr_exists(hostsdir: Path, addr: str, scope: str = "") -> bool:
    for rel in host_files(hostsdir, scope):
        path = hostsdir / rel
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            tok = tokenize_hosts_line(line)
            if tok and tok[0] == addr:
                return True
    return False


def list_in_scope(hostsdir: Path, scope: str, pats: MatchPats) -> list[str]:
    lines_out: list[str] = []
    for rel in host_files(hostsdir, scope):
        path = hostsdir / rel
        for lineno, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            tok = tokenize_hosts_line(line)
            if not tok:
                continue
            addr, names = tok
            if pats.line_matches(addr, names):
                lines_out.append(f"{rel}:{lineno}:\t{line}")
    return lines_out
