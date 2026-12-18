# Magpie Library 集成与推荐安装来源指南

> 依据 `yetone/magpie` 源码核实（`internal/ghtoken/ghtoken.go`、`internal/library/skills.go`、`skillgit.go`、`projects.go`、`skill_autoupdate.go`）。

## 1. GitHub 私有仓库接入方式（无需公开仓库）

Magpie 原生支持从 GitHub 私有仓库导入和自动更新技能，**不需要将本仓库改为公开**，也**严禁在 URL 中嵌入明文 Token**。提供两种官方认证方式：

1. **GitHub Token（推荐，用于 HTTPS / `owner/repo` 探测）**：
   - 优先级：`Magpie 设置 → Network and sharing → GitHub Token` > 环境变量 `GITHUB_TOKEN` > 环境变量 `GH_TOKEN`。
   - 最小权限建议：创建 Fine-grained Personal Access Token，仅授予本仓库 `Contents: Read-only` 权限。
   - 安全机制：Magpie 仅向 `api.github.com` 发送 `Authorization: Bearer` 头，重定向到 `codeload.github.com` 时自动剥离。注意 Magpie **不会**自动读取 `gh` CLI 登录态。
2. **SSH URL（使用本机已有 SSH Key）**：
   - 直接使用 `git@github.com:GwenMaxineStacy/agent-skills-adapters.git`，Magpie 会调用本机 `git` 二进制并复用系统 SSH Agent。

## 2. 本机导入、分配与更新命令

在 Windows 本机（Magpie 服务运行中）可通过 HTTP API 或 CLI 探测并安装 `skills/` 目录下的全部 53 个技能：

```powershell
# 1. 探测仓库中的所有技能（返回 skills/<name> 列表）
curl -X POST http://127.0.0.1:3425/api/library/skills/probe `
  -H "Content-Type: application/json" `
  -d '{"source":"GwenMaxineStacy/agent-skills-adapters","path":"skills"}'

# 2. 安装后同步到目标客户端
magpie library sync

# 3. 单独更新某个技能或批量更新
magpie library skill update <skill-name>

# 4. 为指定技能分配客户端（示例：D 类技能仅分配给 claude-code）
magpie library skill agents git-guardrails-claude-code claude-code
magpie library skill agents claude-handoff claude-code
```

## 3. 推荐安装来源策略（避免同名冲突）

| 技能类别 | 数量 | 推荐安装来源 | 说明 |
|---|---:|---|---|
| **C 类（已做跨 Agent / Windows 适配）** | 11 | **必须来自本仓库** (`agent-skills-adapters/skills/<id>`) | 包含针对 Cursor/Windows/权限边界的最小补丁与中文 `agents/openai.yaml`。 |
| **B 类（仅增加中文显示元数据）** | 40 | **推荐来自本仓库**；若不需中文显示也可直接关联官方上游 | 正文与官方原版 100% 哈希一致；使用本仓库可在 Codex 获得中文 UI 且统一由一个仓库更新，**切勿同时从官方与本仓库安装同名技能**。 |
| **D 类（Claude Code 专属）** | 2 | **本仓库或官方上游均可**，但 Magpie 中**仅分配给 `claude-code`** | `git-guardrails-claude-code`、`claude-handoff` 不要同步到 Codex/Pi/AGY，避免无效菜单噪音。 |

## 4. 关键运行细节（源码已核实）

- **附属文件完整保留**：Magpie 的 symlink 与 copy 模式都会完整分发技能目录内的 `agents/openai.yaml`、`references/`、`scripts/`、`playbooks/` 等全部文件。
- **Windows Antigravity 自动兼容**：`yetone/magpie` 已内置针对 `agy` 在 Windows 上忽略目录链接的兼容逻辑（自动改用目录复制）。
- **项目级技能支持**：Magpie 支持项目级技能（`internal/library/projects.go`），会将项目技能同步到 `.agents/skills`（Codex/Pi/Cursor/Antigravity）和 `.claude/skills`（Claude Code），并自动同步到 git worktree。
- **本地修改保护**：如果在本机手工修改了 `~/.magpie/library/skills/<name>`，Magpie 的批量更新与自动更新会**自动跳过**该技能以防覆盖；因此所有定制应在本仓库的 `patches/` 或 `locales/` 中提交，不要直接改本机 Magpie 缓存目录。
