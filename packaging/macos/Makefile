# macOS packaging
#
# Native Darwin: stage files into $(STAGE) (with macOS launchd watcher & postinstall), then pkgbuild.
# Other hosts: $HOME/.config/hosts.d/macos.build-host (see packaging/lib/host.sh).

include ../lib/common.mk

KIND    := macos
OUTDIR  := $(CURDIR)/out
STAGE   := $(CURDIR)/stage
BUILD   := $(CURDIR)/build
SCRIPTS := $(CURDIR)/scripts
IDENTIFIER ?= net.bodz.$(NAME)
ARTIFACT := $(OUTDIR)/$(NAME)-$(VERSION).pkg

.PHONY: all local stage pkg clean

all:
	"$(HOST_SH)" run $(KIND) -- $(MAKE) -C "$(CURDIR)" local

local: $(ARTIFACT)

stage:
	rm -rf "$(STAGE)" "$(BUILD)"
	mkdir -p "$(STAGE)/usr/local/bin" \
		"$(STAGE)/usr/local/libexec" \
		"$(STAGE)/usr/local/share/hostsdir" \
		"$(STAGE)/usr/local/share/bash-completion/completions" \
		"$(STAGE)/usr/local/share/man/man1" \
		"$(STAGE)/usr/local/share/man/man5" \
		"$(STAGE)/usr/local/share/doc/hostsdir" \
		"$(STAGE)/etc/hosts.d" \
		"$(STAGE)/Library/LaunchDaemons"
	sed -e '1s|^#!/usr/bin/python3|#!/usr/bin/env python3|' \
		-e 's|@VERSION@|$(VERSION)|g' \
		"$(SRCDIR)/src/edhosts.py.in" > "$(STAGE)/usr/local/bin/edhosts"
	chmod 755 "$(STAGE)/usr/local/bin/edhosts"
	cp -R "$(SRCDIR)/src/edhosts" "$(STAGE)/usr/local/share/hostsdir/"
	find "$(STAGE)/usr/local/share/hostsdir/edhosts" -name '__pycache__' -exec rm -rf {} +
	cp "$(SRCDIR)/edhosts.bash" "$(STAGE)/usr/local/share/bash-completion/completions/edhosts"
	[ -f "$(SRCDIR)/build/edhosts.1" ] && cp "$(SRCDIR)/build/edhosts.1" "$(STAGE)/usr/local/share/man/man1/edhosts.1" || true
	[ -f "$(SRCDIR)/build/hostsdir.5" ] && cp "$(SRCDIR)/build/hostsdir.5" "$(STAGE)/usr/local/share/man/man5/hostsdir.5" || true
	cp "$(SRCDIR)/LICENSE" "$(SRCDIR)/README.md" "$(SRCDIR)/README-zh_CN.md" "$(STAGE)/usr/local/share/doc/hostsdir/"
	cp -R "$(SRCDIR)/example" "$(STAGE)/etc/hosts.d/"
	cp "$(SRCDIR)/hosts.local" "$(SRCDIR)/Makefile" "$(STAGE)/etc/hosts.d/"
	cp "$(SRCDIR)/service/macos/hostsdir-watch" "$(STAGE)/usr/local/libexec/hostsdir-watch"
	chmod 755 "$(STAGE)/usr/local/libexec/hostsdir-watch"
	cp "$(SRCDIR)/service/macos/net.bodz.hostsdir-watch.plist" "$(STAGE)/Library/LaunchDaemons/net.bodz.hostsdir-watch.plist"
	chmod 644 "$(STAGE)/Library/LaunchDaemons/net.bodz.hostsdir-watch.plist"

$(ARTIFACT): stage
	mkdir -p "$(OUTDIR)"
	chmod 755 "$(SCRIPTS)/postinstall"
	pkgbuild --root "$(STAGE)" \
		--install-location / \
		--scripts "$(SCRIPTS)" \
		--identifier "$(IDENTIFIER)" \
		--version "$(VERSION)" \
		"$(ARTIFACT)"
	@echo "$(ARTIFACT)"

pkg: $(ARTIFACT)

clean:
	rm -rf "$(OUTDIR)" "$(STAGE)" "$(BUILD)"
