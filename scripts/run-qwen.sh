#!/usr/bin/env bash
set -euo pipefail

mode="$1"
vault="$2"
prompt="$3"
binary="${QWEN_CODE_BIN:-qwen}"
if ! command -v "$binary" >/dev/null; then
  printf 'Qwen Code CLI is unavailable: %s\n' "$binary" >&2
  exit 1
fi

# Use Qwen's configured model unless the operator supplies an explicit override.
args=(--approval-mode "$mode" --output-format text)
if [[ -n "${QWEN_AGENT_MODEL:-}" ]]; then
  args+=(--model "$QWEN_AGENT_MODEL")
fi

cd "$vault"
exec "$binary" "${args[@]}" -- "$prompt" </dev/null
