# Know Yourself 仓库规则

## 项目定位

本仓库只维护跨平台自我建模 Skill `dbear-know-yourself`。品牌名为“知己而行”，技术标识固定为 `dbear-know-yourself`。

## 权威源与目录

- `dbear-know-yourself/`：可安装 Skill 权威源。
- `docs/`：使用、产品设计与平台适配说明。
- `evals/`：触发、行为与人工评测。
- `scripts/`：便携提示词生成、静态检查与打包。
- `release/`：当前公开安装包及 SHA-256。

不要直接修改 ZIP。先修改权威源，通过检查后重新打包。

## 核心边界

- 不把真实用户回答、人格模型、历史对话或私密配置写入仓库。
- 不进行医学或心理疾病诊断，不输出固定人格类型。
- 重要判断必须区分证据支持、待验证假设和未知项。
- 没有明确同意时不主动保存个人档案；宿主自动日志或记忆必须另行披露。
- 核心 Skill 保持平台无关，平台差异只写入 `docs/平台适配/`。
- 正式稳定发布前版本使用 `v0.x`；只有发布门禁通过且产品所有者明确批准后才使用 `v1.0`。

## 修改与发布

1. 修改 `dbear-know-yourself/` 或相关文档、评测与脚本。
2. 运行 `python3 scripts/build_portable_prompt.py`。
3. 运行 `python3 scripts/run_static_checks.py`。
4. 运行 `python3 scripts/package_release.py`。
5. 运行 `python3 scripts/run_static_checks.py --require-package`。
6. 核对 Release 版本、单顶层目录结构和 SHA-256 后再公开。

## 许可证

本仓库使用 MIT License。复制或分发时必须保留版权和许可声明。
