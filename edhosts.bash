# bash completion for edhosts (installed as …/completions/edhosts)

_edhosts_hostsdir() {
    local d
    if [[ -n ${EDHOSTS_DIR-} ]]; then
        printf '%s' "$EDHOSTS_DIR"
        return
    fi
    # Developer checkout: package root with example/ + hosts.local
    d=$PWD
    while [[ -n $d && $d != / ]]; do
        if [[ -f $d/meson.build && -d $d/example && -f $d/hosts.local ]]; then
            printf '%s' "$d"
            return
        fi
        if [[ -f $d/meson.build && -d $d/etc/hosts.d ]]; then
            printf '%s' "$d/etc/hosts.d"
            return
        fi
        d=${d%/*}
    done
    printf '%s' /etc/hosts.d
}

# Group names: path of *.H without suffix, plus directory prefixes with /
_edhosts_groups() {
    local root=$1 cur=$2
    (
        cd "$root" || exit 0
        shopt -s globstar nullglob
        local f g
        for f in **/*.{H,h}; do
            [[ -f $f ]] || continue
            g=${f%.H}; g=${g%.h}
            printf '%s\n' "$g" "$g/"
        done
        for f in */; do
            printf '%s\n' "${f%/}" "$f"
        done
    ) 2>/dev/null | awk -v cur="$cur" '
        index($0, cur) == 1 { print $0 }
    ' | sort -u
}

_edhosts_addrs_names() {
    local root=$1
    (
        cd "$root" || exit 0
        shopt -s globstar nullglob
        local f line
        for f in **/*.{H,h,com,net,org,cn}; do
            [[ -f $f ]] || continue
            while IFS= read -r line || [[ -n $line ]]; do
                [[ $line =~ ^[[:space:]]*(#|$) ]] && continue
                # shellcheck disable=SC2086
                set -- $line
                printf '%s\n' "$1"
                shift || true
                printf '%s\n' "$@"
            done <"$f"
        done
    ) 2>/dev/null | sort -u
}

_edhosts() {
    local cur prev words cword
    if declare -F _init_completion >/dev/null 2>&1; then
        _init_completion || return
    else
        COMPREPLY=()
        cur=${COMP_WORDS[COMP_CWORD]}
        prev=${COMP_WORDS[COMP_CWORD-1]}
    fi

    local root opts
    root=$(_edhosts_hostsdir)
    opts='-e --editor -a --add -u --update -d --delete -l --list -b --build -g --group -i --interactive -f --force -q --quiet -v --verbose -h --help --version -addrs -names'

    case $prev in
        -g|--group)
            COMPREPLY=($(compgen -W "$(_edhosts_groups "$root" "$cur")" -- "$cur"))
            [[ ${COMPREPLY-} == */ ]] && compopt -o nospace 2>/dev/null
            return
            ;;
        -addrs)
            COMPREPLY=($(compgen -W "$(_edhosts_addrs_names "$root" | awk '/^[0-9a-fA-F.:]+$/')" -- "$cur"))
            return
            ;;
        -names)
            COMPREPLY=($(compgen -W "$(_edhosts_addrs_names "$root" | awk '!/^[0-9a-fA-F.:]+$/')" -- "$cur"))
            return
            ;;
    esac

    if [[ $cur == -* ]]; then
        COMPREPLY=($(compgen -W "$opts" -- "$cur"))
        return
    fi

    # GROUP/ prefix or entry tokens
    if [[ $cur == */* ]]; then
        local gprefix=${cur%/*}/
        local rest=${cur##*/}
        local groups addrs
        groups=$(_edhosts_groups "$root" "${cur%/*}")
        COMPREPLY=($(compgen -W "$groups" -- "$cur"))
        addrs=$(_edhosts_addrs_names "$root")
        local a suggestions=
        while IFS= read -r a; do
            [[ -n $a ]] || continue
            suggestions+="${gprefix}${a} "
            suggestions+="${gprefix}${a}= "
        done <<<"$addrs"
        COMPREPLY+=($(compgen -W "$suggestions * *= " -- "$cur"))
        [[ ${COMPREPLY-} == *= ]] && compopt -o nospace 2>/dev/null
        return
    fi

    local cand
    cand=$(_edhosts_groups "$root" "$cur")
    cand+=$'\n'
    cand+=$(_edhosts_addrs_names "$root")
    COMPREPLY=($(compgen -W "$cand $opts" -- "$cur"))
    # Prefer offering GROUP/ continuation
    local i
    for i in "${!COMPREPLY[@]}"; do
        if [[ ${COMPREPLY[i]} != */ && -d $root/${COMPREPLY[i]} ]]; then
            COMPREPLY[i]=${COMPREPLY[i]}/
        fi
    done
    [[ ${COMPREPLY-} == */ ]] && compopt -o nospace 2>/dev/null
}

complete -F _edhosts edhosts
