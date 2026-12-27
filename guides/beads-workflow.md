# LLM Wiki + Beads walkthrough

This branch uses the existing sample vault as the project. The repository
root represents the workspace. Its `.beads/redirect` points to the database in
`example-vault/.beads/`. QMD indexes only `example-vault/wiki/`. The example
uses made-up counts and does not require access to a data warehouse.

## Set up the workspace

Use Bash with Beads 1.4, QMD 2.8 and Python 3.10 or later. To run ingest or
generate QMD contexts, also configure either Cursor Agent CLI (`agent`) or
Qwen Code (`qwen`).

Run these commands from the repository root in a fresh checkout:

```bash
./scripts/init-beads.sh
bd where --readonly
bd -C example-vault where --readonly

qmd init
qmd collection add "$(pwd)/example-vault/wiki" --name pharmacy-categories
qmd search -c pharmacy-categories "like-for-like"
```

Both Beads commands should report the database inside `example-vault/.beads/`.
Initialization creates an embedded Dolt database with `--stealth`, no hooks
and `dolt.local-only: true`. The database, redirect and QMD index are local to
the clone. For hybrid search, also run `qmd embed -c pharmacy-categories`.
Embedding and reranking may download models on first use. To browse the
graph interactively, run [b9s](https://github.com/vanderheijden86/b9s) from the
repository root.

## Record the plan and prerequisites

Run these blocks once in the same Bash session so the task IDs stay in shell
variables.

```bash
topic=topic:pharmacy-categories
epic=$(bd create "Review joins for the sales report" -t epic -l "$topic" --silent)
audit=$(bd create "Check how the join affects the sales total" -t spike \
  --parent "$epic" -l "$topic" --silent)
profile=$(bd create "Count discounts without a sale" -t spike \
  --parent "$epic" -l "$topic" --silent)
decision=$(bd create "Choose how to handle unmatched discounts" -t decision \
  --parent "$epic" -l "$topic" --silent)

bd dep add "$decision" "$audit" -t blocks
bd dep add "$decision" "$profile" -t blocks
bd ready --exclude-type epic -l "$topic" --json --readonly
```

The two spikes are ready. The decision waits for both. When a reviewer adds
a condition, keep it in the task and check it before closing.

```bash
bd comments add "$profile" "Check the amount of unmatched discounts as well as their count."
bd show "$profile" --json --readonly
bd comments "$profile" --json --readonly
bd update "$profile" --claim
```

## Save the evidence and close the spikes

In a real project, scratch queries and exports stay in the local
`example-vault/docs/` directory. The raw source contains the evidence needed
to understand the result on its own. For this demonstration, write two sources
from the following hypothetical results. Bash's `noclobber` option preserves
existing raw files.

```bash
stamp=$(date +%F)
profile_source="raw/$stamp--demo-unmatched-discounts.md"
audit_source="raw/$stamp--demo-sales-join-audit.md"

(set -o noclobber; cat > "example-vault/$profile_source" <<EOF_PROFILE
# Unmatched discounts in the reporting fixture

**Date:** $stamp
**Collection:** pharmacy-categories
**Parent Bead:** $profile
**Context:** Synthetic sales fixture used to compare inner and outer joins.

Two out of ten discount rows have no matching sale. They account for 30 of
100 units of discount value. An inner join drops both rows, so the resulting
discount total would be 70 instead of 100. Preserve the unmatched amount
separately if the report must reconcile to all recorded discounts.
EOF_PROFILE
) && bd close "$profile" -r "Unmatched rows carry 30% of discount value. Wiki source: example-vault/$profile_source"

bd ready --exclude-type epic -l "$topic" --json --readonly

bd update "$audit" --claim
(set -o noclobber; cat > "example-vault/$audit_source" <<EOF_AUDIT
# Sales totals after joining the reporting fixture

**Date:** $stamp
**Collection:** pharmacy-categories
**Parent Bead:** $audit
**Context:** Synthetic sales fixture with one sale that has multiple discounts.

A sale worth 120 units has two matching discounts. A plain join repeats
the sales amount twice, so summing the joined rows gives 240. A weight of
1/2 per copy preserves the original 120 across the two rows.
EOF_AUDIT
) && bd close "$audit" -r "Weight the joined copies to preserve sales totals. Wiki source: example-vault/$audit_source"

bd ready --exclude-type epic -l "$topic" --json --readonly
```

The first queue check still excludes the decision. After the second spike
closes, the decision is ready. Carry the findings forward before claiming it.

## Compile the findings and carry them forward

In Cursor, the operator can use `/ingest-cli` and then `/context-cli`. From
other editors or the terminal, run the same wrappers. These commands choose
Qwen Code. Use `--agent cursor` for Cursor CLI, which is also the default.

```bash
./scripts/run-ingest.sh --agent qwen "$profile_source"
./scripts/run-ingest.sh --agent qwen "$audit_source"
./scripts/run-context.sh --agent qwen
qmd search -c pharmacy-categories "unmatched discounts"
```

The ingest wrapper validates the wiki and checks that every ingested source
has a card with the corresponding `resource` field. Locate the card for the
profile and add its path to the decision. The file name can vary with the
agent's naming choice.

```bash
card=$(rg -l -F "$profile_source" example-vault/wiki/sources | head -n 1)
if [[ -n "$card" ]]; then
  bd update "$decision" -d "Choose how to preserve unmatched discounts. Read $card and reconcile the chosen approach to the source totals."
  bd show "$decision" --json --readonly
fi
```

An agent opening the decision can now follow the card path or use QMD
search. The wiki keeps the result and its source reference. The current task
state and the reason it is actionable stay in Beads. When you close the
decision, follow the same procedure with a new raw source that describes the
chosen approach and its acceptance criteria.

The handoff is an instruction in the root [AGENTS.md](../AGENTS.md) and a
review step. Beads enforces the task dependencies. It does not check the
existence or content of the raw source at close time.
