# Copyright (C) 2026 Lenik <hostsdir@bodz.net>
# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .i18n import _
from .logutil import die, log1


def pick_editor() -> str:
    if shutil.which("kate"):
        return "kate"
    if shutil.which("code"):
        return "code"
    die(_("no editor found (tried: kate, code)"))


def run_editor(hostsdir: Path) -> None:
    ed = pick_editor()
    log1(_("opening {editor} on {path}").format(editor=ed, path=hostsdir))
    if ed == "kate":
        subprocess.run(["kate", "-b", str(hostsdir)], check=False)
    else:
        subprocess.run(["code", "-w", str(hostsdir)], check=False)


def run_shell(hostsdir: Path) -> None:
    log1(_("please edit hosts files and Ctrl-D to apply."))
    shell = os.environ.get("SHELL", "/bin/bash")
    subprocess.run([shell], cwd=str(hostsdir), check=False)
