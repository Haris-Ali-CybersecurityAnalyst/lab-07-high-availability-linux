#!/usr/bin/env bash
# Record or check SHA-256 digests for every file in an evidence directory.
# Usage: scripts/seal_evidence.sh seal|verify [directory]
set -euo pipefail
action=${1:?usage: seal_evidence.sh seal|verify [directory]}
cd "${2:-evidence}"

case $action in
  seal)
    list=$(mktemp)
    find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 -r sha256sum > "$list"
    mv "$list" SHA256SUMS
    echo "Sealed $(wc -l < SHA256SUMS) files"
    ;;
  verify) sha256sum --check --strict --quiet SHA256SUMS && echo "All digests match" ;;
  *) echo "Unknown action: $action" >&2; exit 2 ;;
esac
