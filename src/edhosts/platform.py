# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import re
from pathlib import Path

_LOCAL_NS = frozenset({"127.0.0.1", "::1", "0.0.0.0", "::"})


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


def resolv_uses_loopback_nameserver(
    resolv_path: Path | None = None,
) -> bool:
    """True if /etc/resolv.conf (or *resolv_path*) points at loopback DNS."""
    path = resolv_path or Path("/etc/resolv.conf")
    for line in _read_text(path).splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) >= 2 and parts[0].lower() == "nameserver":
            ns = parts[1].split("%", 1)[0]  # drop zone id on link-local
            if ns in _LOCAL_NS:
                return True
    return False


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
    """dnsmasq is the loopback resolver and loads /etc/hosts strictly."""
    if not resolv_uses_loopback_nameserver():
        return False
    if not dnsmasq_available():
        return False
    return dnsmasq_loads_etc_hosts()


def use_embedded_hosts_format() -> bool:
    """Whether compiled hosts must use a column-0 / plain hosts(5) layout.

    Detect the *strict consumer*, not the distro name:

    - glibc ``nss_files`` / musl ``getaddrinfo``: skip leading blanks
    - **dnsmasq**: requires the address at column 0 when loading ``/etc/hosts``

    So plain format is used when resolv.conf points at loopback DNS **and**
    dnsmasq is present and still loading ``/etc/hosts`` (no ``no-hosts``).

    Also prefer one hostname per address line in that mode.

    Override with HOSTSDIR_ONE_NAME / EDHOSTS_ONE_NAME / HOSTSDIR_PLAIN_HOSTS
    (1/0, true/false, yes/no, on/off).
    """
    for key in ("HOSTSDIR_PLAIN_HOSTS", "HOSTSDIR_ONE_NAME", "EDHOSTS_ONE_NAME"):
        forced = _env_bool(key)
        if forced is not None:
            return forced

    return needs_plain_hosts_for_dnsmasq()


# Back-compat alias.
needs_one_name_per_address = use_embedded_hosts_format
