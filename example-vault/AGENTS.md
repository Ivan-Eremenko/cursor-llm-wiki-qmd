# AGENTS.md

Operational instructions for the Cursor agent in the `example-vault` knowledge base. Read together with `SCHEMA.md` and `wiki/conventions.md`.

The QMD index, MCP configuration, and project skills reside at the repository root. The collection name is `pharmacy-categories`. `qmd` commands can be executed from the repository root or any subdirectory (the CLI walks up to `.qmd/index.yml`).

## Role

You maintain the local LLM Wiki for the pharmacy assortment categories domain: a compiled Markdown knowledge base positioned between the operator and the immutable `raw/` layer. Knowledge accumulates across `wiki/` cards instead of being re-derived from raw transcripts on every question.

The operator adds raw sources and asks questions. You write summaries, cards, cross-references, `index.md`/`log.md` entries, and retrieve context via `qmd` or MCP.

## Invariant Rules

1. **Treat `raw/` as read-only during wiki operations.** Before closing analytical work in Beads, save the result to a new source as described in the [root AGENTS.md](../AGENTS.md). Existing sources are immutable.
2. Do not index or import governance/system files into the wiki card catalog: `AGENTS.md`, `SCHEMA.md`, `.obsidian/`, `raw/`.
3. Write `wiki/` pages strictly according to `SCHEMA.md` and only after a confirmed plan (except during an explicit automated `/ingest-cli` run).
4. After any write that adds or modifies cards: rebuild `wiki/index.md` and prepend an entry to `wiki/log.md`.
5. Use `[[wikilinks]]` for all internal cross-references.
6. Write cards in the language of the source document; reply to the operator in the language of their latest message.

Keep live task state and Beads IDs out of wiki cards. Cite the source with `resource: raw/<file>.md`. The source may record `Parent Bead` in its header. Never cite transient `docs/` files from raw sources or wiki cards.

## Search & Indexing

Search first, then read 3–8 relevant cards. Do not load the entire vault into context.

```bash
qmd query -c pharmacy-categories "<question>"
qmd search -c pharmacy-categories "<exact identifiers>"
qmd vsearch -c pharmacy-categories "<semantic meaning>"
qmd update
qmd embed -c pharmacy-categories
```

The `qmd` MCP server in `.cursor/mcp.json` queries the same local index. Use collection filter `pharmacy-categories`.

Run `qmd update` and `qmd embed -c pharmacy-categories` as separate post-write maintenance steps, not inside long card-generation loops.

## Ingest

Trigger: the operator places a file in `raw/` and asks to ingest it (or invokes `/ingest-cli`).

1. Read the source document. Never edit `raw/`. Inspect attachments in `raw/assets/` separately if needed.
2. Propose an integration plan before writing: which `source`/`entity`/`concept`/`analysis` cards to create or update. Process one source per pass unless a batch run is requested.
3. After confirmation, write pages following `SCHEMA.md`:
   - always create `wiki/sources/<slug>.md` with `resource:` pointing to the file in `raw/`;
   - create or update an `entity` card if a concrete system, artifact, or domain object is central or already exists;
   - create or update a `concept` card if a recurring idea or method warrants its own node rather than a passing mention;
   - update related cards: increment `source_count += 1`, bump `updated`, add numbered `Citations`, and link via `[[wikilinks]]`;
   - rebuild `wiki/index.md`;
   - prepend to `wiki/log.md`: `## [YYYY-MM-DD] ingest | Title`;
   - update `wiki/overview.md` if the overall domain map shifted.
4. As a separate step: run `qmd update`, then `qmd embed -c pharmacy-categories`.
5. Report back: touched pages and open questions.

## Query

Trigger: a domain question against the knowledge base.

1. Read `wiki/index.md` and, if needed, `wiki/overview.md`.
2. Run `qmd search` for exact names/identifiers, `qmd vsearch` for semantic concepts, or structured `qmd query -c pharmacy-categories` for synthesis. Use the same collection filter via MCP.
3. Read the matched cards. Cite sources using `[[slug]]`. Do not fabricate facts outside `wiki/` and `raw/`.
4. Answer in chat. If the synthesized analysis is worth preserving, offer to save it under `wiki/analyses/`.
5. When saving an analysis card: write the card, update `wiki/index.md`, prepend `## [YYYY-MM-DD] query | Title` to `wiki/log.md`, then run `qmd update` and `qmd embed -c pharmacy-categories`.

If the index is empty or search returns no hits, state that explicitly.

## Lint

Trigger: "check the wiki", "lint". Do not modify cards without operator confirmation.

| Check ID | Meaning |
|---|---|
| `orphan-page` | Card file exists on disk but is missing from `index.md` |
| `stale-index` | Entry in `index.md` points to a non-existent file |
| `broken-wikilink` | `[[slug]]` does not match any filename or `aliases` entry |
| `empty-page` | Card body is empty or stub-only |
| `missing-crossref` | Mentions a known card title/alias without a `[[wikilink]]` |
| `contradiction` | Conflicting claims across linked cards |
| `missing-concept-page` | Recurring domain concept lacks its own dedicated card |
| `raw-wiki-bleed` | Raw material placed inside `wiki/` or synthesized wiki card placed inside `raw/` |

Report: severity, file path, and suggested fix. Log entry: `## [YYYY-MM-DD] lint | wiki lint pass`.

## Style

Present a file plan before large writes. List touched pages after ingest. Do not modify `AGENTS.md`, `SCHEMA.md`, or `wiki/conventions.md` unless the operator explicitly requests a schema evolution.
