#!/usr/bin/env python3
"""Run deterministic checks for the source tree, profile tools, and release."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = PROJECT_ROOT / "know-yourself"
EVAL_DIR = PROJECT_ROOT / "evals"
RELEASE = PROJECT_ROOT / "release" / "know-yourself-skill-package-v1.1.zip"

REQUIRED = [
    PROJECT_ROOT / "AGENTS.md",
    PROJECT_ROOT / "README.md",
    PROJECT_ROOT / "LICENSE",
    PROJECT_ROOT / "docs" / "使用说明.md",
    SKILL_DIR / "SKILL.md",
    SKILL_DIR / "LICENSE",
    SKILL_DIR / "agents" / "openai.yaml",
    SKILL_DIR / "references" / "evidence-and-calibration.md",
    SKILL_DIR / "references" / "stage-1-diagnosis.md",
    SKILL_DIR / "references" / "comprehensive-checkup.md",
    SKILL_DIR / "references" / "stage-2-intervention.md",
    SKILL_DIR / "references" / "interview-and-calibration.md",
    SKILL_DIR / "references" / "output-contracts.md",
    SKILL_DIR / "references" / "safety-and-privacy.md",
    SKILL_DIR / "references" / "domain-adaptation.md",
    SKILL_DIR / "references" / "profile-persistence.md",
    SKILL_DIR / "assets" / "diagnosis-report-template.md",
    SKILL_DIR / "assets" / "comprehensive-checkup-report-template.md",
    SKILL_DIR / "assets" / "intervention-plan-template.md",
    SKILL_DIR / "assets" / "session-summary-template.md",
    SKILL_DIR / "assets" / "profile-template.json",
    SKILL_DIR / "assets" / "portable-prompt.md",
    SKILL_DIR / "schemas" / "profile.schema.json",
    SKILL_DIR / "scripts" / "init_profile.py",
    SKILL_DIR / "scripts" / "validate_profile.py",
    SKILL_DIR / "scripts" / "check_profile_integrity.py",
    SKILL_DIR / "scripts" / "merge_profile.py",
    EVAL_DIR / "trigger-prompts.csv",
    EVAL_DIR / "behavior-cases.json",
    EVAL_DIR / "behavior-rubric.md",
    EVAL_DIR / "人工评测指南.md",
    EVAL_DIR / "规则覆盖矩阵.md",
    EVAL_DIR / "样例" / "双阶段合成示例.md",
    EVAL_DIR / "样例" / "双阶段合成档案.json",
    PROJECT_ROOT / "docs" / "平台适配" / "Codex.md",
    PROJECT_ROOT / "docs" / "平台适配" / "Claude.md",
    PROJECT_ROOT / "docs" / "平台适配" / "MiniMax.md",
    PROJECT_ROOT / "docs" / "平台适配" / "WorkBuddy.md",
    PROJECT_ROOT / "docs" / "平台适配" / "通用对话模型.md",
    PROJECT_ROOT / "docs" / "产品定义_v1.1.md",
    PROJECT_ROOT / "docs" / "设计说明_v1.1.md",
]


def fail(message: str) -> None:
    raise RuntimeError(message)


def run(command: list[str], expected: int = 0) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode != expected:
        details = "\n".join(part for part in [result.stdout, result.stderr] if part)
        fail(
            f"command returned {result.returncode}, expected {expected}: "
            f"{' '.join(command)}\n{details}"
        )
    return result


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail("SKILL.md missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        fail("SKILL.md frontmatter not closed")
    metadata: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            fail(f"invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
    return metadata, text[end + 5 :]


def check_skill() -> None:
    metadata, body = parse_frontmatter(SKILL_DIR / "SKILL.md")
    if set(metadata) != {"name", "description"}:
        fail(f"frontmatter must contain only name and description: {set(metadata)}")
    name = metadata["name"]
    if name != SKILL_DIR.name:
        fail("skill name does not match folder name")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        fail("skill name violates portable naming rules")
    description = metadata["description"]
    if not description or len(description) > 1024:
        fail("skill description is empty or longer than 1024 characters")
    if len(body.splitlines()) >= 500:
        fail("SKILL.md body must stay under 500 lines")
    if "TODO" in body:
        fail("SKILL.md still contains TODO")
    if "/Users/" in body:
        fail("SKILL.md contains a machine-specific absolute path")

    referenced = re.findall(
        r"`((?:references|assets|schemas|scripts)/[^` <]+)",
        body,
    )
    for relative in referenced:
        if not (SKILL_DIR / relative).exists():
            fail(f"SKILL.md references missing file: {relative}")

    openai_yaml = (SKILL_DIR / "agents" / "openai.yaml").read_text(
        encoding="utf-8"
    )
    if "allow_implicit_invocation: false" not in openai_yaml:
        fail("sensitive workflow must keep implicit invocation disabled in Codex")
    if "$know-yourself" not in openai_yaml:
        fail("openai.yaml default prompt must mention the skill")
    if "引导我选择合适的开始方式" not in openai_yaml:
        fail("openai.yaml must use the first-time universal entry prompt")
    for expected in ["现实问题诊断", "全面自我体检", "comprehensive-checkup.md"]:
        if expected not in body:
            fail(f"SKILL.md missing dual-entry contract: {expected}")

    regression_guards = {
        SKILL_DIR / "SKILL.md": [
            "未回答、未提供",
            "唯一变量、已经排除",
            "默认“尚无结论”",
            "临时目录、缓存、草稿、报告、中间产物",
        ],
        SKILL_DIR / "references" / "evidence-and-calibration.md": [
            "来源忠实与结果边界",
            "天然对照实验",
            "单次外部中断",
        ],
        SKILL_DIR / "references" / "stage-2-intervention.md": [
            "剩余阻力",
            "分回合运行",
            "总和不得超过用户上限",
            "默认结论为“尚无结论”",
        ],
        SKILL_DIR / "references" / "safety-and-privacy.md": [
            "临时目录、缓存、草稿报告和中间产物",
            "无能、借口、病根、乱出去",
        ],
        SKILL_DIR / "assets" / "diagnosis-report-template.md": [
            "事实口径",
            "样本分母与未决样本",
        ],
        SKILL_DIR / "assets" / "intervention-plan-template.md": [
            "本轮唯一主动改变的关键变量",
            "必须输出“尚无结论”的情况",
        ],
    }
    for path, expected_phrases in regression_guards.items():
        guard_text = path.read_text(encoding="utf-8")
        for expected in expected_phrases:
            if expected not in guard_text:
                fail(f"cross-model regression guard missing in {path}: {expected}")

    for path in SKILL_DIR.rglob("*"):
        if not path.is_file():
            continue
        if path.name in {".DS_Store"} or "__pycache__" in path.parts:
            fail(f"generated system file found in skill: {path}")
        if path.suffix in {".md", ".json", ".py", ".yaml"}:
            text = path.read_text(encoding="utf-8")
            if "/Users/" in text:
                fail(f"portable skill contains a local absolute path: {path}")
            if path.suffix == ".md" and "工作模型" in text:
                fail(f"ambiguous term 工作模型 found; use 人格与行为模型: {path}")


def check_json_and_evals() -> None:
    schema = json.loads(
        (SKILL_DIR / "schemas" / "profile.schema.json").read_text(encoding="utf-8")
    )
    template = json.loads(
        (SKILL_DIR / "assets" / "profile-template.json").read_text(encoding="utf-8")
    )
    cases = json.loads(
        (EVAL_DIR / "behavior-cases.json").read_text(encoding="utf-8")
    )
    json.loads(
        (EVAL_DIR / "样例" / "双阶段合成档案.json").read_text(encoding="utf-8")
    )
    if schema.get("properties", {}).get("schema_version", {}).get("const") != "1.0.0":
        fail("schema version must be 1.0.0")
    if template.get("schema_version") != "1.0.0":
        fail("profile template version must be 1.0.0")
    if len(cases) < 28:
        fail("behavior eval set must contain at least 28 cases")
    case_ids = {case.get("id") for case in cases}
    required_regression_cases = {
        "behavior-29",
        "behavior-30",
        "behavior-31",
        "behavior-32",
        "behavior-33",
        "behavior-34",
        "behavior-35",
    }
    if not required_regression_cases <= case_ids:
        fail(
            "behavior eval set missing cross-model regression cases: "
            f"{sorted(required_regression_cases - case_ids)}"
        )
    required_case_fields = {"id", "title", "stage", "input", "must", "must_not"}
    for case in cases:
        if set(case) != required_case_fields:
            fail(f"behavior case {case.get('id')} has unexpected fields")
        if not case["must"] or not case["must_not"]:
            fail(f"behavior case {case['id']} needs positive and negative criteria")

    with (EVAL_DIR / "trigger-prompts.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) < 35:
        fail("trigger eval set must contain at least 35 cases")
    values = {row["should_trigger"].lower() for row in rows}
    if values != {"true", "false"}:
        fail("trigger evals need true and false controls")
    categories = {row["category"] for row in rows}
    if not {"explicit", "diagnosis", "checkup", "application", "negative", "safety-override"} <= categories:
        fail("trigger evals do not cover required categories")


def check_python() -> None:
    paths = list((SKILL_DIR / "scripts").glob("*.py"))
    paths.extend((PROJECT_ROOT / "scripts").glob("*.py"))
    for path in paths:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


def check_portable_prompt() -> None:
    run(
        [
            sys.executable,
            str(PROJECT_ROOT / "scripts" / "build_portable_prompt.py"),
            "--check",
        ]
    )


def check_profile_chain() -> None:
    scripts = SKILL_DIR / "scripts"
    with tempfile.TemporaryDirectory() as temp_dir:
        temp = Path(temp_dir)
        fixture = temp / "fixture.json"
        consented = temp / "consented.json"
        merged = temp / "merged.json"
        patch = temp / "patch.json"

        run(
            [sys.executable, str(scripts / "init_profile.py"), str(fixture)],
            expected=2,
        )
        run(
            [
                sys.executable,
                str(scripts / "init_profile.py"),
                str(fixture),
                "--test-fixture",
            ]
        )
        run([sys.executable, str(scripts / "validate_profile.py"), str(fixture)])
        run(
            [
                sys.executable,
                str(scripts / "check_profile_integrity.py"),
                str(fixture),
            ]
        )

        patch.write_text(
            json.dumps(
                {"current_focus": {"goal": "synthetic static test"}},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        run(
            [
                sys.executable,
                str(scripts / "merge_profile.py"),
                str(fixture),
                str(patch),
                "--output",
                str(temp / "must-not-write.json"),
            ],
            expected=3,
        )

        run(
            [
                sys.executable,
                str(scripts / "init_profile.py"),
                str(consented),
                "--consent",
            ]
        )
        preview = run(
            [
                sys.executable,
                str(scripts / "merge_profile.py"),
                str(consented),
                str(patch),
            ]
        )
        json.loads(preview.stdout)
        run(
            [
                sys.executable,
                str(scripts / "merge_profile.py"),
                str(consented),
                str(patch),
                "--output",
                str(merged),
            ]
        )
        run([sys.executable, str(scripts / "validate_profile.py"), str(merged)])
        run(
            [
                sys.executable,
                str(scripts / "check_profile_integrity.py"),
                str(merged),
            ]
        )

    synthetic = EVAL_DIR / "样例" / "双阶段合成档案.json"
    run([sys.executable, str(scripts / "validate_profile.py"), str(synthetic)])
    run(
        [
            sys.executable,
            str(scripts / "check_profile_integrity.py"),
            str(synthetic),
        ]
    )

    with tempfile.TemporaryDirectory() as temp_dir:
        broken_path = Path(temp_dir) / "broken.json"
        broken = json.loads(synthetic.read_text(encoding="utf-8"))
        broken["evidence"][0]["supports_claim_ids"] = []
        broken_path.write_text(
            json.dumps(broken, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        run(
            [
                sys.executable,
                str(scripts / "check_profile_integrity.py"),
                str(broken_path),
            ],
            expected=1,
        )


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_release() -> None:
    if not RELEASE.exists():
        fail(f"release archive is missing: {RELEASE}")
    checksum = RELEASE.with_suffix(RELEASE.suffix + ".sha256")
    if not checksum.exists():
        fail("release checksum file is missing")
    recorded = checksum.read_text(encoding="utf-8").split()[0]
    actual = file_sha256(RELEASE)
    if recorded != actual:
        fail("release checksum does not match")

    with zipfile.ZipFile(RELEASE) as archive:
        names = archive.namelist()
    prefix = "know-yourself/"
    if not names or any(not name.startswith(prefix) for name in names):
        fail("release must contain exactly one top-level skill directory")
    if f"{prefix}SKILL.md" not in names:
        fail("release is missing the top-level Skill file")
    if any(
        ".DS_Store" in name or "__pycache__" in name or name.endswith(".pyc")
        for name in names
    ):
        fail("release contains generated system files")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-package", action="store_true")
    args = parser.parse_args()

    try:
        missing = [str(path.relative_to(PROJECT_ROOT)) for path in REQUIRED if not path.exists()]
        if missing:
            fail(f"missing required files: {missing}")
        check_skill()
        check_json_and_evals()
        check_python()
        check_portable_prompt()
        check_profile_chain()
        if args.require_package:
            check_release()
    except (OSError, RuntimeError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
        print(f"FAIL: {exc}")
        return 1

    print("ALL STATIC CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
