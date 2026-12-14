# hostsdir

将 `/etc/hosts` 拆成片段（扩展名 `.H`），用 Python 工具 `edhosts` 管理并合成 `a.out`。

安装示例：源树中的 `example/`、`hosts.local`、`Makefile` → `/etc/hosts.d`。
开发检出时，若包根目录同时有 `example/` 与 `hosts.local`，`edhosts` 会把该目录当作 hosts.d。

手册页提供多语言译本（`man/<locale>/`）。编辑器语法：Vim / Emacs / GtkSourceView / VS Code（`editors/vscode` VSIX）。

可选服务 `hostsdir-watch`：在已安装 `inotifywait`/`fsnotifywait` 时监视
`/etc/hosts.d` 并自动重建 `a.out`（systemd 或 OpenWrt procd）；未安装则保持禁用。

详见 `README.md`。

若 resolv.conf 指向本机 DNS 且 dnsmasq 加载 `/etc/hosts`：编译 `a.out` 时输出无前导缩进行（dnsmasq 要求地址从行首开始），并可拆多别名；`HOSTSDIR_ONE_NAME=0` 关闭。
