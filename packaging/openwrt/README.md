# OpenWrt (opkg / .ipk)

Architecture-independent package (`all`): Meson install into a stage tree,
then pack `control.tar.gz` + `data.tar.gz` like OpenWrt’s legacy ipk format.

```bash
make -C packaging/openwrt          # → out/hostsdir_<ver>_all.ipk
make -C packaging/openwrt deploy   # scp -O (or ssh pipe) + opkg on HOST=ban1
```

Depends: `python3`, `make`. Postinst builds `/etc/hosts.d/a.out` and, when
`/etc/hosts` is not already a symlink, backs it up to `/etc/hosts.pre-hostsdir`
and links `/etc/hosts` → `hosts.d/a.out`.

Sample `example/*.H` fragments are relocated to `/usr/share/doc/hostsdir/example`
so they are not compiled into the live hosts file on the router.

`hostsdir-watch` (procd `/etc/init.d/hostsdir-watch`) is enabled by postinst
only when `inotifywait` or `fsnotifywait` is on `PATH` (install OpenWrt
package `inotifywait`).
