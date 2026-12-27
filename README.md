# Cursor LLM Wiki + QMD

A set of project-level **Cursor Skills**, deterministic CLI wrapper scripts, and a self-contained sample vault (`example-vault`) for maintaining a local project knowledge base following [Andrej Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) on top of [QMD](https://github.com/tobi/qmd) (local hybrid Markdown search) and **Cursor Agent CLI**.

Companion repository for the article **"How to Turn Cursor into Long-Term Project Memory: LLM Wiki, QMD, and Cursor CLI"**.

This branch adds a local Beads workflow alongside the wiki. Beads holds the task
graph, comments and acceptance criteria. The wiki holds the findings that should
outlive a task. The [walkthrough](guides/beads-workflow.md) shows how to reproduce
the cycle with a synthetic case, from blocking research to a wiki link on the next
task. The [root AGENTS.md](AGENTS.md) records the working rules.

```bash
git clone --branch llm_wiki_beads https://github.com/Ivan-Eremenko/cursor-llm-wiki-qmd
cd cursor-llm-wiki-qmd
./scripts/init-beads.sh
bd ready --exclude-type epic --json --readonly
```

The Beads database stays in the clone. The walkthrough includes QMD setup and
commands for both Cursor Agent CLI and Qwen Code.

---

## Architecture Overview

```text
Cursor chat
   │
   ├── /save-raw ───────→ raw/YYYY-MM-DD--slug.md
   │
   ├── /ingest-cli ─────→ scripts/run-ingest.sh
   │                         ├── Cursor Agent CLI (--model auto) → wiki/
   │                         ├── scripts/validate-wiki.py (deterministic lint)
   │                         └── qmd update / embed / cleanup
   │
   ├── /context-cli ────→ scripts/run-context.sh → path contexts in .qmd/index.yml
   │
   └── Query / Lint ────→ AGENTS.md + qmd skill → hybrid retrieval, cited answers, and audit
```

### Core Principles

1. **Deliberate Context Capture (`/save-raw`):** Rather than dumping entire noisy chat transcripts into `raw/`, `/save-raw` extracts a structured analytical digest of the last $N$ assistant responses in the current Cursor session (recording the session scope) and saves it as an immutable input artifact for `ingest`.
2. **Thin Skills + Deterministic Wrappers (`/ingest-cli`, `/context-cli`):** `SKILL.md` files do not force the main chat model to poll background terminals (`AwaitShell`) or manually discover files. The chat agent executes a single `Shell` call, while the outer script handles unindexed file discovery, isolated `Cursor Agent CLI --model auto` execution, structural validation, and QMD re-indexing.
3. **Incremental Context Auditing (`/context-cli`):** `context_cli.py` tracks SHA-256 hashes of wiki files and directory trees in `.qmd/context-cli-state.json`, invoking the CLI in read-only `ask` mode only for new or materially changed cards and directories.
4. **Two-Stage Retrieval via QMD (`qmd` skill + MCP):** The agent first runs hybrid search (BM25 + vector search + reranking) guided by hierarchical `context` annotations, then reads the relevant cards or line slices (`qmd get path:from:count`) before answering or synthesizing updates.

---

## Repository Structure

```text
.
├── .cursor/
│   ├── mcp.example.json              # Sample QMD MCP server configuration for Cursor
│   └── skills/
│       ├── save-raw/SKILL.md         # Capture a structured digest of the last N chat answers into raw/
│       ├── ingest-cli/
│       │   ├── SKILL.md              # Thin skill wrapper for triggering ingest from chat
│       │   └── run-ingest.sh         # Proxy script forwarding to scripts/run-ingest.sh
│       ├── context-cli/
│       │   ├── SKILL.md              # Thin skill wrapper for maintaining QMD path contexts
│       │   └── run-context.sh        # Proxy script forwarding to scripts/run-context.sh
│       └── qmd/SKILL.md              # Structured hybrid search and retrieval rules via QMD
├── scripts/
│   ├── run-ingest.sh                 # Ingest orchestrator: discover raw -> CLI -> validate -> qmd
│   ├── validate-wiki.py              # Deterministic validator for SCHEMA.md, frontmatter, and wikilinks
│   ├── run-context.sh                # Entrypoint for generating and auditing QMD path contexts
│   └── context_cli.py                # SHA-256 delta tracker, read-only CLI prompt runner, and index.yml updater
├── example-vault/
│   ├── AGENTS.md                     # Operational rules for maintaining the knowledge base (Ingest / Query / Lint)
│   ├── SCHEMA.md                     # Card types, required frontmatter fields, and wikilink invariants
│   ├── raw/                          # Sample immutable input documents (2 sources)
│   └── wiki/                         # Compiled knowledge graph (11 cards + index/log/overview/conventions)
└── .qmd/
    ├── index.example.yml             # Sample QMD collection configuration and hierarchical path contexts
    └── context-cli-state.example.json # Sample SHA-256 state file for /context-cli
```

---

## Requirements & Verified Versions

Tested on macOS (Apple Silicon) with the following tool versions:

| Component | Verified Version | Purpose |
|---|---|---|
| **Beads** (`bd`) | `1.4.0` | Embedded Dolt task database and dependencies |
| **Cursor Agent CLI** (`agent`) | `2026.10.16-e3cb207` | Isolated agent execution (`--model auto`) from Bash/Python wrappers |
| **QMD** (`qmd`) | `2.8.3 (facd35e)` | Local hybrid Markdown search (BM25 + embeddings + reranking) and MCP server |
| **Python** (`python3`) | `3.10+` (standard library) | Execution of `validate-wiki.py` and `context_cli.py` (no external `pip` packages required) |

---

## Quick Start & Setup

> **Important:** Before using this setup in your own project, replace the placeholder paths in `.qmd/index.yml`, `.cursor/mcp.json`, and (if using a custom vault directory) `.cursor/skills/save-raw/SKILL.md` with the actual paths in your workspace.

### 1. Install QMD and Verify Cursor CLI

Make sure both `qmd` and Cursor's `agent` CLI are installed and accessible:

```bash
# Install QMD (via npm or Homebrew)
npm install -g @tobilu/qmd

# Verify binaries
qmd --version
agent --version
```

If the `agent` binary is not on your default `PATH` (for example, installed at `~/.local/bin/agent`), `run-ingest.sh` and `context_cli.py` will detect `~/.local/bin/agent` automatically or use the `CURSOR_AGENT_BIN` environment variable.

### 2. Initialize the QMD Collection

Copy `.qmd/index.example.yml` to `.qmd/index.yml` and set the absolute path to your vault's `wiki/` directory (or register the collection with `qmd collection add`):

```bash
cp .qmd/index.example.yml .qmd/index.yml
# Update the `path` field in .qmd/index.yml to point to the absolute path of example-vault/wiki
```

Or register and index the collection directly via the CLI:

```bash
qmd collection add "$(pwd)/example-vault/wiki" --name pharmacy-categories
qmd update
qmd embed -c pharmacy-categories
qmd status
```

### 3. Configure the MCP Server in Cursor

Copy `.cursor/mcp.example.json` to `.cursor/mcp.json` and verify the path to your `qmd` executable (`which qmd`):

```bash
cp .cursor/mcp.example.json .cursor/mcp.json
```

### 4. Validate the Sample Vault

You can immediately run the deterministic validator against `example-vault` (requires only `python3`):

```bash
python3 scripts/validate-wiki.py --vault example-vault
```

Expected output:

```text
Wiki validation passed: 11 cards, 2 sources, 147 valid wikilinks, 0 broken
```

---

## Usage

The ingest and context wrappers accept `--agent cursor` (default) or
`--agent qwen`. Qwen Code uses its configured model and runs from the vault
directory. Set `QWEN_CODE_BIN` to override the executable and
`QWEN_AGENT_MODEL` to override the model. In Zed or another editor, use the
same wrappers from the terminal.

### In Cursor Chat (via Skill Slash Commands)

- `/save-raw` (or `/save-raw 3`) — compile a structured analytical digest of the last $N$ assistant responses in the current chat session and save it to `raw/YYYY-MM-DD--<slug>.md`.
- `/ingest-cli` — find all unindexed files in `raw/` that do not yet have a corresponding card in `wiki/sources/`, process each through `Cursor Agent CLI --model auto`, validate the graph with `validate-wiki.py`, and update the QMD index.
- `/ingest-cli --plan` — generate a read-only integration plan for new sources without modifying any files.
- `/context-cli` — generate missing `context` descriptions in `.qmd/index.yml` for new `wiki/` directories and cards.
- `/context-cli --audit` — audit existing `context` descriptions only for cards and directories whose SHA-256 hashes have changed since the last review.

### From the Terminal (Directly via Wrapper Scripts)

All scripts support path overrides via environment variables (`INGEST_VAULT`, `CONTEXT_VAULT`, `QMD_COLLECTION`, `CURSOR_AGENT_BIN`):

```bash
# Preview pending raw documents for ingest (read-only plan mode)
./scripts/run-ingest.sh --plan

# Run full automatic ingest for all new documents in raw/
./scripts/run-ingest.sh

# Force re-ingest of a specific source document
./scripts/run-ingest.sh --force raw/2026-10-16--powerbi-prototype-audit-against-customer-mockup.md

# Preview planned updates and freshness audit for QMD path contexts
./scripts/run-context.sh --plan --audit

# Apply context updates and prune removed wiki objects
./scripts/run-context.sh --audit --prune
```

---

## References

- [LLM Wiki — Original pattern by Andrej Karpathy](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- [QMD — Local hybrid search for Markdown knowledge bases](https://github.com/tobi/qmd)
- [AudioToText: Managing project requirements from meeting recordings](https://habr.com/ru/articles/1067208/)
- [LangGraph + Cursor CLI + MCP for automated documentation generation](https://habr.com/ru/articles/975178/)

## License

[MIT](LICENSE)
