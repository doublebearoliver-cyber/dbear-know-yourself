# Claude 安装与调用

核对日期：2026-07-27

官方参考：

- [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)

## Claude Code

把 `know-yourself/` 文件夹复制到：

- 用户级：`~/.claude/skills/know-yourself/`
- 项目级：`.claude/skills/know-yourself/`

目录中必须直接存在 `SKILL.md`。

## claude.ai

在 Settings → Features 中上传：

```text
know-yourself-skill-package-v1.1.zip
```

压缩包结构已经符合 Claude 的要求：只有一个顶层 `know-yourself/` 目录，而不是把 `SKILL.md` 直接放在 zip 根目录。

## 调用

第一次使用推荐：

```text
请使用 know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

现实问题诊断：

```text
请使用 know-yourself。我有一个现实问题：我反复开始新项目，却很少收尾。先说明你的判断依据和最终交付，再开始诊断。
```

全面自我体检：

```text
请使用 know-yourself。我没有具体问题，想从空白开始做一次全面自我体检。先说明方法和最终报告，再开始第一轮。
```

## 注意

- Claude Code、claude.ai 和 Claude API 的自定义 Skills 不会自动互相同步，需要分别安装或上传。
- Claude 不使用 `agents/openai.yaml` 的调用策略字段，因此 Skill 的 `description` 与正文都明确要求只有用户主动请求时才进行个人画像。
- 脚本能力取决于具体 Claude 运行环境；不能执行脚本时仍可完成会话内诊断和方案，但不要声称档案已校验。
