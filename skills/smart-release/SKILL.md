---
name: smart-release
description: 从 git 提交同步到 CHANGELOG.md，可选版本 bump、打 tag、文档同步与 GitHub Release 发布。
disable-model-invocation: true
argument-hint: "[--release] [patch|minor|major|vX.Y.Z]"
---

# Smart Release（智能发布）

从 git 提交同步到 `CHANGELOG.md`，按需执行版本 bump、文档同步、打 tag 与 GitHub Release。模板细节、Monorepo 策略、多语言版本清单与错误处理按需读取 [REFERENCE.md](REFERENCE.md)。

## 两种模式与默认步组

| 用户意图 / 参数 | 执行步组 |
|---|---|
| 日常同步（“更新/同步 changelog”） | 仅同步 `[Unreleased]` → 更新 sync marker → 提交并推送（步 4、6） |
| “更新版本号” | 版本确认与同步 + CHANGELOG + 提交推送（步 1–4、6） |
| “打 tag 发布” | 版本同步 + CHANGELOG + Git tag & 推送（步 1–4、6） |
| “完整发布” | 全 7 步（含文档检查与 GitHub Release） |
| `--release [patch\|minor\|major]` 或意图未明 | 先向用户列出 6 项发布选项并请其选择要执行的步组（模板见 [REFERENCE.md](REFERENCE.md)） |

## 7 步核心流程

1. **版本确认（同步版本必跑）**：按下方 Version Detection Priority 测出当前版本，计算目标版本（`patch`/`minor`/`major` 或指定号），**必须先获用户确认**再改动文件。
2. **Monorepo 探测**：检查是否存在 workspace/monorepo 标记（清单见 [REFERENCE.md](REFERENCE.md)）；若是，让用户选择版本策略（Unified / Independent / Selective / Root only）；否则跳过。
3. **版本文件同步**：更新项目对应版本文件（`package.json` / `VERSION` / `pyproject.toml` / `Cargo.toml` 及选中的 monorepo 子包）。
4. **更新 `CHANGELOG.md`**：
   - 日常同步：查 `<!-- last-sync: <commit-hash> -->` 后的新提交，按 `Added / Fixed / Changed / Documentation / Performance` 归类追加到 `[Unreleased]`（跳过 `test/chore/ci`）并更新 sync marker。
   - 版本发布：把 `[Unreleased]` 内容移入 `[X.Y.Z] - YYYY-MM-DD`，清理空分类。
5. **文档版本检查（可选）**：扫描 `README.md`、`docs/`、`CONTRIBUTING.md` 中的旧版本引用，征得用户同意后同步更新。
6. **Git 提交、打 Tag 与推送**：提交发布改动（`chore: release v{version}`），按选定步骤执行 `git tag v{version}` 并推送分支与 tag。
7. **GitHub Release（可选）**：用 `gh release create v{version}` 创建发布；若 `gh` 不可用则给出手动发布指引。

## Version Detection Priority（唯一源）

1. `package.json` → `version`
2. `VERSION` 文件
3. `pyproject.toml` → `project.version`
4. `Cargo.toml` → `package.version`
5. Git tag（`git describe --tags --abbrev=0`）

> 本表是版本检测的**唯一源**；`feature-manager`、`issue-manager` 等需要版本检测时引用此处，不重复定义。

## 联动关系

- `feature-manager`：版本全部 feature 完成后提醒运行本 skill 发布；变更条目可引用 feature ID。
- `issue-manager`：变更条目关联已修复的 issue。
