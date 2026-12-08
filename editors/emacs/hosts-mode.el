;;; hosts-mode.el --- Major mode for hosts(5) / hostsdir fragments -*- lexical-binding: t; -*-

;; Copyright (C) 2026 Lenik
;; Author: Lenik <hostsdir@bodz.net>
;; Version: 0.2.0
;; Keywords: languages, hosts
;; Package-Requires: ((emacs "26.1"))

;;; Commentary:
;; Syntax highlighting for hostsdir fragments (*.H, hosts.local, /etc/hosts).

;;; Code:

(defvar hosts-mode-syntax-table
  (let ((st (make-syntax-table)))
    (modify-syntax-entry ?\# "<" st)
    (modify-syntax-entry ?\n ">" st)
    st)
  "Syntax table for `hosts-mode'.")

(defconst hosts-mode-font-lock-keywords
  `(
    ("\\(?:^\\|\\s-\\)\\(\\([0-9]\\{1,3\\}\\.\\)\\{3\\}[0-9]\\{1,3\\}\\)" 1 font-lock-constant-face)
    ("\\(?:^\\|\\s-\\)\\(\\([0-9a-fA-F]\\{1,4\\}:\\)\\{2,7\\}[0-9a-fA-F:.]+\\|::\\)" 1 font-lock-constant-face)
    ("\\(?:^\\|\\s-\\)\\([A-Za-z0-9][-A-Za-z0-9.]*[A-Za-z0-9]\\|[A-Za-z0-9]\\)" 1 font-lock-variable-name-face)
    )
  "Font-lock keywords for `hosts-mode'.")

;;;###autoload
(define-derived-mode hosts-mode prog-mode "Hosts"
  "Major mode for editing hostsdir / hosts(5) fragment files."
  :syntax-table hosts-mode-syntax-table
  (setq-local comment-start "# ")
  (setq-local comment-start-skip "#+\\s-*")
  (setq-local font-lock-defaults '(hosts-mode-font-lock-keywords)))

;;;###autoload
(add-to-list 'auto-mode-alist '("\\.H\\'" . hosts-mode))
;;;###autoload
(add-to-list 'auto-mode-alist '("\\.hosts\\'" . hosts-mode))
;;;###autoload
(add-to-list 'auto-mode-alist '("/hosts\\.local\\'" . hosts-mode))
;;;###autoload
(add-to-list 'auto-mode-alist '("/etc/hosts\\'" . hosts-mode))

(provide 'hosts-mode)
;;; hosts-mode.el ends here
