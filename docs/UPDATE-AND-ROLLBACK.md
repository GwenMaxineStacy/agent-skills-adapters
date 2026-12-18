# 上游更新与回滚操作手册

## 1. 检查上游变化

```bash
python3 scripts/sync_upstream.py --fetch --json
```

脚本会拉取 `mattpocock/skills` 与 `cursor/plugins` 的最新默认分支提交，对照 `upstream/matt.json` 与 `upstream/pstack.json` 中的 `pinned_sha` 和 `upstream_hashes`，输出：
- 发生变更的技能及文件清单；
- 风险等级（`low` / `medium` / `high`）；
- 上游新增、删除或改名的技能（不自动扩大 53 个技能范围）。

## 2. 在候选分支构建与验证

```bash
git checkout -b chore/upstream-sync-YYYYMMDD
# 确认并更新 upstream/*.json 的 pinned_sha 与 upstream_hashes
# 如补丁冲突，人工核查并最小化调整 patches/<source>/<skill>/*.patch
# 如上游已原生修复问题，删除对应补丁并在 PR 说明

python3 scripts/build.py --upstream-cache ../_upstream_cache
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

所有检查通过后提交并发起 PR，**由人工审查确认后合并到 `main`**，并在合并后打上语义化 Tag（如 `v1.0.1`）。

## 3. 回滚到上一个已验证版本

### 方式 A：本地构建回滚（未提交前）

`scripts/build.py` 每次原子切换前都会自动将上一版 `skills/` 备份到 `.skills.last-good`：

```bash
python3 scripts/build.py --rollback
python3 scripts/validate.py
```

### 方式 B：Git 稳定版本回滚（已合并后）

```bash
# 查看已验证的稳定标签
git tag --list --sort=-creatordate

# 推荐使用 git revert 保留可追溯历史（禁止强推 main）
git revert <bad-merge-commit-sha>
python3 scripts/validate.py
```

回滚推送后，在 Windows 本机执行 `magpie library skill update <name>` 或 `magpie library sync` 即可同步恢复。
