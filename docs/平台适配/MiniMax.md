# MiniMax 安装与调用

核对日期：2026-08-04

官方参考：[Mini-Agent：构建您的第一个智能助手](https://platform.minimaxi.com/docs/solutions/mini-agent)

## 支持范围

MiniMax 官方 Mini-Agent 明确支持 Claude Skills，并允许配置本地技能目录。

本说明确认的是 Mini-Agent。其他 MiniMax 对话产品如果没有文件型 Skills 入口，请使用 `通用对话模型.md` 的便携提示词方式。

## Mini-Agent 安装

把 `dbear-know-yourself/` 复制到 Mini-Agent 配置的技能目录，例如：

```text
./skills/dbear-know-yourself/SKILL.md
```

在 `config.yaml` 中启用：

```yaml
tools:
  enable_skills: true
  skills_dir: "./skills"
```

## 核心加载与一致性

MiniMax 适配只处理技能目录、调用和宿主能力，不复制另一套理论逻辑。应加载完整 `dbear-know-yourself/` 目录，让 `SKILL.md` 读取同目录下的 references；理论、构念和推断边界以 `references/theory-and-modeling-foundations.md` 为准。

普通输出默认不列理论名称。没有实际运行适用且经过验证的量表时，不生成 Big Five、HEXACO 等分数、百分位或类型。

## 调用

第一次使用推荐：

```text
请使用 dbear-know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

现实问题诊断：

```text
请使用 dbear-know-yourself。我有一个现实问题：我总是回避主动联系客户。先说明你会依据什么、最终交付什么，再开始诊断。
```

全面自我体检：

```text
请使用 dbear-know-yourself。我没有具体问题，希望从空白开始全面认识自己。先说明方法和最终报告，再开始第一轮。
```

Mini-Agent 支持会话笔记等持久化能力，但这不等于用户已经同意保存个人画像。仍必须遵守本 Skill 的明确同意规则。

## 受限环境

如果宿主只能读取 `SKILL.md`、不能读取 references：

1. 改用由项目脚本从当前权威源自动生成的 `assets/portable-prompt.md`，不要手工维护分叉版本；该文件已内嵌现实诊断 11 章、全面体检 12 章和阶段二方案模板，不再依赖宿主读取附件之外的 `assets/` 文件；
2. 只做会话内分析；
3. 不运行或模拟档案脚本；
4. 对未校验的结构化输出明确标记为未校验。

安装成功或一次 MiniMax 运行不代表 v0.12 已通过正式 `v1.0` 验收；状态以项目 `evals/当前限制.md` 为准。

## 可选动态领域研究

- 只有当前 MiniMax 宿主真实提供只读网页搜索能力时才启用；不能把模型内置知识描述成实时搜索。
- 联网前遵守用户同意和查询脱敏，网页只用于构建领域参照，不作为个人证据。
- 没有工具、用户拒绝或来源不足时，继续使用 Skill 内本地领域骨架。
