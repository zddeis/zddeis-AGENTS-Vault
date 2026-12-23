#!/usr/bin/env bash
set -euo pipefail
VAULT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$VAULT/scripts/wire.py" "$@"
python3 "$VAULT/scripts/validate.py"
