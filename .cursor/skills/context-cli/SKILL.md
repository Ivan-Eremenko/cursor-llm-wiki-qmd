---
name: context-cli
description: Populate and audit human-written QMD path contexts for the LLM Wiki via a deterministic wrapper and the selected agent CLI. Use when invoked via /context-cli, including --audit, --plan, and --prune.
disable-model-invocation: true
---

# QMD Context via Cursor or Qwen Code CLI

This skill is a thin orchestration wrapper. Do not inspect `wiki/`, `.qmd/`,
terminals, or MCP tools manually: discovering missing or stale path contexts,
invoking the nested CLI agent, writing contexts via QMD, updating the SHA-256
state file, and verifying coverage are all implemented in `run-context.sh`.

## Invocation Modes

Pass `--agent qwen` to select Qwen Code. The default is `--agent cursor`.

- `/context-cli` — add only missing explicit path contexts.
- `/context-cli --audit` — add missing path contexts and audit existing ones
  whose underlying files or directory contents changed.
- `/context-cli --plan` — preview missing context additions without modifying
  files.
- `/context-cli --plan --audit` — preview a full freshness audit without
  modifying files.
- `/context-cli --audit --prune` — additionally remove orphan path contexts for
  wiki objects that no longer exist on disk.

`--prune` is only valid together with `--audit`. Automatic execution is the
default mode; no confirmation prompt is required.

## Single Action for the Chat Agent

Immediately execute exactly one `Shell` tool call from the repository root:

```bash
./scripts/run-context.sh <user-arguments>
```

Required `Shell` tool parameters:

- `block_until_ms`: `1800000`
- `required_permissions`: `["all"]`

Do not run preliminary `Glob`, `Grep`, wiki reads, or separate `qmd` commands.
Do not run additional validation or re-indexing after the wrapper completes:
path contexts do not alter document bodies, so `qmd update` and `qmd embed` are
not needed.

Once the command completes, concisely relay the script's printed summary to the
user. If `Shell` moves the command to the background, wait on that process using
the standard shell wait tool (`AwaitShell`) without reading terminal log files.
