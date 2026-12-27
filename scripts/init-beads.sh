#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
vault="$root/example-vault"
target="example-vault/.beads"
redirect="$root/.beads/redirect"

command -v bd >/dev/null || { printf 'Install Beads (bd) first.\n' >&2; exit 1; }
command -v python3 >/dev/null || { printf 'Install Python 3 first.\n' >&2; exit 1; }

if [[ -L "$root/.beads" || -L "$vault/.beads" || -L "$redirect" ||
      -e "$root/.beads/metadata.json" ||
      -e "$root/.beads/embeddeddolt" || -e "$root/.beads/dolt" ]]; then
  printf 'Existing Beads setup at the repository root or linked directory. Inspect it with bd where.\n' >&2
  exit 1
fi
if [[ -e "$redirect" && "$(cat "$redirect")" != "$target" ]]; then
  printf 'Existing Beads redirect differs from %s.\n' "$target" >&2
  exit 1
fi
if [[ -e "$vault/.beads/redirect" ]]; then
  printf 'The example vault already redirects to another database.\n' >&2
  exit 1
fi

if [[ ! -e "$vault/.beads" ]]; then
  (cd "$vault" && bd init --stealth --skip-agents --skip-hooks --non-interactive --prefix wiki)
fi
python3 - "$vault/.beads/metadata.json" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
if not path.is_file() or json.loads(path.read_text()).get("dolt_mode") != "embedded":
    sys.exit(f"Expected an initialized embedded Dolt database in {path.parent}")
PY
(cd "$vault" && bd config set dolt.local-only true)

mkdir -p "$root/.beads"
if [[ ! -e "$redirect" ]]; then
  (set -o noclobber; printf '%s\n' "$target" > "$redirect")
fi
(cd "$root" && bd where --readonly)
