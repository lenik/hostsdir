# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

def _env_bool(name: str) -> bool | None:
    raw = os.environ.get(name)
    if raw is None:
        return None
    v = raw.strip().lower()
    if v in ("1", "true", "yes", "on"):
        return True
    if v in ("0", "false", "no", "off"):
        return False
    return None


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _dnsmasq_conf_paths() -> list[Path]:
    paths: list[Path] = []
    for p in (
        Path("/var/etc/dnsmasq.conf"),
        Path("/etc/dnsmasq.conf"),
        Path("/tmp/dnsmasq.conf"),
    ):
        if p.is_file():
            paths.append(p)
    # OpenWrt UCI-generated conf: /var/etc/dnsmasq.conf.cfg*
    var_etc = Path("/var/etc")
    if var_etc.is_dir():
        paths.extend(sorted(var_etc.glob("dnsmasq.conf*")))
    # de-dupe while preserving order
    seen: set[Path] = set()
    out: list[Path] = []
    for p in paths:
        rp = p.resolve() if p.exists() else p
        if rp in seen:
            continue
        seen.add(rp)
        out.append(p)
    return out


def _dnsmasq_conf_has_no_hosts(text: str) -> bool:
    """Return True if conf disables loading /etc/hosts (`no-hosts`)."""
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        # dnsmasq accepts bare `no-hosts` or long `--no-hosts`
        if s in ("no-hosts", "--no-hosts") or s.startswith("no-hosts="):
            return True
        if re.match(r"^--?no-hosts(?:\s|=|$)", s):
            return True
    return False


def dnsmasq_available() -> bool:
    """True if a dnsmasq binary or generated conf is present."""
    for name in ("dnsmasq",):
        for base in ("/usr/sbin", "/usr/bin", "/sbin", "/bin"):
            if (Path(base) / name).is_file():
                return True
    return bool(_dnsmasq_conf_paths())


def dnsmasq_running() -> bool:
    """True if a dnsmasq process is currently running.

    Inspects ``/proc/*/cmdline`` (works under OpenWrt ujail wrappers that
    still exec ``dnsmasq``). Independent of resolv.conf, which is a client
    runtime choice and may point at upstream DNS while dnsmasq still serves
    LAN clients from ``/etc/hosts``.
    """
    proc = Path("/proc")
    if not proc.is_dir():
        return False
    try:
        entries = list(proc.iterdir())
    except OSError:
        return False
    for entry in entries:
        name = entry.name
        if not name.isdigit():
            continue
        try:
            cmdline = (entry / "cmdline").read_bytes()
        except OSError:
            continue
        if not cmdline:
            continue
        # argv0 may be a path; also match later args (rare wrappers).
        for part in cmdline.split(b"\0"):
            if not part:
                continue
            token = part.decode("utf-8", "replace")
            if Path(token).name == "dnsmasq":
                return True
    return False


def dnsmasq_loads_etc_hosts() -> bool:
    """True when dnsmasq is configured to read /etc/hosts (default)."""
    confs = _dnsmasq_conf_paths()
    if not confs:
        # Binary present but no conf yet → dnsmasq default is to load /etc/hosts.
        return dnsmasq_available()
    # If any active conf sets no-hosts, treat as not loading /etc/hosts.
    for conf in confs:
        if _dnsmasq_conf_has_no_hosts(_read_text(conf)):
            return False
    return True


def needs_plain_hosts_for_dnsmasq() -> bool:
    """dnsmasq is in use and loads /etc/hosts (column-0 required)."""
    if not dnsmasq_running():
        return False
    return dnsmasq_loads_etc_hosts()


def needs_plain_hosts_for_macos() -> bool:
    """macOS mDNSResponder / getaddrinfo requires column-0 addresses in /etc/hosts."""
    return sys.platform == "darwin"


def use_embedded_hosts_format() -> bool:
    """Whether compiled hosts must use a column-0 / plain hosts(5) layout.

    Detect the *strict consumer*, not the distro name and not resolv.conf:

    - glibc ``nss_files`` / musl ``getaddrinfo``: skip leading blanks
    - **dnsmasq**: requires the address at column 0 when loading ``/etc/hosts``
    - **macOS (darwin)**: ``mDNSResponder`` / ``getaddrinfo`` rejects indented lines

    So plain format is used on macOS, or when a dnsmasq process is running and it
    still loads ``/etc/hosts`` (no ``no-hosts``). resolv.conf is ignored: upstream
    nameservers there do not mean dnsmasq is unused for hosts.

    Also prefer one hostname per address line in that mode.

    Override with HOSTSDIR_ONE_NAME / EDHOSTS_ONE_NAME / HOSTSDIR_PLAIN_HOSTS
    (1/0, true/false, yes/no, on/off).
    """
    for key in ("HOSTSDIR_PLAIN_HOSTS", "HOSTSDIR_ONE_NAME", "EDHOSTS_ONE_NAME"):
        forced = _env_bool(key)
        if forced is not None:
            return forced

    return needs_plain_hosts_for_macos() or needs_plain_hosts_for_dnsmasq()


# Back-compat alias.
needs_one_name_per_address = use_embedded_hosts_format
