# Codex 安装与调用

核对日期：2026-07-27

官方参考：[Build skills](https://developers.openai.com/codex/skills)

## 安装

Codex 当前官方支持以下本地发现位置：

- 当前项目或仓库：`$CWD/.agents/skills/` 或仓库根目录 `.agents/skills/`
- 用户级：`$HOME/.agents/skills/`

把完整的 `know-yourself/` 文件夹复制或解压到其中一个位置，例如：

```text
$HOME/.agents/skills/know-yourself/SKILL.md
```

可安装 zip 只包含一个顶层 `know-yourself/` 目录，因此可以直接解压到 `.agents/skills/`。

Codex 通常会自动检测变化；如果技能列表未更新，重启 Codex。

## 调用

第一次使用推荐：

```text
$know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

这是 Codex 的显式调用写法。对外跨平台传播时使用“请使用 know-yourself”。

现实问题诊断：

```text
$know-yourself 我有一个现实问题：我总是拖到最后才发布。先说明你会依据什么、最终交付什么，再开始诊断。
```

全面自我体检：

```text
$know-yourself 我没有具体问题，想从空白开始做一次全面自我体检。先说明方法和最终报告，再开始第一轮。
```

也可以先运行 `/skills` 再选择该 Skill。

## 调用策略

`agents/openai.yaml` 已设置：

```yaml
policy:
  allow_implicit_invocation: false
```

这是敏感个人分析工作流，默认要求用户显式调用，避免在普通聊天中主动给用户画像。两种入口都遵守该策略。

## 文件持久化

没有用户明确说“保存、导出或更新档案”时，不创建个人档案。

需要保存时先让用户确认保存位置和内容，再使用 Skill 内脚本。
