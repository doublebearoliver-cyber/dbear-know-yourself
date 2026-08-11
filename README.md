# Know Yourself｜知己而行

一个跨平台、基于行为证据的人格与行为建模 Skill。

> 先看清自己，再决定怎么行动。

> **迁移提示：** 本仓库保留旧版兼容与历史 Release。当前继续维护的同源 Skill 是 [`dbear-zhijiscope`](https://github.com/doublebearoliver-cyber/dbear-zhijiscope)；新安装请优先使用新版。

`dbear-know-yourself` 支持两种入口：

- **现实问题诊断**：围绕一个反复出现的现实问题，分析机制、优势、能力边界与盲区。
- **全面自我体检**：在没有具体问题时，分轮建立覆盖驱动力、价值、决策、能力、执行、学习、协作与长期方向的人格与行为模型。

它不是心理测验或医学诊断，不输出固定人格类型。重要判断必须区分行为证据、待验证假设和未知项。

## 当前版本

v0.12 是当前预发布候选，不是正式稳定版 v1.0。早期公开仓库曾使用 v1.1 编号；根据现在的版本治理规则，正式发布前统一回到 v0.x，旧 Release 仅作历史快照。

v0.12 修复了便携模式报告结构、弱点卡保护因素、报告成熟度、拒绝行动方案后的边界，以及宿主自动记忆存在时的诚实披露。它已通过本地自动验收和四项隔离短门禁，但尚未完成新一轮五模型长程回归；WorkBuddy 的零持久化仍需宿主级复测。

## 下载与更新

- [下载 v0.12 安装包](https://github.com/doublebearoliver-cyber/dbear-know-yourself/releases/download/v0.12/dbear-know-yourself-skill-package-v0.12.zip)
- [查看 v0.12 预发布](https://github.com/doublebearoliver-cyber/dbear-know-yourself/releases/tag/v0.12)
- SHA-256：`7c67da05e77b105d9c3753c491f9d2fb2a4232f8493a7e40bdcd6319d94f9bc7`

安装包只有一个顶层 `dbear-know-yourself/` 目录，可上传或解压到支持 Agent Skills 的宿主。

已安装旧版的用户：先备份自己单独保存的个人档案，再用压缩包中的 `dbear-know-yourself/` 替换旧 Skill 目录。不要把个人档案混进 Skill 目录或上传回仓库。

## 第一次使用

跨平台推荐提示：

```text
请使用 dbear-know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

Codex 显式调用：

```text
$dbear-know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

## 安装入口

- [Codex](docs/平台适配/Codex.md)
- [Claude](docs/平台适配/Claude.md)
- [MiniMax](docs/平台适配/MiniMax.md)
- [WorkBuddy](docs/平台适配/WorkBuddy.md)
- [无原生 Skill 平台](docs/平台适配/通用对话模型.md)

完整说明见 [使用说明](docs/使用说明.md)，产品边界见 [v0.12 产品定义](docs/产品定义_v0.12.md)，设计理由见 [v0.12 设计说明](docs/设计说明_v0.12.md)，尚未关闭的风险见 [当前限制](evals/当前限制.md)。

## 仓库结构

```text
dbear-know-yourself/   可安装 Skill 权威源
docs/            使用、产品与平台说明
evals/           触发和行为评测
scripts/         构建、校验与打包脚本
release/         当前安装包与校验值
```

## 验证

```bash
python3 scripts/run_static_checks.py --require-package
```

## English

Know Yourself is a portable, evidence-based Skill for building a revisable personality-and-behavior model. It supports focused diagnosis of a real-world problem and a comprehensive self-checkup. It does not provide medical diagnoses or fixed personality typing.

Download the current pre-release package from the [v0.12 release](https://github.com/doublebearoliver-cyber/dbear-know-yourself/releases/tag/v0.12). v0.12 is not the stable v1.0 release.

## License

MIT License. Copyright (c) 2026 doublebearoliver-cyber. The copyright and permission notice must be retained in copies or substantial portions of the software.
