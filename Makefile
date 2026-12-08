SHELL = /bin/bash

a.out:
	rm -f $@; \
        shopt -s globstar nullglob; \
	for f in **/*.{h,com,net,org,cn}; do \
	    echo "# source: $$f" >>$@; \
	    cat $$f | sed 's/^/    /' >>$@; \
	    echo >>$@; \
	done; \
	chmod -w $@

.PHONY: a.out

