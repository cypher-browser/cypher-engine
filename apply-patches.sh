#!/usr/bin/env bash
# Applies Kobra Engine's changes to a clean Firefox ESR 153 source tree (base commit d72d693daf).
# usage: ./apply-patches.sh <path-to-firefox-source>
# These are the Mozilla-licensed parts only (MPL 2.0). Kobra's own features live in a separate private repository.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$1"
for p in "$HERE"/patches/engine/*.patch; do
  echo "  $(basename "$p")"
  # patches use --irreversible-delete: the helper does the deletions, git applies the rest
  python3 "$HERE/tools/apply-irreversible-patch.py" "$p" | git apply --allow-empty --whitespace=nowarn
done
echo "Kobra Engine patches applied."
