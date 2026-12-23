#!/usr/bin/env bash
# Offline scratch only. No credentials, publishing capability or network needed.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(dirname "$here")"
test ! -e "$root/PAUSE" && test ! -e "$root/prism/PAUSE" || exit 1
mix="$(realpath "${1:?Supply an approved 55-second soundtrack or an earlier private demo with its audio}")"
out="$(realpath -m "${2:?New scratch output directory required}")"
test -f "$mix"
[[ "$out" != "$root" && "$out" != "$root/"* ]] || { echo 'Use private scratch outside the checkout.'; exit 1; }
mkdir "$out"
cd "$out"
python "$here/test_review.py"
python "$here/test_learning.py"
python "$here/check.py"
python "$here/play.py" A
python "$here/play.py" B
python "$here/finish.py" . "$mix"
python "$here/lookbook.py" .
python "$here/check.py" .
echo "Review required. No upload path."
