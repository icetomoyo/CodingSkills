# Smart Release 参考手册

本文件是 [SKILL.md](SKILL.md) 的按需披露参考，承接交互选项模板、Monorepo 策略、多语言版本清单、CHANGELOG 格式与错误处理。

## 发布步骤交互模板

当用户仅运行 `--release` 或未明确步组时，展示以下勾选菜单：

```text
📊 Release Options

Select steps to execute:

[1] ✅ Update CHANGELOG.md (required)
[2] ⬜ Sync version to project files
[3] ⬜ Create Git Tag
[4] ⬜ Push commits and tags
[5] ⬜ Create GitHub Release
[6] ⬜ Update documentation (README, docs/, etc.)

Enter options (e.g., 1,2,3,4,5,6 or all):
```

## Monorepo 探测与版本策略

**探测信号**：
- `pnpm-workspace.yaml`
- `lerna.json` / `lerna-lite.json`
- `nx.json`
- `turbo.json`
- `packages/` 目录
- `package.json` 中的 `workspaces` 字段

**策略选择（检测到 Monorepo 时询问用户）**：
1. `Unified version` — 所有子包统一升到同一版本号
2. `Independent version` — 仅升级有改动的子包
3. `Selective update` — 由用户手动指定要升级的子包
4. `Root only` — 仅更新根目录 `package.json`

## 版本文件同步清单

- **标准单包**：`package.json` (`version`)、`VERSION`、`pyproject.toml` (`project.version`)、`Cargo.toml` (`package.version`)
- **Monorepo 附加**：`packages/*/package.json`、`apps/*/package.json`、`libs/*/package.json`、`lerna.json`

## Commit 分类映射

| Prefix | Category |
|---|---|
| `feat:`, `feature:` | Added |
| `fix:`, `bugfix:` | Fixed |
| `refactor:`, `change:` | Changed |
| `docs:` | Documentation |
| `perf:` | Performance |
| `test:`, `chore:`, `ci:` | Skip |

## `CHANGELOG.md` 格式规范

```markdown
# Changelog

<!-- last-sync: <commit-hash> -->

## [Unreleased]

### Added
- New feature

### Fixed
- Bug fix

---

## [1.0.0] - 2026-03-15

### Added
- Feature A

### Fixed
- Bug C
```

- `[Unreleased]` 始终置顶，各版本段用 `---` 分隔。
- 版本头格式：`[X.Y.Z] - YYYY-MM-DD`。
- 同步标记：`<!-- last-sync: <commit-hash> -->`。

## Git 与 GitHub Release 命令参考

```bash
git add .
git commit -m "chore: release v{version}

- Update version to {version}
- Update CHANGELOG.md
- Update documentation"

git tag v{version}
git push origin <branch>
git push origin v{version}

gh release create v{version} \
  --title "v{version}" \
  --notes "## What's Changed

### Added
- ...

### Fixed
- ..."
```

## 错误处理矩阵

| 场景 | 处理方式 |
|---|---|
| 无 `CHANGELOG.md` | 按标准模板创建 |
| 无新提交 | 告知用户，不做改动 |
| 用户拒绝建议版本 | 询问指定版本号或中止 |
| 工作区不干净 | 继续前先向用户确认 |
| Push 失败 | 本地 tag 已保留，告知用户排查网络/权限 |
| `gh` CLI 不可用 | 输出手动创建 GitHub Release 指引 |
| Monorepo 探测失败 | 降级为单包处理 |
