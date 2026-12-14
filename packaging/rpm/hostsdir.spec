# Version is injected by packaging/rpm/Makefile via `zfr version`.
# RPM Version cannot contain '-'; use `zfr version -r` (hyphens → '_').
# srcversion is the unsanitized Meson/git version and names the tarball.
%{!?version:%global version 0.0.0}
%{!?srcversion:%global srcversion %{version}}

%global debug_package %{nil}

Name:           hostsdir
Version:        %{version}
Release:        1%{?dist}
Summary:        Fragmented hosts(5) sources with edhosts(1) manager

License:        AGPL-3.0-or-later
URL:            https://github.com/lenik/hostsdir
Packager:       Lenik <hostsdir@bodz.net>
Source0:        hostsdir-%{srcversion}.tar.xz

BuildArch:      noarch
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  asciidoctor
BuildRequires:  python3
BuildRequires:  gettext

Requires:       python3
Requires:       make
Recommends:     inotify-tools

%description
hostsdir keeps /etc/hosts mappings as small fragments under /etc/hosts.d,
compiled into a single a.out via make. The edhosts tool (Python 3) adds,
updates, deletes, and lists entries, with AsciiDoc man pages and bash
completion. Optional hostsdir-watch rebuilds a.out on fragment changes
when inotifywait is installed.

%prep
%setup -q -n hostsdir-%{srcversion}

%build
meson setup build \
    --prefix=%{_prefix} \
    --bindir=%{_bindir} \
    --datadir=%{_datadir} \
    --mandir=%{_mandir} \
    --sysconfdir=%{_sysconfdir} \
    --localstatedir=%{_localstatedir} \
    --buildtype=plain
meson compile -C build

%install
meson install -C build --destdir=%{buildroot}

%files
%{_bindir}/edhosts
%{_libexecdir}/hostsdir-watch
%{_prefix}/lib/systemd/system/hostsdir-watch.service
%{_datadir}/hostsdir/
%{_datadir}/bash-completion/completions/edhosts
%{_mandir}/man1/edhosts.1*
%{_mandir}/man5/hostsdir.5*
%{_mandir}/*/man1/edhosts.1*
%{_mandir}/*/man5/hostsdir.5*
%{_mandir}/*
%config(noreplace) %{_sysconfdir}/hosts.d/
%{_datadir}/vim/*
%{_datadir}/emacs/*
%{_datadir}/gtksourceview-3.0/*
%{_datadir}/gtksourceview-4/*
%{_datadir}/gtksourceview-5/*
%{_datadir}/locale/*/LC_MESSAGES/hostsdir.mo
%{_datadir}/doc/%{name}/

%changelog
* Wed Aug 19 2026 Lenik <hostsdir@bodz.net>
- Align spec with debian/control (Meson, noarch, AGPL-3.0-or-later).
- Version comes from git describe, the same method meson.build uses.
