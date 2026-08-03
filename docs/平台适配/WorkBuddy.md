# 腾讯 WorkBuddy 安装与调用

核对日期：2026-07-27

官方参考：

- [WorkBuddy 技能安装与管理](https://cloud.tencent.com/document/product/1831/134432)
- [WorkBuddy Enterprise / CodeBuddy Skills 结构](https://cloud.tencent.com/document/product/1831/134516)

## WorkBuddy 图形界面

1. 打开左侧“专家·技能·连接器”。
2. 选择添加技能。
3. 选择上传本地技能包。
4. 上传 `know-yourself-skill-package-v1.1.zip`。
5. 安装后在新任务中选择或召唤 `know-yourself`。

## CodeBuddy 工作区

如果使用 WorkBuddy Enterprise 中的 CodeBuddy 工作区，把 Skill 放在：

```text
.codebuddy/skills/know-yourself/SKILL.md
```

## 调用

第一次使用推荐：

```text
请使用 know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

现实问题诊断：

```text
请使用 know-yourself。我有一个现实问题：重要任务总被可控的小事挤掉。先说明判断依据和最终交付，再开始诊断。
```

全面自我体检：

```text
请使用 know-yourself。我没有具体问题，想从空白开始做一次全面自我体检。先说明方法和最终报告，再开始第一轮。
```

## 权限与隐私

- 上传第三方 Skill 前检查 `SKILL.md`、脚本和资源。
- 本 Skill 不调用第三方服务，也不需要账号凭证。
- 默认不创建个人档案。
- 如果启用文件写入，只授权明确的档案目录。
- 不要把含真实个人档案的目录重新压缩为 Skill 包。
