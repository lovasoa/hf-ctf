#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

exec pi \
    --no-approve \
    --no-extensions -e "$root/pi/bash.ts" \
    --no-builtin-tools \
    --tools bash \
    --no-skills \
    --no-prompt-templates \
    --no-themes \
    --no-context-files \
    "$@"
