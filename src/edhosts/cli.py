# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import sys
from pathlib import Path
from typing import TextIO

import edhosts
import edhosts.logutil as logutil
from .build import build_a_out, rebuild
from .editor import run_editor, run_shell
from .i18n import _, init_i18n
from .logutil import die
from .ops import do_add, do_delete, do_list, do_update, do_upsert
from .parse import split_group_entry
from .paths import resolve_hostsdir

PACKAGE = "hostsdir"
AUTHOR = "Lenik"
EMAIL = "hostsdir@bodz.net"
YEAR = 2026


def usage(out: TextIO) -> None:
    out.write(_("Usage: edhosts [OPTIONS] [--] [ENTRIES...]\n"))
    out.write(_("Edit hosts.d fragments and rebuild") + "\n\n")
    out.write(
        _("  -e, --editor          Open editor (kate, then code) and rebuild after close\n")
    )
    out.write(_("  -a, --add             Add only, no update\n"))
    out.write(_("  -u, --update          Update only, no add/delete\n"))
    out.write(_("  -d, --delete          Remove entries by addr/name\n"))
    out.write(_("  -l, --list            List entries matching addr/name\n"))
    out.write(_("  -b, --build           Build a.out from SRCDIR (default: hosts dir)\n"))
    out.write(
        _("  -g, --group=NAME      Target group file NAME.H (default by-date/YYYYmmdd.H)\n")
    )
    out.write(
        _("  -i, --interactive     Confirm deletion (default for interactive tty)\n")
    )
    out.write(_("  -f, --force           Never confirm deletion\n"))
    out.write(_("  -q, --quiet\n"))
    out.write(_("  -v, --verbose\n"))
    out.write(_("  -h, --help\n"))
    out.write(_("      --version\n"))
    out.write(
        _(
            "\n"
            "Entries (mode inferred when -a/-u/-d/-l omitted):\n"
            "  ADDR=NAMES    Add or update, e.g. 1.2.3.4=foo,bar.cat\n"
            "  -addrs LIST   Delete by addresses (comma-separated, wildcards ok)\n"
            "  -names LIST   Delete by names (comma-separated, wildcards ok)\n"
            "  /PATTERN      List mappings matching PATTERN on addr or name\n"
            "\n"
            "Group prefix (optional on any entry):\n"
            "  GROUP/ENTRY   e.g. my/1.2.3.4=host  or  my/*  or  lan/gw/10.0.0.1=x\n"
            "                Selects group file GROUP.H (same as -g GROUP).\n"
            "                For list/delete, also searches files under GROUP/ .\n"
            "\n"
            "With explicit -d/-l, ADDR / NAME / ADDR=NAMES filters are also accepted.\n"
            "\n"
            "Modes:\n"
            "  (no args)     Open a shell in hosts.d; rebuild after exit\n"
            "  -e            Open a GUI editor on hosts.d; rebuild after close\n"
            "  -a            Add only — append to group file (skip if ADDR exists)\n"
            "  -u            Update only — replace NAMES; move matches into group file\n"
            "  -d            Delete by ADDR and/or NAME\n"
            "  -l            List matching mappings (all if no ENTRIES)\n"
            "  -b            Build a.out [SRCDIR] (hosts.local + **/*.{H,h,com,net,org,cn})\n"
            "\n"
            "Group file (-g/--group NAME, or GROUP/ on an entry):\n"
            "  Writes to NAME.H under hosts.d (NAME may include directories).\n"
            "  Default group is by-date/YYYYmmdd.H.\n"
            "  Update/upsert moves existing matching lines into the group file.\n"
            "\n"
            "Wildcards (*, ?) are allowed in ADDR/NAME for -u/-d/-l and inferred forms.\n"
        )
    )
    out.write(_("\nReport bugs to: <{email}>\n").format(email=EMAIL))


def show_version(out: TextIO, version: str) -> None:
    out.write(f"edhosts {version}\n")
    out.write(_("Copyright (C) {year} {author}\n").format(year=YEAR, author=AUTHOR))
    out.write(
        _("License AGPL-3.0-or-later: <https://www.gnu.org/licenses/agpl-3.0.html>\n")
    )
    out.write(
        _("This is free software: you are free to change and redistribute it.\n")
    )
    out.write(_("There is NO WARRANTY, to the extent permitted by law.\n"))


def infer_mode_from_entries(entries: list[str]) -> str:
    kinds: list[str] = []
    for e in entries:
        if e.startswith("/"):
            kinds.append("list")
            continue
        split = split_group_entry(e)
        if "=" in split.body:
            kinds.append("upsert")
        elif split.group:
            kinds.append("list")
        else:
            die(
                _(
                    "cannot infer mode from '{entry}' "
                    "(use ADDR=NAMES, GROUP/..., -addrs, -names, or /PATTERN)"
                ).format(entry=e)
            )
    kind = kinds[0]
    if any(k != kind for k in kinds):
        die(
            _(
                "mixed entry forms; use one of ADDR=NAMES, GROUP/..., "
                "-addrs/-names, or /PATTERN"
            )
        )
    return kind


