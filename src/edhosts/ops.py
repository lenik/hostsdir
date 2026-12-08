# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .build import rebuild
from .i18n import _
from .logutil import die, log1, log2, warn
from .match import MatchPats, addr_exists, list_in_scope, pats_from_parsed
from .parse import format_names, parse_entry, split_group_entry, tokenize_hosts_line
from .paths import effective_group, ensure_groupfile, group_file, group_file_rel, host_files


def do_list(hostsdir: Path, entries: list[str], cli_group: str) -> None:
    if not entries:
        pats = MatchPats(addr_pats=["*"])
        for line in list_in_scope(hostsdir, effective_group(cli_group), pats):
            print(line)
        return

    for e in entries:
        slash = e.startswith("/")
        if slash:
            body = e[1:]
            if not body:
                die(_("empty /PATTERN"))
            eg = effective_group(cli_group)
            pats = MatchPats(addr_pats=[body], name_pats=[body], list_or=True)
        else:
            split = split_group_entry(e)
            eg = effective_group(cli_group, split.group)
            parsed = parse_entry(split.body)
            pats = pats_from_parsed(parsed)
        for line in list_in_scope(hostsdir, eg, pats):
            print(line)


def do_add(hostsdir: Path, entries: list[str], cli_group: str) -> None:
    if not entries:
        die(_("no ENTRIES to add"))
    added = 0
    for e in entries:
        split = split_group_entry(e)
        eg = effective_group(cli_group, split.group)
        ensure_groupfile(hostsdir, cli_group, split.group)
        gf = group_file(hostsdir, cli_group, split.group)
        grel = group_file_rel(hostsdir, cli_group, split.group)
        parsed = parse_entry(split.body)
        if not parsed.has_eq:
            die(_("add requires ADDR=NAMES: {entry}").format(entry=e))
        if any(c in parsed.addr for c in "*?"):
            die(_("wildcards not allowed for add: {entry}").format(entry=e))
        if not parsed.names:
            die(_("no names in entry: {entry}").format(entry=e))
        if addr_exists(hostsdir, parsed.addr):
            warn(_("skip existing address {addr} (add-only)").format(addr=parsed.addr))
            continue
        line = format_names(parsed.addr, parsed.names)
        with gf.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
        log1(_("added: {file}: {line}").format(file=grel, line=line))
        added += 1
    if not added:
        die(_("nothing added"))
    rebuild(hostsdir)


