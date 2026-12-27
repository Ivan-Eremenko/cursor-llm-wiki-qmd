---
name: ingest-cli
description: Automatically ingest documents from raw/ into the LLM Wiki via a deterministic wrapper script and the selected agent CLI. Use when invoked via /ingest-cli, including --plan, --force, and an explicit file path.
---

# Ingest via Cursor or Qwen Code CLI

This skill is a thin orchestration wrapper. Do not inspect `raw/`, `wiki/`,
terminals, or MCP tools manually: target discovery, nested CLI agent invocation,
wiki structural validation, QMD re-indexing, and final reporting are all handled
inside `run-ingest.sh`.

## Invocation Modes

Pass `--agent qwen` to select Qwen Code. The default is `--agent cursor`.

- `/ingest-cli` — automatically ingest all new raw documents.
- `/ingest-cli --auto` — same as above; flag retained for compatibility.
- `/ingest-cli <filename-or-path>` — automatically ingest a single raw document.
- `/ingest-cli --force <filename-or-path>` — re-ingest a document that already
  has a registered source card.
- `/ingest-cli --plan [filename-or-path]` — generate a read-only ingest plan
  without modifying any files.

Automatic execution is the default mode. No confirmation prompt is required.

## Single Action for the Chat Agent

Immediately execute exactly one `Shell` tool call from the repository root:

```bash
./scripts/run-ingest.sh <user-arguments>
```

Required `Shell` tool parameters:

- `block_until_ms`: `1800000`
- `required_permissions`: `["all"]`

Do not run preliminary `Glob`, `Grep`, `Read` on `raw/`, or environment checks.
Do not run separate `qmd` commands, MCP queries, validators, or terminal file
reads after the script finishes. The wrapper script performs the entire pipeline
in a single process.

Once the command completes, concisely relay the script's printed report to the
user. If `Shell` moves the command to the background, wait on that process using
the standard shell wait tool (`AwaitShell`) without reading terminal log files.
