# SCHEMA.md

Page specification for the `PharmacyCategories` sample vault. The Cursor agent follows this specification together with `AGENTS.md`. Domain-specific preferences live in `wiki/conventions.md`.

## Layers

| Layer | Path | Writer |
|---|---|---|
| 1. Raw | `raw/`, `raw/assets/` | Operator (or `/save-raw`). Ingest agent has **read-only** access. |
| 2. Wiki | `wiki/` | Agent after plan confirmation (or automatically via `/ingest-cli`). |
| 3. Governance | `AGENTS.md`, `SCHEMA.md`, `wiki/conventions.md` | Operator; the agent may propose edits but never modifies silently. |

Excluded from the card catalog in `index.md`: `AGENTS.md`, `SCHEMA.md`, everything under `.obsidian/`, and everything under `raw/`.

## File Naming

- Lowercase Latin kebab-case, `.md`: `otc-analgesics.md`
- No spaces and no leading dates in filenames, except for source cards (`2026-10-15--title-slug.md`)
- Slug pattern: `/^[a-z0-9][a-z0-9-]*$/`

## Frontmatter

Every card in `wiki/sources|entities|concepts|analyses/` begins with YAML frontmatter.

| Field | Required | Scope | Meaning |
|---|---|---|---|
| `type` | yes | all cards | `source` \| `entity` \| `concept` \| `analysis` |
| `title` | yes | all cards | Display title |
| `description` | yes | all cards | One-sentence summary used in `index.md` |
| `tags` | yes | all cards | YAML list of short kebab-case tags |
| `created` | yes | all cards | `YYYY-MM-DD` |
| `updated` | yes | all cards | `YYYY-MM-DD`, bumped on substantive edits |
| `aliases` | no | entity, concept | Alternative names for `[[wikilinks]]` |
| `resource` | yes | source | Path to the raw file relative to the vault root, e.g. `raw/note.md` |
| `author` | no | source | Author or team of the primary source |
| `date` | no | source | Publication/creation date of the source (not ingest date) |
| `source_count` | yes | entity, concept | Number of ingested sources referencing this page |
| `question` | no | analysis | Exact question answered by the analysis card |
| `confidence` | no | all cards | `high` \| `medium` \| `low` |
| `contested` | no | all cards | `true` if an unresolved contradiction exists |

`wiki/index.md`, `wiki/log.md`, `wiki/overview.md`, and `wiki/conventions.md` use `type: index|log|overview|conventions` and are not listed as catalog cards.

## Links

- Internal wiki links must use Obsidian wikilink syntax: `[[slug]]` or `[[slug|Display Text]]`.
- External URLs use standard Markdown links. Never write `[[https://…]]`.
- Minimum two outgoing wikilinks per card (at least one when the vault is newly initialized).
- No self-referencing wikilinks.
- Reference raw source files via the `resource` frontmatter field on source cards, never via a wikilink to `raw/`.

## Card Body Structure

The H1 heading must match `title`, followed immediately by a concise summary paragraph.

- **Source** (`wiki/sources/`): `Key Points`, `Details`, `Entities Mentioned`, `Concepts Mentioned`, `Follow-ups`.
- **Entity** (`wiki/entities/`): `Identity`, `Key Facts` (`person | org | product | category | system`), `Citations`, `Related`, `Open Questions`.
- **Concept** (`wiki/concepts/`): `Definition`, `Scope`, `Examples`, `Citations`, `Related`, `Open Questions`.
- **Analysis** (`wiki/analyses/`): `Question / Purpose`, `Analysis` (or `Answer / Analysis`), `Citations`, `Implications`, `Follow-up Questions`. Include a comparison table only when comparing alternatives.

`Citations` is a numbered list of `[[source-slug|Title]]` entries with brief context.

## index.md

A structured catalog of cards, not a chronological log. Rebuild `Sources`, `Entities`, `Concepts`, `Analyses`, and `Statistics` (`Total pages`, `Total sources`, `Last updated`) after any operation that creates or updates cards.

Entry format: `* [[slug|Title]] — description`

## log.md

Append-only chronological log with newest entries **at the top**:

```markdown
## [YYYY-MM-DD] ingest | Short Title

- Pages touched: `wiki/sources/…`
- Notes: …
```

Operation types: `ingest`, `query`, `lint`, `init`, `embed`.

## overview.md

High-level synthesis of the knowledge base: domain scope, major clusters, and open gaps. Update after an ingest when the domain landscape shifts, not after every minor query.
