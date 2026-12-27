#!/usr/bin/env python3
"""Maintain explicit QMD contexts for a Markdown wiki."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_REPO_ROOT = SCRIPT_DIR.parent
REPO_ROOT = Path(os.environ.get("CONTEXT_REPO_ROOT", DEFAULT_REPO_ROOT)).resolve()
VAULT = Path(
    os.environ.get("CONTEXT_VAULT", REPO_ROOT / "example-vault")
).resolve()
WIKI = VAULT / "wiki"
QMD_COLLECTION = os.environ.get("QMD_COLLECTION", "pharmacy-categories")
DEFAULT_AGENT = shutil.which("agent") or str(Path.home() / ".local/bin/agent")
AGENT_BIN = Path(os.environ.get("CURSOR_AGENT_BIN", DEFAULT_AGENT)).expanduser()
STATE_FILE = Path(
    os.environ.get(
        "CONTEXT_STATE_FILE", REPO_ROOT / ".qmd" / "context-cli-state.json"
    )
).resolve()

BEGIN_MARKER = "CONTEXT_CLI_JSON_BEGIN"
END_MARKER = "CONTEXT_CLI_JSON_END"
STATE_VERSION = 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run-context.sh",
        description="Add or audit explicit QMD contexts for an LLM Wiki.",
    )
    parser.add_argument("--agent", choices=["cursor", "qwen"], default="cursor")
    parser.add_argument(
        "--audit",
        action="store_true",
        help="audit existing contexts in addition to adding missing ones",
    )
    parser.add_argument(
        "--plan",
        action="store_true",
        help="print proposed changes without modifying QMD configuration or state",
    )
    parser.add_argument(
        "--prune",
        action="store_true",
        help="remove contexts whose wiki objects no longer exist (requires --audit)",
    )
    args = parser.parse_args()
    if args.prune and not args.audit:
        parser.error("--prune requires --audit")
    return args


def run(
    command: list[str],
    *,
    cwd: Path = REPO_ROOT,
    check: bool = True,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        check=check,
        input=input_text,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def require_environment(agent: str) -> None:
    required = [WIKI, REPO_ROOT / ".qmd" / "index.yml"]
    for path in required:
        if not path.exists():
            raise SystemExit(f"Required path is missing: {path}")
    if not WIKI.is_dir():
        raise SystemExit(f"Wiki path is not a directory: {WIKI}")
    if agent == "qwen" and not shutil.which(os.environ.get("QWEN_CODE_BIN", "qwen")):
        raise SystemExit("Qwen Code CLI is unavailable")
    if agent == "cursor" and (not AGENT_BIN.is_file() or not os.access(AGENT_BIN, os.X_OK)):
        raise SystemExit(
            f"Cursor Agent CLI is unavailable or not executable: {AGENT_BIN}"
        )
    for command in ("qmd",):
        try:
            run([command, "--version"])
        except FileNotFoundError:
            raise SystemExit(f"Required command is unavailable: {command}") from None

    shown = run(["qmd", "collection", "show", QMD_COLLECTION])
    match = re.search(r"(?m)^\s*Path:\s+(.+?)\s*$", shown.stdout)
    if not match:
        raise SystemExit(
            f"Could not resolve path of QMD collection: {QMD_COLLECTION}"
        )
    collection_path = Path(match.group(1)).resolve()
    if collection_path != WIKI:
        raise SystemExit(
            f"QMD collection {QMD_COLLECTION!r} points to {collection_path}, "
            f"expected {WIKI}"
        )


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def discover_objects() -> dict[str, dict[str, str]]:
    files = sorted(path for path in WIKI.rglob("*.md") if path.is_file())
    if not files:
        raise SystemExit(f"No Markdown documents found under {WIKI}")

    file_hashes: dict[str, str] = {}
    directories = {""}
    for path in files:
        relative = path.relative_to(WIKI).as_posix()
        file_hashes[relative] = sha256_bytes(path.read_bytes())
        parent = Path(relative).parent
        while parent.as_posix() not in (".", ""):
            directories.add(parent.as_posix())
            parent = parent.parent

    objects: dict[str, dict[str, str]] = {}
    for directory in sorted(directories, key=lambda item: (item.count("/"), item)):
        prefix = f"{directory}/" if directory else ""
        descendants = [
            (path, digest)
            for path, digest in file_hashes.items()
            if not directory or path.startswith(prefix)
        ]
        payload = "".join(f"{path}\0{digest}\n" for path, digest in descendants)
        objects[directory] = {
            "kind": "root" if not directory else "directory",
            "content_sha256": sha256_text(payload),
        }

    for path, digest in file_hashes.items():
        objects[path] = {"kind": "file", "content_sha256": digest}
    return objects


def list_contexts() -> dict[str, str]:
    result = run(["qmd", "context", "list"])
    contexts: dict[str, str] = {}
    active = False
    pending_path: str | None = None

    for line in result.stdout.splitlines():
        if line == QMD_COLLECTION:
            active = True
            pending_path = None
            continue
        if line and not line.startswith(" "):
            active = False
            pending_path = None
            continue
        if not active:
            continue
        if line.startswith("  ") and not line.startswith("    "):
            displayed = line.strip()
            pending_path = "" if displayed == "/ (root)" else displayed
            continue
        if pending_path is not None and line.startswith("    "):
            contexts[pending_path] = line[4:].strip()
            pending_path = None
    return contexts


def load_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return {
            "version": STATE_VERSION,
            "collection": QMD_COLLECTION,
            "objects": {},
        }
    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Invalid context state file {STATE_FILE}: {error}") from error
    if state.get("version") != STATE_VERSION:
        raise SystemExit(
            f"Unsupported context state version in {STATE_FILE}: "
            f"{state.get('version')!r}"
        )
    if state.get("collection") != QMD_COLLECTION:
        raise SystemExit(
            f"Context state belongs to collection {state.get('collection')!r}, "
            f"not {QMD_COLLECTION!r}"
        )
    if not isinstance(state.get("objects"), dict):
        raise SystemExit(f"Invalid objects map in context state file: {STATE_FILE}")
    return state


def candidate_records(
    objects: dict[str, dict[str, str]],
    contexts: dict[str, str],
    state: dict[str, Any],
    audit: bool,
) -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    state_objects = state["objects"]
    for path, details in objects.items():
        existing = contexts.get(path)
        if existing is None:
            candidates.append(
                {
                    "path": path,
                    "kind": details["kind"],
                    "mode": "missing",
                    "existing_context": "",
                }
            )
            continue
        if not audit:
            continue
        previous = state_objects.get(path, {})
        changed = (
            not previous.get("reviewed_at")
            or previous.get("content_sha256") != details["content_sha256"]
            or previous.get("context_sha256") != sha256_text(existing)
        )
        if changed:
            candidates.append(
                {
                    "path": path,
                    "kind": details["kind"],
                    "mode": "audit",
                    "existing_context": existing,
                }
            )
    return candidates


def qmd_uri(path: str) -> str:
    suffix = f"/{path}" if path else "/"
    return f"qmd://{QMD_COLLECTION}{suffix}"


def build_prompt(candidates: list[dict[str, str]], audit: bool) -> str:
    mode = "full freshness audit" if audit else "missing-context fill"
    payload = json.dumps(candidates, ensure_ascii=False, indent=2)
    return f"""You are generating human-written QMD path contexts for an LLM Wiki.
