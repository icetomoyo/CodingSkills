---
name: human-test-guide
description: 为功能实现或 issue 修复生成可执行的人工测试指导文档。
disable-model-invocation: true
argument-hint: "[feature-name] | [-f file]"
---

为功能实现或 issue 修复生成面向人类验收者的测试指导文档，输出到 `docs/test-guides/`。

1. 基于功能目标、代码改动与已有自动化测试，识别需要人工验证的真实用户场景（正向、异常、边界及其他实际触达的维度，不硬凑不适用的测试类型）。
2. 为每个用例写清前置条件、可执行步骤与具体预期结果。
3. 按 `{TYPE}_{ID}_{VERSION}_{SUFFIX}.md` 命名并落盘到 `docs/test-guides/`（`TYPE=FEATURE|ISSUE`，`SUFFIX=TEST_GUIDE|REGRESSION_GUIDE`）。

用例模板与各功能类型的测试侧重见 [REFERENCE.md](REFERENCE.md)。写自动化测试用 `tdd`，由 agent 自行在真实运行面取证用 `verify`。
