#!/usr/bin/env python3
"""Preview or safely apply profile updates while preserving identity and history."""
from __future__ import annotations

import argparse
import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LISTS_BY_ID = {
    "claims": "id",
    "evidence": "id",
    "strengths": "id",
    "weaknesses": "id",
    "blind_spots": "id",
    "contradictions": "id",
    "interventions": "id",
    "session_summaries": "session_id",
}
IMMUTABLE = {"schema_version", "profile_id", "created_at"}
MERGED_OBJECTS = {"consent", "current_focus", "model_status"}
KNOWN_TOP_LEVEL = (
    set(LISTS_BY_ID)
    | IMMUTABLE
    | MERGED_OBJECTS
    | {"updated_at", "language", "open_questions"}
)


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def merge_list(
    existing: list[dict[str, Any]],
    updates: list[dict[str, Any]],
    key: str,
) -> list[dict[str, Any]]:
    result = copy.deepcopy(existing)
    positions = {item[key]: index for index, item in enumerate(result) if key in item}
    for update in updates:
        item_id = update.get(key)
        if not item_id:
            raise ValueError(f"update item missing {key}")
        if item_id in positions:
            index = positions[item_id]
            result[index] = {**result[index], **copy.deepcopy(update)}
        else:
            positions[item_id] = len(result)
            result.append(copy.deepcopy(update))
    return result


def merge_profile(
    profile: dict[str, Any],
    patch: dict[str, Any],
) -> dict[str, Any]:
    merged = copy.deepcopy(profile)
    for key, value in patch.items():
        if key not in KNOWN_TOP_LEVEL:
            raise ValueError(f"patch contains unknown top-level field {key}")
        if key in LISTS_BY_ID:
            if not isinstance(value, list):
                raise ValueError(f"patch field {key} must be a list")
            merged[key] = merge_list(
                merged.get(key, []),
                value,
                LISTS_BY_ID[key],
            )
        elif key in IMMUTABLE:
            if value != profile.get(key):
                raise ValueError(f"patch cannot change immutable field {key}")
        elif key in MERGED_OBJECTS:
            if not isinstance(value, dict):
                raise ValueError(f"patch field {key} must be an object")
            merged[key] = {**merged.get(key, {}), **copy.deepcopy(value)}
        elif key == "updated_at":
            continue
        else:
            merged[key] = copy.deepcopy(value)
    merged["updated_at"] = now_iso()
    return merged


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", type=Path)
    parser.add_argument("patch", type=Path)
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("--output", type=Path)
    destination.add_argument("--write-in-place", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    try:
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        patch = json.loads(args.patch.read_text(encoding="utf-8"))
        if not isinstance(profile, dict) or not isinstance(patch, dict):
            raise ValueError("profile and patch must both be JSON objects")
        merged = merge_profile(profile, patch)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 2

    rendered = json.dumps(merged, ensure_ascii=False, indent=2) + "\n"
    if not args.output and not args.write_in_place:
        print(rendered, end="")
        return 0

    if not profile.get("consent", {}).get("persistent_storage"):
        print("ERROR: profile does not record consent for persistent storage")
        return 3

    if args.write_in_place:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup = args.profile.with_name(f"{args.profile.name}.bak.{stamp}")
        backup.write_text(args.profile.read_text(encoding="utf-8"), encoding="utf-8")
        args.profile.write_text(rendered, encoding="utf-8")
        print(f"backup: {backup}")
        print(f"written: {args.profile}")
        return 0

    assert args.output is not None
    if args.output.exists() and not args.force:
        print(f"ERROR: output already exists: {args.output}")
        return 4
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    print(f"written: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
