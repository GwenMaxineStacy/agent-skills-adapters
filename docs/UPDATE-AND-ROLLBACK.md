# 上游更新与完整版本回滚操作手册

## 1. 检查上游变化与程序化更新清单（严禁手工改哈希）

```bash
# 1. 拉取两个官方上游最新提交并输出变化及风险分级
python3 scripts/sync_upstream.py --fetch --json

# 2. 在候选分支由程序自动计算并写入 40 位 commit SHA 与 64 位小写 SHA-256（严禁手写哈希）
git checkout -b chore/upstream-sync-YYYYMMDD
python3 scripts/sync_upstream.py --update-manifests --verify-manifest-diff origin/main
```

`sync_upstream.py` 会自动核对 `upstream/*.json` 相对 `origin/main` 修改的每一项哈希是否真实出现在官方上游 `old_sha..new_sha` 的 `git diff` 中；若任何无关技能或未变更文件的哈希被意外改动，脚本会立即报错退出。

## 2. 洁净室完整构建与校验

```bash
# 如补丁冲突，人工核查并最小化调整 patches/<source>/<skill>/*.patch（含配套文件）
# 如上游已原生修复问题，移除对应补丁并在 PR 说明

python3 scripts/build.py --upstream-cache ../_upstream_cache
python3 scripts/validate.py --upstream-cache ../_upstream_cache --require-upstream-cache --diff-base origin/main
python3 -m unittest discover -s tests -v
```

`validate.py` 会从固定版本的官方上游重新应用已审核补丁并生成中文元数据，将得到的预期完整技能目录树与实际 `skills/` 逐文件进行 SHA-256 精确比对（同时校验 `docs/CHEATSHEET.zh-CN.md`），任何补丁之外的意外修改或多余文件都会被拦截。所有检查与 `code-review` 通过后通过 GitHub MCP Server 推送候选分支并发起 PR，**由人工审查确认后合并到 `main`** 并打上语义化 Tag（如 `v1.0.1`）。

## 3. 完整一致性回滚（覆盖整套版本状态）

本仓库提供三种**整套一致性回滚**机制，确保 `skills/`、`upstream/*.json`、`locales/zh-CN/*.json`、`patches/` 与 `docs/CHEATSHEET.zh-CN.md` 始终同步回退，绝不出现“技能文件已回退但维护清单仍停留在新版本”的分裂状态：

### 方式 A：本地整套快照一键回滚（未提交或本地构建异常时）

`scripts/build.py` 每次原子切换前都会自动将上一版已构建的整套耦合状态（`skills/`、`upstream/`、`locales/`、`patches/`、`docs/CHEATSHEET.zh-CN.md`）完整备份到 `.release.last-good/`：

```bash
python3 scripts/build.py --rollback
python3 scripts/validate.py
```

### 方式 B：按已验证的 Git Release Tag / Commit 整套恢复（推荐用于精确回退到指定稳定版）

以经过验证的 Git 提交或 Release Tag（如 `v1.0.0`）为完整回滚单位，不改写 Git 历史、无需强推：

```bash
# 查看已验证的稳定标签
git tag --list --sort=-creatordate

# 在回滚分支上将 skills/、upstream/、locales/、patches/、docs/CHEATSHEET.zh-CN.md 原子恢复到指定 Tag
git checkout -b fix/rollback-to-v1.0.0
python3 scripts/build.py --restore-git-ref v1.0.0
python3 scripts/validate.py --upstream-cache ../_upstream_cache --require-upstream-cache
python3 -m unittest discover -s tests -v
```

校验通过后作为正向回滚提交发起 PR 合并到 `main`。

### 方式 C：单次合并提交反向撤销（`git revert`）

```bash
git checkout -b fix/revert-sync
git revert -m 1 <bad-merge-commit-sha>
python3 scripts/validate.py --upstream-cache ../_upstream_cache --require-upstream-cache
```

回滚合并后，在 Windows 本机执行 `magpie library skill update <name>` 或 `magpie library sync` 即可同步恢复。
