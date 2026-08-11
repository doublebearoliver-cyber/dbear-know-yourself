#!/usr/bin/env python3
"""Create a consented self-modeling profile or a synthetic test fixture."""
from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--language", default="zh-CN")
    parser.add_argument("--scope", default="自我建模、弱点发现与盲区干预")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--consent",
        action="store_true",
        help="Record the user's explicit consent for persistent storage.",
    )
    mode.add_argument(
        "--test-fixture",
        action="store_true",
        help="Create a structure-only fixture that must not contain real personal data.",
    )
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if args.output.exists() and not args.force:
        print(f"ERROR: output already exists: {args.output}")
        return 2

    skill_dir = Path(__file__).resolve().parent.parent
    template = skill_dir / "assets" / "profile-template.json"
    data = json.loads(template.read_text(encoding="utf-8"))
    stamp = now_iso()

    data["profile_id"] = f"profile-{uuid.uuid4().hex[:12]}"
    data["created_at"] = stamp
    data["updated_at"] = stamp
    data["language"] = args.language
    data["consent"]["scope"] = args.scope
    data["consent"]["persistent_storage"] = bool(args.consent)
    data["consent"]["consented_at"] = stamp if args.consent else None
    if args.consent:
        data["consent"]["notes"] = "已记录用户对本档案持久化的明确同意。"
    else:
        data["consent"]["notes"] = (
            "仅用于结构测试；不得写入真实个人内容，也不得作为正式档案使用。"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"created: {args.output}")
    print(f"mode: {'consented-profile' if args.consent else 'test-fixture'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