def _atomic_rewrite(path: Path, lines: list[str]) -> None:
    fd, tmp_name = tempfile.mkstemp(prefix="edhosts-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
            if lines:
                fh.write("\n")
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def apply_update_names(
    hostsdir: Path,
    target_group: str,
    addr_pats: list[str],
    new_names: list[str],
) -> int:
    """Update matching addr lines and move them into the group file."""
    ensure_groupfile(hostsdir, "", target_group)
    gf = group_file(hostsdir, "", target_group)
    grel = group_file_rel(hostsdir, "", target_group)
    new_suffix = format_names("", new_names)
    pats = MatchPats(addr_pats=list(addr_pats))

    updated_by_addr: dict[str, str] = {}
    addr_order: list[str] = []
    seen_addr: set[str] = set()
    gf_resolved = gf.resolve()

    for rel in host_files(hostsdir):
        path = hostsdir / rel
        keep: list[str] = []
        removed = 0
        for lineno, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            tok = tokenize_hosts_line(line)
            if not tok:
                keep.append(line)
                continue
            addr, _names = tok
            if pats.addr_matches(addr):
                updated_by_addr[addr] = addr + new_suffix
                if addr not in seen_addr:
                    seen_addr.add(addr)
                    addr_order.append(addr)
                removed += 1
                if path.resolve() == gf_resolved:
                    log2(f"update {rel}:{lineno}: {line}")
                else:
                    log2(f"move {rel}:{lineno} -> {grel}: {line}")
            else:
                keep.append(line)
        if removed:
            _atomic_rewrite(path, keep)
            log1(
                _("removed from: {file} ({n} line(s))").format(file=rel, n=removed)
            )

    if addr_order:
        with gf.open("a", encoding="utf-8") as fh:
            for a in addr_order:
                fh.write(updated_by_addr[a] + "\n")
                log1(_("group {file}: {line}").format(file=grel, line=updated_by_addr[a]))
    return len(addr_order)


def do_update(hostsdir: Path, entries: list[str], cli_group: str) -> None:
    if not entries:
        die(_("no ENTRIES to update"))
    total = 0
    for e in entries:
        split = split_group_entry(e)
        eg = effective_group(cli_group, split.group)
        parsed = parse_entry(split.body)
        if not parsed.has_eq:
            die(_("update requires ADDR=NAMES: {entry}").format(entry=e))
        if not parsed.names:
            die(_("no names in entry: {entry}").format(entry=e))
        hit = apply_update_names(hostsdir, eg, [parsed.addr], parsed.names)
        if hit == 0:
            warn(_("no match to update: {entry}").format(entry=e))
        else:
            total += hit
    if not total:
        die(_("nothing updated"))
    rebuild(hostsdir)


def do_upsert(hostsdir: Path, entries: list[str], cli_group: str) -> None:
    if not entries:
        die(_("no ENTRIES"))
    changed = False
    for e in entries:
        split = split_group_entry(e)
        eg = effective_group(cli_group, split.group)
        ensure_groupfile(hostsdir, "", eg)
        gf = group_file(hostsdir, "", eg)
        grel = group_file_rel(hostsdir, "", eg)
        parsed = parse_entry(split.body)
        if not parsed.has_eq:
            die(_("expected ADDR=NAMES: {entry}").format(entry=e))
        if not parsed.names:
            die(_("no names in entry: {entry}").format(entry=e))

        wild = any(c in parsed.addr for c in "*?")
        if wild or addr_exists(hostsdir, parsed.addr):
            hit = apply_update_names(hostsdir, eg, [parsed.addr], parsed.names)
            if hit == 0:
                warn(_("no match to update: {entry}").format(entry=e))
            else:
                changed = True
        else:
            line = format_names(parsed.addr, parsed.names)
            with gf.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
            log1(_("added: {file}: {line}").format(file=grel, line=line))
            changed = True
    if not changed:
        die(_("nothing changed"))
    rebuild(hostsdir)


def confirm_delete(
    prompt: str,
    *,
    force: bool,
    interactive_set: bool | None,
) -> bool:
    if force or interactive_set is False:
        return True
    if interactive_set is None and not sys.stdin.isatty():
        return True
    try:
        ans = input(f"{prompt} [y/N] ")
    except EOFError:
        return False
    return ans.lower() in ("y", "yes")


@dataclass
class DelPlan:
    file: str
    lineno: int
    kind: str  # drop | strip
    detail: str


def do_delete(
    hostsdir: Path,
    entries: list[str],
    cli_group: str,
    *,
    force: bool,
    interactive_set: bool | None,
) -> None:
    if not entries:
        die(_("no ENTRIES to delete"))

    plan: list[DelPlan] = []
    planned: set[str] = set()

    for e in entries:
        split = split_group_entry(e)
        eg = effective_group(cli_group, split.group)
        parsed = parse_entry(split.body)
        pats = pats_from_parsed(parsed)

        for rel in host_files(hostsdir, eg):
            path = hostsdir / rel
            for lineno, line in enumerate(
                path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
            ):
                tok = tokenize_hosts_line(line)
                if not tok:
                    continue
                addr, names = tok
                if not pats.line_matches(addr, names):
                    continue
                key = f"{rel}:{lineno}"
                if key in planned:
                    continue
                planned.add(key)

                if pats.name_pats:
                    kept = [n for n in names if not pats.name_matches(n)]
                    stripped = len(kept) < len(names)
                    if not stripped:
                        continue
                    if kept:
                        plan.append(
                            DelPlan(rel, lineno, "strip", format_names(addr, kept))
                        )
                    else:
                        plan.append(DelPlan(rel, lineno, "drop", line))
                else:
                    plan.append(DelPlan(rel, lineno, "drop", line))

    if not plan:
        die(_("no matching entries to delete"))

    for item in plan:
        if item.kind == "drop":
            log1(
                _("delete {file}:{line}: {detail}").format(
                    file=item.file, line=item.lineno, detail=item.detail
                )
            )
        else:
            log1(
                _("strip {file}:{line}: -> {detail}").format(
                    file=item.file, line=item.lineno, detail=item.detail
                )
            )

    if len(plan) == 1:
        prompt = _("Delete/strip {n} matching entry?").format(n=len(plan))
    else:
        prompt = _("Delete/strip {n} matching entries?").format(n=len(plan))
    if not confirm_delete(
        prompt,
        force=force,
        interactive_set=interactive_set,
    ):
        die(_("aborted"))

    by_file: dict[str, list[DelPlan]] = {}
    for item in plan:
        by_file.setdefault(item.file, []).append(item)

    for rel, items in by_file.items():
        drop_at = {i.lineno for i in items if i.kind == "drop"}
        strip_at = {i.lineno: i.detail for i in items if i.kind == "strip"}
        path = hostsdir / rel
        out_lines: list[str] = []
        for lineno, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if lineno in drop_at:
                continue
            if lineno in strip_at:
                out_lines.append(strip_at[lineno])
            else:
                out_lines.append(line)
        _atomic_rewrite(path, out_lines)
        log2(f"wrote {rel}")

    rebuild(hostsdir)
