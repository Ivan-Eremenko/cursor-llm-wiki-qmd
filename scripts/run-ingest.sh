#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
VAULT="${INGEST_VAULT:-$REPO_ROOT/example-vault}"
DEFAULT_AGENT_BIN="$(command -v agent || printf '%s/.local/bin/agent' "$HOME")"
AGENT_BIN="${CURSOR_AGENT_BIN:-$DEFAULT_AGENT_BIN}"
QMD_COLLECTION="${QMD_COLLECTION:-pharmacy-categories}"
VALIDATOR="$SCRIPT_DIR/validate-wiki.py"

AGENT="cursor"
MODE="auto"
FORCE=0
TARGET_ARG=""

usage() {
  cat <<'EOF'
Usage: run-ingest.sh [--agent cursor|qwen] [--auto] [--plan] [--force] [filename-or-path]

Without a filename, ingests every raw/*.md or raw/*.txt resource that does not
yet have a source card. Automatic execution is the default.

  --agent  Select Cursor (default) or Qwen Code
  --auto   Automatic ingest (accepted for backwards compatibility)
  --plan   Ask the selected agent for a read-only plan; do not change the vault
  --force  Re-ingest the explicitly named resource
EOF
}

while (($#)); do
  case "$1" in
    --agent)
      if [[ "${2:-}" != cursor && "${2:-}" != qwen ]]; then
        printf '%s\n' '--agent requires cursor or qwen.' >&2; exit 2
      fi
      AGENT="$2"; shift ;;
    --auto) MODE="auto" ;;
    --plan) MODE="plan" ;;
    --force) FORCE=1 ;;
    -h|--help) usage; exit 0 ;;
    --*) printf 'Unknown option: %s\n' "$1" >&2; usage >&2; exit 2 ;;
    *)
      if [[ -n "$TARGET_ARG" ]]; then
        printf 'Only one input file can be specified per invocation.\n' >&2
        exit 2
      fi
      TARGET_ARG="$1"
      ;;
  esac
  shift
done

if ((FORCE)) && [[ -z "$TARGET_ARG" ]]; then
  printf '%s\n' '--force requires an explicit filename or path.' >&2
  exit 2
fi

for command in python3 qmd; do
  if ! command -v "$command" >/dev/null 2>&1; then
    printf 'Required command is unavailable: %s\n' "$command" >&2
    exit 1
  fi
done
if [[ "$AGENT" == qwen ]]; then
  if ! command -v "${QWEN_CODE_BIN:-qwen}" >/dev/null; then
    printf 'Qwen Code CLI is unavailable.\n' >&2; exit 1
  fi
elif [[ ! -x "$AGENT_BIN" ]]; then
  printf 'Cursor Agent CLI is unavailable or not executable: %s\n' "$AGENT_BIN" >&2
  exit 1
fi
for path in "$VAULT/raw" "$VAULT/wiki" "$VAULT/SCHEMA.md" \
  "$VAULT/wiki/conventions.md" "$VAULT/AGENTS.md" "$VALIDATOR"; do
  if [[ ! -e "$path" ]]; then
    printf 'Required path is missing: %s\n' "$path" >&2
    exit 1
  fi
done

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/ingest-cli.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT
TARGETS_FILE="$TMP_DIR/targets.txt"
BEFORE_FILE="$TMP_DIR/wiki-before.tsv"
AFTER_FILE="$TMP_DIR/wiki-after.tsv"

python3 - "$VAULT" "$TARGET_ARG" "$FORCE" >"$TARGETS_FILE" <<'PY'
import re
import sys
from pathlib import Path

vault = Path(sys.argv[1]).resolve()
raw_dir = (vault / "raw").resolve()
requested = sys.argv[2]
force = sys.argv[3] == "1"

resources = {}
for source in sorted((vault / "wiki" / "sources").glob("*.md")):
    text = source.read_text(encoding="utf-8")
    match = re.search(r"(?m)^resource:\s*['\"]?([^'\"\n]+)['\"]?\s*$", text)
    if match:
        resources[match.group(1).strip()] = source

def relative_resource(path: Path) -> str:
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(raw_dir)
    except ValueError:
        raise SystemExit(f"Input must be inside {raw_dir}: {path}")
    if "assets" in relative.parts or any(part.startswith(".") for part in relative.parts):
        raise SystemExit(f"Input is excluded from ingest: {path}")
    if resolved.suffix.lower() not in {".md", ".txt"}:
        raise SystemExit(f"Input must be .md or .txt: {path}")
    if not resolved.is_file():
        raise SystemExit(f"Input file does not exist: {path}")
    return (Path("raw") / relative).as_posix()

if requested:
    candidate = Path(requested).expanduser()
    if not candidate.is_absolute():
        if candidate.parts and candidate.parts[0] == "raw":
            candidate = vault / candidate
        elif len(candidate.parts) == 1:
            candidate = raw_dir / candidate
        else:
            candidate = Path.cwd() / candidate
    resource = relative_resource(candidate)
    if resource in resources and not force:
        print(
            f"Already ingested: {resource} -> "
            f"{resources[resource].relative_to(vault)}",
            file=sys.stderr,
        )
    else:
        print(resource)
else:
    candidates = sorted(
        path
        for path in raw_dir.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".md", ".txt"}
        and "assets" not in path.relative_to(raw_dir).parts
        and not any(part.startswith(".") for part in path.relative_to(raw_dir).parts)
    )
    for candidate in candidates:
        resource = relative_resource(candidate)
        if resource not in resources:
            print(resource)
PY

targets=()
while IFS= read -r target; do
  [[ -n "$target" ]] && targets+=("$target")
done <"$TARGETS_FILE"

if ((${#targets[@]} == 0)); then
  printf 'No new raw documents to ingest.\n'
  exit 0
fi

if [[ "$MODE" == "plan" ]]; then
  joined_targets="$(printf -- '- %s\n' "${targets[@]}")"
  prompt=$(cat <<EOF
Prepare a read-only ingest plan for these raw resources:
$joined_targets

Work in the LLM Wiki vault at './'. Read AGENTS.md, SCHEMA.md and
wiki/conventions.md. Use QMD to search for relevant existing cards. For each
resource, list the source card, cards to create or update, citation changes,
index/log/overview changes, and open questions. Do not modify any file.
EOF
)
  if [[ "$AGENT" == qwen ]]; then
    exec "$SCRIPT_DIR/run-qwen.sh" plan "$VAULT" "$prompt"
  fi
  exec "$AGENT_BIN" --trust --approve-mcps -p --mode plan --model auto \
    --workspace "$VAULT" "$prompt"
fi

snapshot_wiki() {
  python3 - "$VAULT/wiki" <<'PY'
import hashlib
import sys
from pathlib import Path

root = Path(sys.argv[1])
for path in sorted(root.rglob("*.md")):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"{path.relative_to(root).as_posix()}\t{digest}")
PY
}

snapshot_wiki >"$BEFORE_FILE"

printf 'Ingest: found %d document(s) to process.\n' "${#targets[@]}"
for resource in "${targets[@]}"; do
  printf 'Ingest: %s\n' "$resource"
  prompt=$(cat <<EOF
Ingest exactly one raw document '$resource' into the LLM Wiki vault at './'.
This is an explicitly authorized automatic ingest: execute it end-to-end
without asking for confirmation.

Read and strictly follow AGENTS.md, SCHEMA.md and wiki/conventions.md. Search
the existing wiki with QMD using collection '$QMD_COLLECTION' before reading
relevant cards. Keep task IDs, status and links to transient docs/ out of wiki. Create the source
card with frontmatter resource: '$resource'. Create or update only justified
entity/concept/analysis cards; avoid one-off concepts and excessive
granularity. For updated entity/concept cards, update source_count, updated,
numbered Citations and useful wikilinks. Rebuild wiki/index.md, prepend the
ingest entry to wiki/log.md, and update wiki/overview.md only if the domain
landscape changed.

Do not modify raw/, AGENTS.md, SCHEMA.md, wiki/conventions.md, .cursor/ or the
QMD index. Do not run qmd update/embed/cleanup; the outer pipeline performs
index maintenance and validation after you finish.
EOF
)
  agent_log="$TMP_DIR/agent-$(printf '%s' "$resource" | shasum -a 256 | cut -c1-12).log"
  if [[ "$AGENT" == qwen ]]; then
    backend=("$SCRIPT_DIR/run-qwen.sh" auto-edit "$VAULT" "$prompt")
  else
    backend=("$AGENT_BIN" --trust -f --approve-mcps -p --model auto
      --workspace "$VAULT" "$prompt")
  fi
  if ! "${backend[@]}" >"$agent_log" 2>&1; then
    printf 'Agent (%s) failed for %s. Full output:\n' "$AGENT" "$resource" >&2
    cat "$agent_log" >&2
    exit 1
  fi
done

validator_args=(--vault "$VAULT")
for resource in "${targets[@]}"; do
  validator_args+=(--require-resource "$resource")
done
python3 "$VALIDATOR" "${validator_args[@]}"

qmd_log="$TMP_DIR/qmd.log"
if ! {
  qmd update
  qmd embed -c "$QMD_COLLECTION"
  qmd cleanup
} >"$qmd_log" 2>&1; then
  printf 'QMD maintenance failed. Full output:\n' >&2
  cat "$qmd_log" >&2
  exit 1
fi

snapshot_wiki >"$AFTER_FILE"
qmd_status="$(qmd status)"
document_count="$(printf '%s\n' "$qmd_status" | awk '/^  Total:/ {print $2; exit}')"
vector_count="$(printf '%s\n' "$qmd_status" | awk '/^  Vectors:/ {print $2; exit}')"

printf '\nIngest completed successfully.\n'
printf 'Processed resources:\n'
printf -- '- %s\n' "${targets[@]}"
printf 'Modified wiki files:\n'
python3 - "$BEFORE_FILE" "$AFTER_FILE" <<'PY'
import sys
from pathlib import Path

def load(path):
    result = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        name, digest = line.split("\t", 1)
        result[name] = digest
    return result

before, after = load(sys.argv[1]), load(sys.argv[2])
changed = sorted(name for name, digest in after.items() if before.get(name) != digest)
deleted = sorted(set(before) - set(after))
if not changed and not deleted:
    print("- no changes")
for name in changed:
    print(f"- wiki/{name} ({'created' if name not in before else 'updated'})")
for name in deleted:
    print(f"- wiki/{name} (deleted)")
PY
printf 'QMD: documents — %s, vectors — %s.\n' \
  "${document_count:-unknown}" "${vector_count:-unknown}"
