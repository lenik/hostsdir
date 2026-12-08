# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field

_ADDR_RE = re.compile(r"^[0-9a-fA-F.:*?]+$")


def glob_match(pattern: str, value: str) -> bool:
    """Shell-style * / ? match (case-sensitive)."""
    return fnmatch.fnmatchcase(value, pattern)


def is_addr_token(token: str) -> bool:
    return bool(_ADDR_RE.match(token))


@dataclass
class SplitEntry:
    group: str  # may be empty
    body: str


def split_group_entry(spec: str) -> SplitEntry:
    """Split optional GROUP/ prefix from an entry."""
    if spec.startswith("/") or "/" not in spec:
        return SplitEntry("", spec)

    if "=" in spec:
        left, names = spec.split("=", 1)
        if "/" in left:
            group, addr = left.rsplit("/", 1)
            return SplitEntry(group, f"{addr}={names}")
        return SplitEntry("", spec)

    group, body = spec.rsplit("/", 1)
    return SplitEntry(group, body or "*")


@dataclass
class ParsedEntry:
    addr: str
    names: list[str] = field(default_factory=list)
    has_eq: bool = False


def parse_entry(spec: str) -> ParsedEntry:
    """Parse entry body (after group split)."""
    if "=" in spec:
        addr, names_csv = spec.split("=", 1)
        names = [n.replace(" ", "") for n in names_csv.split(",") if n.replace(" ", "")]
        return ParsedEntry(addr or "*", names, has_eq=True)
    if is_addr_token(spec):
        return ParsedEntry(spec)
    return ParsedEntry("*", [spec])


def format_names(addr: str, names: list[str]) -> str:
    if not names:
        return addr
    return addr + "\t" + "\t".join(names)


def is_comment_or_blank(line: str) -> bool:
    s = line.lstrip()
    return not s or s.startswith("#")


def tokenize_hosts_line(line: str) -> tuple[str, list[str]] | None:
    if is_comment_or_blank(line):
        return None
    parts = line.split()
    if not parts:
        return None
    return parts[0], parts[1:]
