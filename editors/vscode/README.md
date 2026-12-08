# Hosts (hostsdir)

VS Code / Cursor / compatible editors: language mode **hosts** for
[hostsdir](https://github.com/lenik/hostsdir) fragments.

## Recognizes

- `*.H`, `*.hosts`, `hosts.local`, `/etc/hosts`
- First-line modeline: `# -*- mode: hosts -*-`

## Highlighting

- `#` comments
- IPv4 / IPv6 addresses
- Hostnames / aliases

## Install

From the marketplace (VS Marketplace / Open VSX), or:

```bash
cd editors/vscode
pnpm install
pnpm run package
code --install-extension hostsdir-*.vsix
```

## Related editors

This package also ships Vim, Emacs, and GtkSourceView (Pluma/Gedit) modes under
`editors/` in the hostsdir source tree.
