# SPDX-License-Identifier: AGPL-3.0-or-later
# OpenWrt .ipk (arch:all): meson stage + opkg control tarball.
#
# Native/any host with meson: make local
# Deploy: make deploy HOST=ban1
#
# Remote .build-host builds (if needed): gh-makerelease + openwrt.build-host

include ../lib/common.mk

KIND    := openwrt
OUTDIR  := $(CURDIR)/out
STAGE   := $(CURDIR)/stage
BUILD   := $(CURDIR)/build
CTRL    := $(CURDIR)/control
HOST    ?= ban1

# Prefer debian/changelog for a stable opkg Version (not git-dirty describe).
IPK_VERSION := $(shell dpkg-parsechangelog -l"$(SRCDIR)/debian/changelog" -S Version 2>/dev/null)
ifeq ($(strip $(IPK_VERSION)),)
IPK_VERSION := $(VERSION)
endif

ARTIFACT := $(OUTDIR)/$(NAME)_$(IPK_VERSION)_all.ipk
IPK_BASENAME := $(notdir $(ARTIFACT))

.PHONY: all local stage control pkg deploy clean

all:
	"$(HOST_SH)" run $(KIND) -- $(MAKE) -C "$(CURDIR)" local

local: $(ARTIFACT)

# Always rebuild stage tree (meson install is cheap for this arch:all package).
stage:
	rm -rf "$(STAGE)" "$(BUILD)"
	mkdir -p "$(STAGE)" "$(BUILD)"
	cd "$(SRCDIR)" && meson setup "$(BUILD)" --prefix=/usr --buildtype=release
	meson compile -C "$(BUILD)"
	DESTDIR="$(STAGE)" meson install -C "$(BUILD)"
	@# Keep example fragments out of live hosts.d on routers (docs only).
	@if [ -d "$(STAGE)/etc/hosts.d/example" ]; then \
		mkdir -p "$(STAGE)/usr/share/doc/$(NAME)"; \
		rm -rf "$(STAGE)/usr/share/doc/$(NAME)/example"; \
		mv "$(STAGE)/etc/hosts.d/example" "$(STAGE)/usr/share/doc/$(NAME)/example"; \
	fi
	@# OpenWrt procd unit (not installed via Meson — Debian uses systemd).
	install -d -m 0755 "$(STAGE)/etc/init.d"
	install -m 0755 "$(SRCDIR)/service/openwrt/hostsdir-watch" \
		"$(STAGE)/etc/init.d/hostsdir-watch"
	@# systemd unit is useless on OpenWrt; drop to save flash.
	rm -rf "$(STAGE)/usr/lib/systemd"

control: stage
	rm -rf "$(CTRL)"
	mkdir -p "$(CTRL)"
	@set -e; \
	size=$$(du -sk "$(STAGE)" | cut -f1); \
	{ \
		printf '%s\n' \
			'Package: $(NAME)' \
			'Version: $(IPK_VERSION)' \
			'Depends: python3, make' \
			'Source: $(NAME)' \
			'SourceName: $(NAME)' \
			'License: AGPL-3.0-or-later' \
			'Section: net' \
			'Architecture: all' \
			"Installed-Size: $$size" \
			'Maintainer: Lenik (谢继雷) <$(NAME)@bodz.net>' \
			'Description: Fragmented hosts(5) sources with edhosts(1) manager' \
			' hostsdir keeps /etc/hosts mappings as small fragments under' \
			' /etc/hosts.d, compiled into a single a.out via make.' \
			' Optional hostsdir-watch (procd) rebuilds a.out when' \
			' inotifywait is installed.' \
			; \
	} > "$(CTRL)/control"
	@# Mark shipped hosts.d samples as conffiles (opkg preserve-on-upgrade).
	@{ \
		printf '%s\n' \
			'/etc/hosts.d/Makefile' \
			'/etc/hosts.d/hosts.local' \
			; \
	} > "$(CTRL)/conffiles"
	install -m 0755 "$(CURDIR)/postinst" "$(CTRL)/postinst"
	install -m 0755 "$(CURDIR)/prerm" "$(CTRL)/prerm"

# control is .PHONY → `make local` / `make pkg` always refresh the ipk.
$(ARTIFACT): control
	mkdir -p "$(OUTDIR)"
	@set -e; \
	tmp=$$(mktemp -d); \
	printf '2.0\n' > "$$tmp/debian-binary"; \
	tar --owner=0 --group=0 -C "$(CTRL)" -czf "$$tmp/control.tar.gz" .; \
	tar --owner=0 --group=0 -C "$(STAGE)" -czf "$$tmp/data.tar.gz" .; \
	rm -f "$(ARTIFACT)"; \
	tar --owner=0 --group=0 -C "$$tmp" -czf "$(ARTIFACT)" \
		debian-binary control.tar.gz data.tar.gz; \
	rm -rf "$$tmp"; \
	echo "$(ARTIFACT)"

pkg: $(ARTIFACT)

# Reuse existing ipk when present (`make local` first to refresh).
deploy:
	@test -f "$(ARTIFACT)" || $(MAKE) -C "$(CURDIR)" $(ARTIFACT)
	@set -e; \
	if scp -O "$(ARTIFACT)" "$(HOST):/tmp/$(IPK_BASENAME)" 2>/dev/null; then \
		: ; \
	else \
		ssh "$(HOST)" "cat > /tmp/$(IPK_BASENAME)" < "$(ARTIFACT)"; \
	fi
	ssh "$(HOST)" "opkg install --force-reinstall /tmp/$(IPK_BASENAME) && rm -f /tmp/$(IPK_BASENAME) && edhosts --version && ls -la /etc/hosts /etc/hosts.d/a.out; /etc/init.d/hostsdir-watch status 2>/dev/null || true"

clean:
	rm -rf "$(OUTDIR)" "$(STAGE)" "$(BUILD)" "$(CTRL)"
