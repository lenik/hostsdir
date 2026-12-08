" hostsdir — detect hosts fragment files
au BufNewFile,BufRead *.H,*.hosts,hosts.local setfiletype hosts
au BufNewFile,BufRead */etc/hosts setfiletype hosts
" modeline fallback already handled by Vim for "filetype=hosts"