Work in the vault at './'. This is a read-only {mode}: do not edit files and do
not run qmd context/update/embed commands.

Read every candidate object below. For a file, inspect that Markdown document.
For a directory or root, inspect its Markdown descendants sufficiently to
describe the scope. QMD composes contexts hierarchically, so each context must
describe only the distinctive purpose of its own object and avoid repeating
generic parent wording.

Decision rules:
- mode "missing": action must be "add".
- mode "audit": use "update" only when the existing context is materially
  stale, inaccurate, or omits a changed defining purpose. Otherwise use
  "unchanged". Cosmetic edits, dates, counters, citations, and extra details do
  not justify an update by themselves.
- A proposed context must be one compact plain-text sentence in the document's
  language, 20-600 characters, without Markdown, line breaks, hashes, or paths.
- Ground every statement in the current wiki content.

Candidates:
{payload}

Return every candidate exactly once and no other paths. Return only:
{BEGIN_MARKER}
[
  {{"path":"...", "action":"add|update|unchanged",
    "context":"required for add/update; existing context for unchanged",
    "reason":"short reason"}}
]
{END_MARKER}
"""


def parse_agent_decisions(
    output: str, candidates: list[dict[str, str]]
) -> list[dict[str, str]]:
    begin = output.rfind(BEGIN_MARKER)
    end = output.rfind(END_MARKER)
    if begin < 0 or end < 0 or end <= begin:
        raise ValueError("response does not contain the required JSON markers")
    raw = output[begin + len(BEGIN_MARKER) : end].strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("response payload must be a JSON array")

    expected = {item["path"]: item for item in candidates}
    decisions: dict[str, dict[str, str]] = {}
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("every decision must be a JSON object")
        path = item.get("path")
        action = item.get("action")
        context = item.get("context")
        reason = item.get("reason")
        if path not in expected:
            raise ValueError(f"unexpected path in response: {path!r}")
        if path in decisions:
            raise ValueError(f"duplicate path in response: {path!r}")
        if action not in {"add", "update", "unchanged"}:
            raise ValueError(f"invalid action for {path!r}: {action!r}")
        if expected[path]["mode"] == "missing" and action != "add":
            raise ValueError(f"missing context {path!r} must use action 'add'")
        if expected[path]["mode"] == "audit" and action == "add":
            raise ValueError(f"existing context {path!r} cannot use action 'add'")
        if not isinstance(context, str):
            raise ValueError(f"context for {path!r} must be a string")
        normalized = " ".join(context.split())
        if action in {"add", "update"} and not 20 <= len(normalized) <= 600:
            raise ValueError(
                f"context for {path!r} must contain 20-600 characters"
            )
        if action in {"add", "update"} and normalized != context:
            raise ValueError(f"context for {path!r} must be one normalized line")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"reason for {path!r} must be a non-empty string")
        decisions[path] = {
            "path": path,
            "action": action,
            "context": normalized,
            "reason": " ".join(reason.split()),
        }

    missing = sorted(set(expected) - set(decisions))
    if missing:
        raise ValueError(f"response omitted paths: {', '.join(missing)}")
    return [decisions[item["path"]] for item in candidates]


def call_agent(
    candidates: list[dict[str, str]], audit: bool, agent: str
) -> list[dict[str, str]]:
    prompt = build_prompt(candidates, audit)
    command = [
        str(AGENT_BIN),
        "--trust",
        "--approve-mcps",
        "-p",
        "--mode",
        "ask",
        "--model",
        "auto",
        "--output-format",
        "text",
        "--workspace",
        str(VAULT),
        prompt,
    ]
    if agent == "qwen":
        command = [str(SCRIPT_DIR / "run-qwen.sh"), "plan", str(VAULT), prompt]
    result = run(command, cwd=VAULT, check=False)
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        raise SystemExit(f"Agent ({agent}) failed:\n{message}")
    try:
        return parse_agent_decisions(result.stdout, candidates)
    except (ValueError, json.JSONDecodeError) as error:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix="context-cli-agent-",
            suffix=".log",
            delete=False,
        ) as handle:
            handle.write(result.stdout)
            if result.stderr:
                handle.write("\n--- stderr ---\n")
                handle.write(result.stderr)
            log_path = handle.name
        raise SystemExit(
            f"Agent ({agent}) returned an invalid response: {error}. "
            f"Full output: {log_path}"
        ) from error


def print_plan(
    decisions: list[dict[str, str]], orphans: list[str], prune: bool
) -> None:
    print("QMD contexts plan:")
    changed = [item for item in decisions if item["action"] != "unchanged"]
    unchanged = [item for item in decisions if item["action"] == "unchanged"]
    if not changed and not (prune and orphans):
        print("- no changes required")
    for item in changed:
        label = "add" if item["action"] == "add" else "update"
        display = item["path"] or "/ (root)"
        print(f"- {label}: {display}")
        print(f"  context: {item['context']}")
        print(f"  reason: {item['reason']}")
    for item in unchanged:
        display = item["path"] or "/ (root)"
        print(f"- unchanged: {display} — {item['reason']}")
    if prune:
        for path in orphans:
            print(f"- remove orphan context: {path or '/ (root)'}")
    elif orphans:
        print(f"- orphan contexts detected, but --prune was not specified: {len(orphans)}")


def apply_changes(
    decisions: list[dict[str, str]], orphans: list[str], prune: bool
) -> None:
    for item in decisions:
        if item["action"] in {"add", "update"}:
            result = run(
                ["qmd", "context", "add", qmd_uri(item["path"]), item["context"]],
                check=False,
            )
            if result.returncode != 0:
                raise SystemExit(
                    f"Failed to {item['action']} context for {item['path']!r}:\n"
                    f"{result.stderr or result.stdout}"
                )
    if prune:
        for path in orphans:
            result = run(
                ["qmd", "context", "rm", qmd_uri(path)],
                check=False,
            )
            if result.returncode != 0:
                raise SystemExit(
                    f"Failed to remove orphan context for {path!r}:\n"
                    f"{result.stderr or result.stdout}"
                )


def save_state(
    objects: dict[str, dict[str, str]],
    contexts: dict[str, str],
    previous_state: dict[str, Any],
    reviewed_paths: set[str],
) -> None:
    old_objects = previous_state["objects"]
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    state_objects: dict[str, dict[str, str]] = {}
    for path, details in objects.items():
        context = contexts.get(path)
        if context is None:
            continue
        previous = old_objects.get(path, {})
        if path in reviewed_paths:
            state_objects[path] = {
                "kind": details["kind"],
                "content_sha256": details["content_sha256"],
                "context_sha256": sha256_text(context),
                "reviewed_at": now,
            }
        elif previous:
            state_objects[path] = previous

    payload = {
        "version": STATE_VERSION,
        "collection": QMD_COLLECTION,
        "objects": state_objects,
    }
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = STATE_FILE.with_suffix(f"{STATE_FILE.suffix}.tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(STATE_FILE)


def validate_result(
    objects: dict[str, dict[str, str]],
    contexts: dict[str, str],
    orphans: list[str],
    prune: bool,
) -> None:
    missing = sorted(set(objects) - set(contexts))
    if missing:
        raise SystemExit(
            "Context validation failed; explicit contexts are missing for: "
            + ", ".join(path or "/ (root)" for path in missing)
        )
    if prune:
        remaining = sorted(path for path in orphans if path in contexts)
        if remaining:
            raise SystemExit(
                "Context validation failed; orphan contexts remain: "
                + ", ".join(remaining)
            )


def main() -> int:
    args = parse_args()
    require_environment(args.agent)
    objects = discover_objects()
    contexts_before = list_contexts()
    state = load_state()
    candidates = candidate_records(objects, contexts_before, state, args.audit)
    orphans = sorted(set(contexts_before) - set(objects))

    decisions = call_agent(candidates, args.audit, args.agent) if candidates else []
    print_plan(decisions, orphans, args.prune)
    if args.plan:
        print("\n--plan mode: no changes were applied.")
        return 0

    apply_changes(decisions, orphans, args.prune)
    contexts_after = list_contexts()
    validate_result(objects, contexts_after, orphans, args.prune)
    reviewed_paths = {item["path"] for item in decisions}
    if reviewed_paths or args.prune:
        save_state(objects, contexts_after, state, reviewed_paths)

    added = sum(item["action"] == "add" for item in decisions)
    updated = sum(item["action"] == "update" for item in decisions)
    unchanged = sum(item["action"] == "unchanged" for item in decisions)
    removed = len(orphans) if args.prune else 0
    print("\nContext CLI completed successfully.")
    print(
        f"QMD contexts: added — {added}, updated — {updated}, "
        f"unchanged — {unchanged}, removed — {removed}."
    )
    print(f"Coverage: {len(objects)}/{len(objects)} objects have an explicit context.")
    if orphans and not args.prune:
        print(
            f"Orphan contexts: {len(orphans)} "
            "(left unchanged; use --audit --prune to remove)."
        )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("Context CLI interrupted.", file=sys.stderr)
        raise SystemExit(130) from None
