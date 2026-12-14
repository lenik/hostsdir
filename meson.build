project(
    'hostsdir',
    version: run_command(
        'sh',
        '-c', '''
        v=$(
            command -v zfr >/dev/null 2>&1 && zfr version 2>/dev/null || true
        )
        if [ -z "$v" ] && [ -f VERSION ]; then
            v=$(head -n1 VERSION | tr -d '\r')
            v=${v#v}
        fi
        if [ -z "$v" ]; then
            v="0.0.0" # FIXED TO 0.0.0, DO NOT MODIFY
        fi
        printf '%s' "$v"
        ''',
        check: false,
    ).stdout().strip(),
    license: 'AGPL-3.0-or-later',
)

project_author = 'Lenik'
project_email = 'hostsdir@bodz.net'
project_year = 2026

py = import('python').find_installation('python3')
asciidoctor = find_program('asciidoctor', required: true)
fs = import('fs')

prefix = get_option('prefix')
bindir = prefix / get_option('bindir')
libexecdir = prefix / get_option('libexecdir')
datadir = prefix / get_option('datadir')
mandir = prefix / get_option('mandir')
pkgdocdir = datadir / 'doc' / meson.project_name()
localedir = prefix / get_option('localedir')
systemdsystemunitdir = prefix / 'lib' / 'systemd' / 'system'

subdir('po')

datetime = run_command(
    'sh',
    '-c', '''
    ts=$(git log -1 --format=%ai 2>/dev/null || true)
    if [ -z "$ts" ]; then
        ts=$(date '+%Y-%m-%d %H:%M:%S %z')
    fi
    DATE=${ts%% *}
    rest=${ts#* }
    TIME=${rest%% *}
    printf '%s %s' "$DATE" "$TIME"
    ''',
    check: false,
).stdout().strip().split(' ')

script_cfg = configuration_data()
script_cfg.set('PACKAGE', meson.project_name())
script_cfg.set('VERSION', meson.project_version())
script_cfg.set('DATE', datetime[0])
script_cfg.set('TIME', datetime[1])

# Not named edhosts.py — that would shadow the edhosts/ package when cwd=build.
edhosts_src = configure_file(
    input: 'src/edhosts.py.in',
    output: 'edhosts-launcher.py',
    configuration: script_cfg,
)

custom_target(
    'edhosts',
    input: edhosts_src,
    output: 'edhosts',
    command: [
        py,
        '-c',
        'import os, shutil, sys; shutil.copyfile(sys.argv[1], sys.argv[2]); os.chmod(sys.argv[2], 0o755)',
        '@INPUT@',
        '@OUTPUT@',
    ],
    build_by_default: true,
    install: true,
    install_dir: bindir,
)

# Importable package under $datadir/hostsdir; launcher adds it to sys.path.
install_subdir(
    'src/edhosts',
    install_dir: datadir / meson.project_name(),
    exclude_directories: ['__pycache__'],
)

install_data(
    'edhosts.bash',
    install_dir: datadir / 'bash-completion' / 'completions',
    rename: 'edhosts',
)

# Optional inotify watch daemon (enabled at package postinst when tools exist).
install_data(
    'service/hostsdir-watch',
    install_dir: libexecdir,
    install_mode: 'rwxr-xr-x',
)
install_data(
    'service/hostsdir-watch.service',
    install_dir: systemdsystemunitdir,
)

# Samples → /etc/hosts.d (DESTDIR-aware): example/ + hosts.local + Makefile
install_subdir(
    'example',
    install_dir: '/etc/hosts.d',
)
install_data(
    [
        'hosts.local',
        'Makefile',
    ],
    install_dir: '/etc/hosts.d',
)

# Editor language modes (vim / emacs / GtkSourceView / Pluma)
install_data(
    'editors/vim/ftdetect/hosts.vim',
    install_dir: datadir / 'vim' / 'vimfiles' / 'ftdetect',
)
install_data(
    'editors/vim/syntax/hosts.vim',
    install_dir: datadir / 'vim' / 'vimfiles' / 'syntax',
)
install_data(
    'editors/emacs/hosts-mode.el',
    install_dir: datadir / 'emacs' / 'site-lisp',
)
install_data(
    'editors/gtksourceview/hosts.lang',
    install_dir: datadir / 'gtksourceview-3.0' / 'language-specs',
)
install_data(
    'editors/gtksourceview/hosts.lang',
    install_dir: datadir / 'gtksourceview-4' / 'language-specs',
)
install_data(
    'editors/gtksourceview/hosts.lang',
    install_dir: datadir / 'gtksourceview-5' / 'language-specs',
)

