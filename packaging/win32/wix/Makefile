# SPDX-License-Identifier: AGPL-3.0-or-later
# WiX MSI: <pkg>-<ver>.msi
#
# Native Windows: build.cmd → build.ps1 (cmd.exe / PowerShell).
# Linux: optional wixl; otherwise .build-host to Windows.
# Remote Windows: host.sh runs packaging\win32\wix\build.cmd via cmd/ps.

include ../../lib/common.mk

KIND    := wix
OUTDIR  := $(CURDIR)/out
STAGE   := $(CURDIR)/stage
WXS     := $(CURDIR)/product.wxs
FILES   := $(CURDIR)/files.wxs
ARTIFACT := $(OUTDIR)/$(NAME)-$(VERSION).msi

.PHONY: all local wixl clean

all:
	"$(HOST_SH)" run $(KIND) -- $(MAKE) -C "$(CURDIR)" local

local:
ifeq ($(OS),Windows_NT)
	cmd.exe /c "$(CURDIR)/build.cmd" -Name "$(NAME)" -Version "$(VERSION)" -SrcDir "$(SRCDIR)"
else
	@# Optional on Unix; wixl + staged mingw layout is fragile for this package.
	@if command -v wixl >/dev/null 2>&1; then \
		$(MAKE) -C "$(CURDIR)" wixl || { \
			echo "wix: wixl failed; skipping MSI (use Windows build-host)" >&2; \
			exit 0; \
		}; \
	else \
		echo "wix: skipped (no wixl; use build-host on Windows)" >&2; \
	fi
endif

wixl: $(ARTIFACT)

$(ARTIFACT): $(WXS)
	mkdir -p "$(OUTDIR)" "$(STAGE)"
	@set -e; \
	if [ -d "$(CURDIR)/../mingw/stage" ] && [ -n "$$(find "$(CURDIR)/../mingw/stage" -type f 2>/dev/null | head -1)" ]; then \
		rm -rf "$(STAGE)" && mkdir -p "$(STAGE)" && cp -a "$(CURDIR)/../mingw/stage/." "$(STAGE)/"; \
	elif "$(HOST_SH)" can-local mingw; then \
		$(MAKE) -C "$(CURDIR)/../mingw" local; \
		rm -rf "$(STAGE)" && mkdir -p "$(STAGE)" && cp -a "$(CURDIR)/../mingw/stage/." "$(STAGE)/"; \
	else \
		echo "wix (wixl): need ../mingw/stage first" >&2; \
		exit 1; \
	fi; \
	# Prefer WiX heat when present; ignore OpenStack "heat" on PATH.
	if command -v heat >/dev/null 2>&1 && heat dir -? >/dev/null 2>&1; then \
		heat dir "$(STAGE)" -gg -sfrag -srd -cg AppFiles -dr INSTALLDIR \
			-var var.StageDir -out "$(FILES)"; \
	else \
		python3 "$(CURDIR)/gen-files-wxs.py" "$(STAGE)" "$(FILES)"; \
	fi; \
	if command -v wixl >/dev/null 2>&1; then \
		wixl -D PkgName=$(NAME) -D PkgVersion=$(VERSION) \
			-D StageDir="$(STAGE)" \
			-o "$(ARTIFACT)" "$(WXS)" "$(FILES)"; \
	else \
		echo "wix: skipped (no wixl; use build-host on Windows)" >&2; \
		exit 0; \
	fi
	@echo "$(ARTIFACT)"

clean:
	rm -rf "$(OUTDIR)" "$(STAGE)" "$(CURDIR)/build" "$(FILES)" "$(CURDIR)"/*.wixobj
