#!/usr/bin/env python3
"""
Generate changelog and diff between v1 and v2 of account memo and agent spec.
"""

import json
from datetime import datetime, timezone
from typing import Any, Optional
from pathlib import Path


def deep_diff(old: Any, new: Any, path: str = "") -> list:
    """Recursively diff two values, return list of change dicts."""
    changes = []

    if type(old) != type(new):
        changes.append({
            "path": path,
            "type": "type_change",
            "old": repr(old),
            "new": repr(new)
        })
        return changes

    if isinstance(old, dict):
        all_keys = set(list(old.keys()) + list(new.keys()))
        for k in sorted(all_keys):
            child_path = f"{path}.{k}" if path else k
            if k not in old:
                changes.append({"path": child_path, "type": "added", "old": None, "new": new[k]})
            elif k not in new:
                changes.append({"path": child_path, "type": "removed", "old": old[k], "new": None})
            else:
                changes.extend(deep_diff(old[k], new[k], child_path))

    elif isinstance(old, list):
        if old != new:
            changes.append({"path": path, "type": "list_changed", "old": old, "new": new})

    else:
        if old != new:
            changes.append({"path": path, "type": "modified", "old": old, "new": new})

    return changes


def skip_meta_fields(changes: list) -> list:
    """Remove noisy metadata fields from diff."""
    skip = {"extracted_at", "generated_at", "version", "source"}
    return [c for c in changes if not any(s in c["path"] for s in skip)]


def generate_changelog(
    v1_memo: dict,
    v2_memo: dict,
    v1_spec: dict,
    v2_spec: dict,
    account_id: str
) -> dict:
    """
    Produce a structured changelog comparing v1 -> v2.
    """
    memo_changes = skip_meta_fields(deep_diff(v1_memo, v2_memo))
    spec_changes = skip_meta_fields(deep_diff(v1_spec, v2_spec))

    # Summarise changes in human-readable form
    summary = []
    for c in memo_changes:
        if c["type"] == "modified":
            summary.append(f"[MEMO] '{c['path']}' changed: {c['old']!r} → {c['new']!r}")
        elif c["type"] == "added":
            summary.append(f"[MEMO] '{c['path']}' added: {c['new']!r}")
        elif c["type"] == "removed":
            summary.append(f"[MEMO] '{c['path']}' removed (was: {c['old']!r})")
        elif c["type"] == "list_changed":
            summary.append(f"[MEMO] '{c['path']}' list updated: {c['old']!r} → {c['new']!r}")

    for c in spec_changes:
        if c["type"] == "modified" and "system_prompt" not in c["path"]:
            summary.append(f"[SPEC] '{c['path']}' changed: {c['old']!r} → {c['new']!r}")
        elif c["type"] == "modified" and "system_prompt" in c["path"]:
            summary.append(f"[SPEC] 'system_prompt' regenerated to reflect onboarding updates")

    changelog = {
        "account_id": account_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "v1_source": v1_memo.get("source_file"),
        "v2_source": v2_memo.get("source_file"),
        "summary": summary if summary else ["No significant changes detected between v1 and v2."],
        "memo_diff": memo_changes,
        "spec_diff": [c for c in spec_changes if "system_prompt" not in c.get("path", "")],
        "system_prompt_regenerated": any("system_prompt" in c.get("path", "") for c in spec_changes)
    }

    return changelog


def render_changelog_md(changelog: dict) -> str:
    """Render changelog as a readable markdown file."""
    lines = [
        f"# Changelog: {changelog['account_id']}",
        f"",
        f"**Generated**: {changelog['generated_at']}",
        f"**v1 Source**: {changelog.get('v1_source', 'N/A')}",
        f"**v2 Source**: {changelog.get('v2_source', 'N/A')}",
        f"",
        f"## Summary of Changes",
        f"",
    ]

    for item in changelog.get("summary", []):
        lines.append(f"- {item}")

    lines += [
        f"",
        f"## Memo Diff (v1 → v2)",
        f"",
        f"```json",
        json.dumps(changelog.get("memo_diff", []), indent=2),
        f"```",
        f"",
        f"## Agent Spec Diff (v1 → v2)",
        f"",
        f"```json",
        json.dumps(changelog.get("spec_diff", []), indent=2),
        f"```",
    ]

    if changelog.get("system_prompt_regenerated"):
        lines += [
            f"",
            f"> **Note**: The agent system prompt was fully regenerated to reflect onboarding updates.",
        ]

    return "\n".join(lines)
