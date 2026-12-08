# hostsdir

将 `/etc/hosts` 拆成片段（扩展名 `.H`），用 Python 工具 `edhosts` 管理并合成 `a.out`。

安装示例：源树中的 `example/`、`hosts.local`、`Makefile` → `/etc/hosts.d`。
开发检出时，若包根目录同时有 `example/` 与 `hosts.local`，`edhosts` 会把该目录当作 hosts.d。

手册页提供多语言译本（`man/<locale>/`）。编辑器语法：Vim / Emacs / GtkSourceView / VS Code（`editors/vscode` VSIX）。

详见 `README.md`。
