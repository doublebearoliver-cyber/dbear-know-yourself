# Know Yourself｜知己而行

一个跨平台、基于行为证据的人格与行为建模 Skill。

> 先看清自己，再决定怎么行动。

`know-yourself` 支持两种入口：

- **现实问题诊断**：围绕一个反复出现的现实问题，分析机制、优势、能力边界与盲区。
- **全面自我体检**：在没有具体问题时，分轮建立覆盖驱动力、价值、决策、能力、执行、学习、协作与长期方向的人格与行为模型。

它不是心理测验或医学诊断，不输出固定人格类型。重要判断必须区分行为证据、待验证假设和未知项。

## 下载

- [下载 v1.1 安装包](https://github.com/doublebearoliver-cyber/know-yourself/releases/download/v1.1/know-yourself-skill-package-v1.1.zip)
- [查看 v1.1 Release](https://github.com/doublebearoliver-cyber/know-yourself/releases/tag/v1.1)
- SHA-256：`8f6186b213a3dd35831ed1242abfc8a546ca90af450c0dc8764578d9ddf61d89`

安装包只有一个顶层 `know-yourself/` 目录，可上传或解压到支持 Agent Skills 的宿主。

## 第一次使用

跨平台推荐提示：

```text
请使用 know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

Codex 显式调用：

```text
$know-yourself 帮我更清楚地认识自己。先简单介绍你能怎么帮助我，并引导我选择合适的开始方式。
```

## 安装入口

- [Codex](docs/平台适配/Codex.md)
- [Claude](docs/平台适配/Claude.md)
- [MiniMax](docs/平台适配/MiniMax.md)
- [WorkBuddy](docs/平台适配/WorkBuddy.md)
- [无原生 Skill 平台](docs/平台适配/通用对话模型.md)

完整说明见 [使用说明](docs/使用说明.md)。

## 仓库结构

```text
know-yourself/   可安装 Skill 权威源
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

Download the installable package from the [v1.1 release](https://github.com/doublebearoliver-cyber/know-yourself/releases/tag/v1.1).

## License

MIT License. Copyright (c) 2026 doublebearoliver-cyber. The copyright and permission notice must be retained in copies or substantial portions of the software.