# VS Code / Cursor extension sources (packaged separately as VSIX)
install_subdir(
    'editors/vscode',
    install_dir: pkgdocdir / 'editors',
    exclude_directories: ['node_modules'],
    exclude_files: ['.gitignore', '.vscodeignore', 'pnpm-lock.yaml'],
)

install_data(
    [
        'LICENSE',
        'README.md',
        'README-zh_CN.md',
    ],
    install_dir: pkgdocdir,
)

man_asciidoc_attrs = [
    asciidoctor,
    '-b', 'manpage',
    '-a', 'project-version=' + meson.project_version(),
    '-a', 'project-year=@0@'.format(project_year),
    '-a', 'project-author=' + project_author,
    '-a', 'project-email=' + project_email,
]

custom_target(
    'edhosts-man',
    input: 'man/edhosts.adoc',
    output: 'edhosts.1',
    command: man_asciidoc_attrs + ['-o', '@OUTPUT@', '@INPUT@'],
    build_by_default: true,
    install: true,
    install_dir: mandir / 'man1',
)

custom_target(
    'hostsdir-man',
    input: 'man/hostsdir.5.adoc',
    output: 'hostsdir.5',
    command: man_asciidoc_attrs + ['-o', '@OUTPUT@', '@INPUT@'],
    build_by_default: true,
    install: true,
    install_dir: mandir / 'man5',
)

man_i18n_langs = []
foreach lang : ['fr', 'it', 'de', 'es_MX', 'zh_CN', 'ja', 'ko', 'ar']
    if fs.is_dir('man' / lang)
        man_i18n_langs += [lang]
    endif
endforeach

foreach lang : man_i18n_langs
    _edhosts_i18n = custom_target(
        'edhosts-' + lang + '-man',
        input: 'man' / lang / 'edhosts.adoc',
        output: 'edhosts-' + lang + '.1',
        command: man_asciidoc_attrs + ['-o', '@OUTPUT@', '@INPUT@'],
        build_by_default: true,
    )
    meson.add_install_script(
        'sh',
        '-c',
        'mkdir -p "${DESTDIR:-}$1" && install -m644 "$2" "${DESTDIR:-}$1/$3.1"',
        '_',
        mandir / lang / 'man1',
        _edhosts_i18n,
        'edhosts',
    )
    _hostsdir_i18n = custom_target(
        'hostsdir-' + lang + '-man',
        input: 'man' / lang / 'hostsdir.5.adoc',
        output: 'hostsdir-' + lang + '.5',
        command: man_asciidoc_attrs + ['-o', '@OUTPUT@', '@INPUT@'],
        build_by_default: true,
    )
    meson.add_install_script(
        'sh',
        '-c',
        'mkdir -p "${DESTDIR:-}$1" && install -m644 "$2" "${DESTDIR:-}$1/$3.5"',
        '_',
        mandir / lang / 'man5',
        _hostsdir_i18n,
        'hostsdir',
    )
endforeach

test(
    'python-unit',
    py,
    args: [
        '-m',
        'unittest',
        'discover',
        '-s',
        (meson.project_source_root() / 'tests'),
        '-p',
        'test_*.py',
    ],
    env: [
        'PYTHONPATH=' + (meson.project_source_root() / 'src'),
        'HOSTSDIR_LOCALEDIR=' + (meson.project_build_root() / 'po'),
    ],
)

run_target(
    'posync',
    command: [
        find_program('zfr'),
        'translate',
        '--sync',
        '-C', meson.project_source_root(),
    ],
)

run_target(
    'look',
    command: [
        find_program('zfr'),
        'build',
        '--look',
        '-C', meson.project_source_root(),
        '-b', meson.project_build_root(),
    ],
)
