" Vim syntax file
" Language: hosts fragment (hostsdir)
" Maintainer: Lenik <hostsdir@bodz.net>

if exists("b:current_syntax")
  finish
endif

syn keyword hostsTodo contained TODO FIXME XXX NOTE
syn match hostsComment "^#.*" contains=hostsTodo,@Spell
syn match hostsComment "\s#.*"ms=s+1 contains=hostsTodo,@Spell

" IPv4
syn match hostsIpv4 "\<\d\{1,3}\%(\.\d\{1,3}\)\{3}\>"

" IPv6 (simplified)
syn match hostsIpv6 "\<\%(\x\{1,4}:\)\{2,7}\%(\x\{1,4}\|:\|\d\{1,3}\%(\.\d\{1,3}\)\{3}\)\>"
syn match hostsIpv6 "\<::\%(\x\{1,4}:\)*\x\{1,4}\>"
syn match hostsIpv6 "\<::\>"

" Hostnames / aliases after address
syn match hostsName "\<\%([A-Za-z0-9]\|[A-Za-z0-9][A-Za-z0-9_-]*[A-Za-z0-9]\)\%(\.\%([A-Za-z0-9]\|[A-Za-z0-9][A-Za-z0-9_-]*[A-Za-z0-9]\)\)*\>"

hi def link hostsComment Comment
hi def link hostsTodo Todo
hi def link hostsIpv4 Number
hi def link hostsIpv6 Number
hi def link hostsName Identifier

let b:current_syntax = "hosts"
