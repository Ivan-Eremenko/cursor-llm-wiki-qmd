---
name: save-raw
description: Compile a structured analytical digest of the last N assistant responses from the current chat session and save it to raw/ (defaults to example-vault/raw/). Invoked via /save-raw [N] (default N=1) or when asked to save recent chat findings to raw.
---

# Save Raw Chat Digest

## Overview
This skill extracts the core findings, domain logic, and analytical conclusions from the last `N` assistant responses in the current Cursor chat session (including the corresponding user prompts), formats a clean analytical snapshot, and writes a new Markdown document to `example-vault/raw/` (or `<VAULT>/raw/` in your project).

---

## Parameter Rules

1. **Parameter `N` (number of responses):**
   - `N` specifies how many of the most recent substantive assistant responses in the chat should be included.
   - If the user passes a number (e.g., `/save-raw 2`, `/save-raw 3`), set $N$ to that integer.
   - **Default:** If `N` is omitted (e.g., `/save-raw` or a natural-language request like "save the latest analysis to raw"), use **`N = 1`** (the most recent substantive assistant response).
   - If $N$ exceeds the number of responses in the current chat thread, include all available responses in the session.

2. **Context Boundaries:**
   - Count backward from the current turn, excluding the message that invoked `/save-raw`.
   - Always incorporate the context of the user questions that prompted each of the $N$ responses.
   - If you need to verify earlier turns in the conversation, consult the session transcript file (referenced in the `agent-transcripts` block of the system prompt).

---

## Output File Format & Structure

When capturing the result of a Beads task, add the collection and `Parent Bead` to the source header. Keep the result self-contained and use a new filename. Read the root `AGENTS.md` for the close and ingest sequence.

### 1. File Naming Convention
- **Path:** `example-vault/raw/YYYY-MM-DD--<kebab-case-slug>.md` (replace `example-vault` with your vault path when configuring for your own repository)
- `YYYY-MM-DD` — current date (e.g., `2026-10-16`).
- `<kebab-case-slug>` — concise English kebab-case slug describing the topic (e.g., `dwh-pu-tf-procedure-analysis`, `sales-scenarios-boundaries`, `lfl-calculation-logic`).

### 2. Markdown Document Template

```markdown
# [Concise Analytical Title]

**Date:** YYYY-MM-DD  
**Context:** [Brief preamble: what question was investigated and which objects or artifacts were analyzed]  
**Session Scope:** Last N assistant responses in the Cursor chat session  

---

## 1. Executive Summary & Key Takeaways
[Concise summary of core findings, verified facts, and decisions without conversational filler]

## 2. Detailed Analysis
[Comprehensive breakdown of the analytical findings: domain logic, requirements alignment, calculations, and conclusions]

## 3. Technical Artifacts & Objects
[If code, data models, or architecture were analyzed: tables, stored procedures, fields, DAX measures, and LaTeX formulas ($$...$$)]

## 4. Open Questions & Next Steps
[Documented limitations, risks, or follow-up actions discussed in the session]
```

---

## Execution Steps

1. **Determine `N`:** Parse the command argument (default $N=1$).
2. **Collect Content:** Extract the last $N$ assistant responses and their corresponding user prompts.
3. **Strip Conversational Noise:** Remove greetings, acknowledgments, meta-commentary, and transient debugging chatter. Keep only factual findings, domain logic, formulas, code references, and analytical conclusions.
4. **Generate Filename:** Build a descriptive kebab-case slug and prepend the current date (`YYYY-MM-DD--<slug>.md`).
5. **Write File:** Use the `Write` tool to save the document inside `example-vault/raw/`.
6. **Report to User:**
   - Path to the created file (as a clickable link or relative path).
   - The value of $N$ processed.
   - A brief 2–4 bullet summary of the key points captured in the document.
