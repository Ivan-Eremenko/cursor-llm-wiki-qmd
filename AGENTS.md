# LLM Wiki and Beads

Use Beads for task state, dependencies, discussion and acceptance criteria. Use
`example-vault/wiki/` for lasting project knowledge compiled from
`example-vault/raw/`. See the vault's [AGENTS.md](example-vault/AGENTS.md) for
its schema and QMD rules. Keep work-in-progress exports and scratch scripts in
the vault's local `docs/`. They must not be required to read raw sources or wiki
cards.

## Working on a task

- List actionable work with `bd ready --exclude-type epic -l topic:pharmacy-categories --json --readonly`.
- Read the task and comments with `bd show <id> --json --readonly` and
  `bd comments <id> --json --readonly`. Follow relevant wiki paths from the
  task. If context is missing, search with `qmd query -c pharmacy-categories "<question>"`.
- Claim the chosen task with `bd update <id> --claim`. Record new prerequisites
  as `bd dep add <blocked> <blocker> -t blocks`. Record review feedback in the
  task comments and update its acceptance criteria if they change.
- Use `--readonly` for Beads reads. Keep the database local and embedded. Do
  not start a Dolt server or set up remote sync. Initialization and routing
  are described in [the walkthrough](guides/beads-workflow.md).

## Closing analytical work

For a spike, decision, analytical task or epic, write a self-contained result to
a **new** `example-vault/raw/YYYY-MM-DD--<slug>.md` before closing. Include
the date, collection, `Parent Bead: <id>`, context, evidence, and conclusions.
Then close with `bd close <id> -r "Summary. Wiki source: example-vault/raw/<file>.md"`.
Ask the operator to run `/ingest-cli` or its terminal wrapper. The operator
can then run `/context-cli` to update QMD's search context. Review enforces
the source requirement alongside these instructions.

Source cards cite the artifact through `resource: raw/<file>.md`. Do not
copy task IDs or live status into wiki cards. If a finding affects upcoming
work, add the wiki card path to that task's description. No startup hook or
mandatory search before claiming a task is needed.
