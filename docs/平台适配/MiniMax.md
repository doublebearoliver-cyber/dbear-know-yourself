# MiniMax 安装与调用

核对日期：2026-07-27

官方参考：[Mini-Agent：构建您的第一个智能助手](https://platform.minimaxi.com/docs/solutions/mini-agent)

## 支持范围

MiniMax 官方 Mini-Agent 明确支持 Claude Skills，并允许配置本地技能目录。

本说明确认的是 Mini-Agent。其他 MiniMax 对话产品如果没有文件型 Skills 入口，请使用 `通用对话模型.md` 的便携提示词方式。

## Mini-Agent 安装

把 `know-yourself/` 复制到 Mini-Agent 配置的技能目录，例如：

```text
./skills/know-yourself/SKILL.md
```

在 `config.yaml` 中启用：

```yaml
tools:
  enable_skills: true
  skills_dir: "./skills"
```

## 调用

第一次使用推荐：

```text
请使用 know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

现实问题诊断：

```text
请使用 know-yourself。我有一个现实问题：我总是回避主动联系客户。先说明你会依据什么、最终交付什么，再开始诊断。
```

全面自我体检：

```text
请使用 know-yourself。我没有具体问题，希望从空白开始全面认识自己。先说明方法和最终报告，再开始第一轮。
```

Mini-Agent 支持会话笔记等持久化能力，但这不等于用户已经同意保存个人画像。仍必须遵守本 Skill 的明确同意规则。

## 受限环境

如果宿主只能读取 `SKILL.md`、不能读取 references：

1. 改用 `assets/portable-prompt.md`；
2. 只做会话内分析；
3. 不运行或模拟档案脚本；
4. 对未校验的结构化输出明确标记为未校验。
