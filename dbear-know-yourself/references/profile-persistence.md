# 档案持久化

## 前置条件

只有用户明确提出“保存、导出、创建档案、更新档案”时才执行。

保存前说明：

- 将保存哪些内容；
- 保存到哪个位置；
- 用于什么目的；
- 用户可以如何修正或删除。
- 如果本轮使用过动态领域研究，是否另行保存简短领域参照；联网同意本身不构成该项保存同意。

不要把普通的“继续分析”理解为保存同意。

## 外部领域参照

默认不持久化联网查询、网页副本、领域参照卡或动态问题。`profile.schema.json` 的 `evidence` 只记录用户原话、行为、结果、反馈和纠正等个人证据；外部岗位资料、标准、研究和网页来源不得进入 `evidence`，也不得通过证据 ID 直接支持 `claims`、`strengths`、`weaknesses` 或 `blind_spots`。

只有用户另行明确要求保留领域参照时，才在保存预览中单列：联网状态、泛化搜索目的、来源与日期、适用范围、冲突和限制。优先放入会话总结的独立“外部领域参照”部分；需要单独导出时使用与个人档案分开的伴随文件。不要默认保存原始查询、完整页面或缓存。

Profile Schema `0.2.0` 中，`weaknesses` 保存广义弱点地图，`blind_spots` 只保存通过严格门槛的盲区子集。纯外部限制不得伪装成 `weaknesses`；它们应进入情境、约束或判断说明。`priority` 记录现实影响优先级 P0/P1/P2，`evidence_confidence` 单独记录高/中/低证据可信度，两者不得互相替代。

旧版 `0.1.0` 档案不能静默改写为 `0.2.0`。需要升级时，先保留原件并向用户展示迁移预览；只有能从原证据明确建立广义弱点、严格盲区链接和双轴评级的项目才迁移，无法确定的内容进入候选弱点或未知项。

## 新建档案

使用：

```text
scripts/init_profile.py <output.json> --consent
```

该脚本拒绝在没有 `--consent` 或 `--test-fixture` 的情况下创建档案，并默认拒绝覆盖已有文件。

初始化后：

1. 按 `schemas/profile.schema.json` 写入内容；
2. 不保存与当前目标无关的敏感信息；
3. 为活跃判断、优势、弱点和盲区关联证据；同一严格盲区同时链接对应 `weakness_id`，但不把一般弱点自动升级为盲区；
4. 用 `category` 区分需要、动机、目标、自我效能、能力、关系模式和身份叙事，用 `stability` 区分稳定、情境性、阶段性、暂时和未知；
5. 主观体验、自我效能、任务表现和现实结果使用各自匹配的 `evidence.type`，不要相互替代；
6. 运行 Schema 校验；
7. 运行引用完整性检查。

## 更新档案

使用 `scripts/merge_profile.py` 先预览：

```text
scripts/merge_profile.py <profile.json> <patch.json>
```

默认只把合并结果打印到标准输出，不写文件。

确认后再使用：

```text
scripts/merge_profile.py <profile.json> <patch.json> --write-in-place
```

原文件必须记录持久化同意。脚本会先创建 `.bak` 备份。

不要物理删除被新证据推翻的重要判断。优先改成 `rejected` 或 `retired`，并保留会话总结。

## 校验

运行：

```text
scripts/validate_profile.py <profile.json>
scripts/check_profile_integrity.py <profile.json>
```

只有两项都通过，才把档案视为结构有效。

结构有效不等于业务判断正确。报告中仍需保留证据、反证、范围和不确定性。

## 测试档案

开发或结构测试时使用：

```text
scripts/init_profile.py <temporary.json> --test-fixture
```

测试档案不得写入真实个人内容，不得混入正式档案目录。
