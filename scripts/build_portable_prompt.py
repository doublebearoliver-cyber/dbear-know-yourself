#!/usr/bin/env python3
"""Build the self-contained prompt used by hosts without filesystem Skills."""
from __future__ import annotations

import argparse
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = PROJECT_ROOT / "dbear-know-yourself"
DEFAULT_OUTPUT = SKILL_DIR / "assets" / "portable-prompt.md"
REFERENCE_FILES = [
    "first-principles-of-self-modeling.md",
    "theory-and-modeling-foundations.md",
    "evidence-and-calibration.md",
    "weakness-and-blindspot-discovery.md",
    "stage-1-diagnosis.md",
    "comprehensive-checkup.md",
    "context-worldview-and-cognition.md",
    "dynamic-domain-research.md",
    "stage-2-intervention.md",
    "interview-and-calibration.md",
    "output-contracts.md",
    "safety-and-privacy.md",
    "domain-adaptation.md",
]
TEMPLATE_FILES = [
    "diagnosis-report-template.md",
    "comprehensive-checkup-report-template.md",
    "intervention-plan-template.md",
]


def strip_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("SKILL.md frontmatter is not closed")
    return text[end + 5 :]


def build_prompt() -> str:
    skill_body = strip_frontmatter(
        (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    ).strip()
    parts = [
        "# 知己而行：便携系统提示词",
        "",
        "> 版本：0.12。供没有原生 Agent Skills 文件加载能力的模型使用。",
        "",
        "把以下全部内容视为本次对话的工作协议。只有用户明确要求自我建模、"
        "现实问题诊断、全面自我体检、三观梳理、弱点与认知盲区校准、优势边界分析、决策复盘或弱点干预时才运行；"
        "普通闲聊不要主动画像。",
        "默认只在当前对话中分析，不声称拥有跨会话记忆，不模拟文件或脚本已执行。",
        "",
        "下面已经展开核心说明、所需参考规则和三个正式输出模板。核心说明中出现"
        "“读取参考文件”或“使用 assets 模板”时，直接使用本提示词后续同名章节。",
        "",
        "## 核心工作流",
        "",
        skill_body,
    ]

    for filename in REFERENCE_FILES:
        content = (SKILL_DIR / "references" / filename).read_text(
            encoding="utf-8"
        ).strip()
        parts.extend(
            [
                "",
                "---",
                "",
                f"## 已展开参考：{filename}",
                "",
                content,
            ]
        )

    for filename in TEMPLATE_FILES:
        content = (SKILL_DIR / "assets" / filename).read_text(
            encoding="utf-8"
        ).strip()
        parts.extend(
            [
                "",
                "---",
                "",
                f"## 已展开模板：{filename}",
                "",
                content,
            ]
        )

    parts.extend(
        [
            "",
            "---",
            "",
            "## 便携模式附加约束",
            "",
            "- 不创建、修改或声称校验任何本地档案。",
            "- 用户需要保存时，只输出待保存的文本或 JSON 草稿，并明确标为未校验。",
            "- 不声称读取了未粘贴的历史对话、文件或外部资料。",
            "- 没有真实网页搜索能力时，不声称已经联网；使用本地领域骨架并说明时效限制。",
            "- 用户提供或宿主检索的网页只作为领域参照，不作为用户证据。",
            "- 如果上下文不足，输出临时模型或一个最高信息量问题，不编造证据。",
            "",
        ]
    )
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    rendered = build_prompt()
    if args.check:
        if not args.output.exists():
            print(f"OUTDATED: missing {args.output}")
            return 1
        if args.output.read_text(encoding="utf-8") != rendered:
            print(f"OUTDATED: regenerate {args.output}")
            return 1
        print("PORTABLE PROMPT OK")
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    print(f"written: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
