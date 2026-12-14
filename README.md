# hostsdir

Fragmented hosts(5) sources under `/etc/hosts.d`, managed with `edhosts(1)`.

Package name: **hostsdir**. Shipped samples: **`example/`**, **`hosts.local`**, and **`Makefile`** → `/etc/hosts.d`.

Fragment extension is **`.H`** (also accepts legacy `.h`). Modelines:

```
# -*- mode: hosts -*-
# vim: set filetype=hosts :
```

## Build / install

```bash
meson setup build -Dprefix=/usr
ninja -C build
DESTDIR=/tmp/stage meson install -C build
```

`edhosts` is a Python 3 CLI (`src/edhosts/` package + `src/edhosts.py.in` launcher).

### Watch service

`hostsdir-watch` (`/usr/libexec/hostsdir-watch`) uses `inotifywait` /
`fsnotifywait` to rebuild `/etc/hosts.d/a.out` when fragments change.
Package postinst enables it only when a waiter is on `PATH`
(systemd unit, or OpenWrt `/etc/init.d/hostsdir-watch`).

## Editor support

| Editor | Path |
|--------|------|
| Vim | `editors/vim/` → `/usr/share/vim/vimfiles/` |
| Emacs | `editors/emacs/hosts-mode.el` |
| Pluma/Gedit | `editors/gtksourceview/hosts.lang` |
| VS Code / Cursor | `editors/vscode/` (VSIX) |

### Publish VSIX (VS Marketplace + Open VSX)

```bash
cd editors/vscode
pnpm install
pnpm run package          # → hostsdir-X.Y.Z.vsix
# tokens: vsce login; ~/.identity/open-vsx.id for ovsx
pnpm run publish:vsce
pnpm run publish:ovsx
```

## License

AGPL-3.0-or-later. See `LICENSE`.
