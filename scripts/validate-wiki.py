#!/usr/bin/env python3
"""Deterministic structural checks for an LLM Wiki vault."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


CARD_TYPES = {
    "sources": "source",
    "entities": "entity",
    "concepts": "concept",
    "analyses": "analysis",
}
REQUIRED = {"type", "title", "description", "tags", "created", "updated"}
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("unclosed YAML frontmatter") from exc

    values: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:\s*(.*))?$", line)
        if match:
            values[match.group(1)] = (match.group(2) or "").strip().strip("'\"")
    return values


def link_target(raw: str) -> str:
    target = raw.split("|", 1)[0].split("#", 1)[0].strip()
    if target.endswith(".md"):
        target = target[:-3]
    return Path(target).name


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", required=True, type=Path)
    parser.add_argument("--require-resource", action="append", default=[])
    args = parser.parse_args()

    vault = args.vault.resolve()
    wiki = vault / "wiki"
    errors: list[str] = []
    cards: list[Path] = []
    metadata: dict[Path, dict[str, str]] = {}

    for directory, expected_type in CARD_TYPES.items():
        for path in sorted((wiki / directory).glob("*.md")):
            cards.append(path)
            if not SLUG_RE.fullmatch(path.stem):
                errors.append(f"{path.relative_to(vault)}: invalid filename slug")
            try:
                data = frontmatter(path)
            except ValueError as exc:
                errors.append(f"{path.relative_to(vault)}: {exc}")
                continue
            metadata[path] = data
            missing = sorted(REQUIRED - data.keys())
            if missing:
                errors.append(
                    f"{path.relative_to(vault)}: missing fields {', '.join(missing)}"
                )
            if data.get("type") != expected_type:
                errors.append(
                    f"{path.relative_to(vault)}: type must be {expected_type!r}"
                )
            if expected_type == "source":
                resource = data.get("resource", "")
                if not resource.startswith("raw/"):
                    errors.append(
                        f"{path.relative_to(vault)}: resource must start with raw/"
                    )
                elif not (vault / resource).is_file():
                    errors.append(
                        f"{path.relative_to(vault)}: missing resource {resource}"
                    )
            if expected_type in {"entity", "concept"}:
                value = data.get("source_count", "")
                if not value.isdigit() or int(value) < 1:
                    errors.append(
                        f"{path.relative_to(vault)}: invalid source_count {value!r}"
                    )

    resources: dict[str, Path] = {}
    for path, data in metadata.items():
        if data.get("type") != "source":
            continue
        resource = data.get("resource", "")
        if resource in resources:
            errors.append(
                f"{path.relative_to(vault)}: duplicate resource also used by "
                f"{resources[resource].relative_to(vault)}"
            )
        resources[resource] = path

    for required in args.require_resource:
        if required not in resources:
            errors.append(f"no source card registered for {required}")

    wiki_files = list(wiki.rglob("*.md"))
    known_targets = {path.stem for path in wiki_files}
    total_links = 0
    for path in wiki_files:
        text = path.read_text(encoding="utf-8")
        links = [link_target(value) for value in WIKILINK_RE.findall(text)]
        links = [target for target in links if target]
        total_links += len(links)
        for target in links:
            if target not in known_targets:
                errors.append(
                    f"{path.relative_to(vault)}: broken wikilink [[{target}]]"
                )
            if path in cards and target == path.stem:
                errors.append(
                    f"{path.relative_to(vault)}: self-referencing wikilink"
                )
        if path in cards and len(links) < 1:
            errors.append(f"{path.relative_to(vault)}: card has no outgoing wikilinks")

    index_text = (wiki / "index.md").read_text(encoding="utf-8")
    index_targets = {
        link_target(value) for value in WIKILINK_RE.findall(index_text)
    }
    for card in cards:
        if card.stem not in index_targets:
            errors.append(f"{card.relative_to(vault)}: missing from wiki/index.md")

    if errors:
        print(f"Wiki validation failed: {len(errors)} error(s)", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        f"Wiki validation passed: {len(cards)} cards, "
        f"{len(resources)} sources, {total_links} valid wikilinks, 0 broken"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
