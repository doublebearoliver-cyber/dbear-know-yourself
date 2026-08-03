# 档案持久化

## 前置条件

只有用户明确提出“保存、导出、创建档案、更新档案”时才执行。

保存前说明：

- 将保存哪些内容；
- 保存到哪个位置；
- 用于什么目的；
- 用户可以如何修正或删除。

不要把普通的“继续分析”理解为保存同意。

## 新建档案

使用：

```text
scripts/init_profile.py <output.json> --consent
```

该脚本拒绝在没有 `--consent` 或 `--test-fixture` 的情况下创建档案，并默认拒绝覆盖已有文件。

初始化后：

1. 按 `schemas/profile.schema.json` 写入内容；
2. 不保存与当前目标无关的敏感信息；
3. 为活跃判断、优势和盲区关联证据；
4. 运行 Schema 校验；
5. 运行引用完整性检查。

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