def _extract_addrs_names(argv: list[str]) -> tuple[list[str], str | None, list[str]]:
    rest: list[str] = []
    pending_mode: str | None = None
    pending: list[str] = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "-addrs":
            i += 1
            if i >= len(argv):
                die(_("-addrs needs a value"))
            pending_mode = "delete"
            for tok in argv[i].split(","):
                tok = tok.replace(" ", "")
                if tok:
                    pending.append(tok)
            i += 1
            continue
        if a == "-names":
            i += 1
            if i >= len(argv):
                die(_("-names needs a value"))
            pending_mode = "delete"
            for tok in argv[i].split(","):
                tok = tok.replace(" ", "")
                if tok:
                    pending.append(f"={tok}")
            i += 1
            continue
        rest.append(a)
        i += 1
    return rest, pending_mode, pending


def parse_options(
    argv: list[str],
) -> tuple[str | None, str, bool | None, bool, str | None, list[str]]:
    mode: str | None = None
    group = ""
    interactive_set: bool | None = None
    force = False
    output: str | None = None
    entries: list[str] = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            usage(sys.stdout)
            raise SystemExit(0)
        if a == "--version":
            show_version(sys.stdout, edhosts.__version__)
            raise SystemExit(0)
        if a in ("-e", "--editor"):
            mode = "editor"
        elif a in ("-a", "--add"):
            mode = "add"
        elif a in ("-u", "--update"):
            mode = "update"
        elif a in ("-d", "--delete"):
            mode = "delete"
        elif a in ("-l", "--list"):
            mode = "list"
        elif a in ("-b", "--build"):
            mode = "build"
        elif a in ("-o", "--output"):
            i += 1
            if i >= len(argv):
                die(_("{opt} needs a value").format(opt=a))
            output = argv[i]
        elif a.startswith("--output="):
            output = a.split("=", 1)[1]
        elif a in ("-g", "--group"):
            i += 1
            if i >= len(argv):
                die(_("{opt} needs a value").format(opt=a))
            group = argv[i]
        elif a.startswith("--group="):
            group = a.split("=", 1)[1]
        elif a in ("-i", "--interactive"):
            interactive_set = True
        elif a in ("-f", "--force"):
            force = True
            interactive_set = False
        elif a in ("-q", "--quiet"):
            logutil.LOGLEVEL -= 1
        elif a in ("-v", "--verbose"):
            logutil.LOGLEVEL += 1
        elif a == "--":
            entries.extend(argv[i + 1 :])
            break
        elif a.startswith("-") and a != "-":
            die(_("invalid option: {opt}").format(opt=a))
        else:
            entries.append(a)
        i += 1
    return mode, group, interactive_set, force, output, entries


def main(argv: list[str] | None = None, *, version: str | None = None) -> int:
    if argv is None:
        argv = sys.argv
    if version:
        edhosts.__version__ = version

    init_i18n(argv[0] if argv else "edhosts")

    rest, pending_mode, pending_entries = _extract_addrs_names(argv[1:])
    mode, group, interactive_set, force, output, entries = parse_options(rest)

    if pending_mode:
        if mode is not None and mode != pending_mode and mode != "delete":
            die(
                _("-addrs/-names cannot be combined with -{mode}").format(mode=mode)
            )
        mode = "delete"
        entries = entries + pending_entries

    script = Path(argv[0]).resolve() if argv else Path("edhosts")
    hostsdir = resolve_hostsdir(script)

    if mode is None:
        mode = infer_mode_from_entries(entries) if entries else "shell"

    if mode == "shell":
        run_shell(hostsdir)
        rebuild(hostsdir)
    elif mode == "editor":
        if entries:
            die(_("ENTRIES not used with --editor"))
        run_editor(hostsdir)
        rebuild(hostsdir)
    elif mode == "add":
        do_add(hostsdir, entries, group)
    elif mode == "update":
        do_update(hostsdir, entries, group)
    elif mode == "upsert":
        do_upsert(hostsdir, entries, group)
    elif mode == "delete":
        do_delete(
            hostsdir,
            entries,
            group,
            force=force,
            interactive_set=interactive_set,
        )
    elif mode == "list":
        do_list(hostsdir, entries, group)
    elif mode == "build":
        if len(entries) > 1:
            die(_("usage: edhosts -b/--build [-o OUT] [SRCDIR]"))
        src = Path(entries[0]) if entries else hostsdir
        build_a_out(src, out=Path(output) if output else None)
    else:
        die(_("internal: unknown mode {mode}").format(mode=mode))
    return 0
