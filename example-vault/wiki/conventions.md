---
type: conventions
title: Conventions
description: Operator domain preferences and editorial rules for the PharmacyCategories sample vault.
updated: 2026-10-16
---

# Conventions

Living document. Update when a durable domain or editorial preference is established.

## Domain Scope

This knowledge base covers retail pharmacy assortment categories: store classification grades, pricing boundaries, DWH/OLAP scenario modeling pipelines, and requirement audits across sources. Do not copy application source code into the wiki.

## Language

- Card bodies follow the language of the primary source document (English in this sample vault).
- Tags use lowercase Latin kebab-case.
- Agent communication follows the language of the operator's latest message.

## Naming & Cross-References

- Filenames: lowercase Latin kebab-case.
- In the Obsidian graph: use slug-based wikilinks with human-readable display labels.
- One concept or entity per page. Record synonyms under `aliases` rather than creating duplicate cards.

## Tags (Baseline Set)

- `category`, `assortment`, `classification`, `source-method`, `boundary`

Expand conservatively. Avoid single-use tags.

## Citations & Contradictions

- Ground factual claims on `entity`, `concept`, and `analysis` cards with numbered `Citations` pointing to `wiki/sources/` cards.
- Keep direct quotes brief and reference the relevant section of the source when applicable.
- Never paper over contradictions between sources: set `contested: true` in frontmatter and document the discrepancy under `Open Questions`.

## What Belongs Outside `wiki/`

- Raw exports, PDFs, and meeting transcripts belong exclusively in `raw/`.
- Secrets, credentials, and `.env` files must never enter the vault.
- Governance files (`AGENTS.md`, `SCHEMA.md`) and `.obsidian/` settings are excluded from the card catalog.
