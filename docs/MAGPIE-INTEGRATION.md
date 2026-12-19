# Magpie Library 集成与推荐安装来源指南

> 依据 `yetone/magpie` 源码核实（`internal/ghtoken/ghtoken.go`、`internal/library/skills.go`、`skillgit.go`、`projects.go`、`skill_autoupdate.go`）。

## 1. GitHub 仓库可见性与接入方式

`GwenMaxineStacy/agent-skills-adapters` 已配置为**公开仓库**（全仓仅含 MIT 授权开源技能适配补丁、中文显示元数据与自动化工具，不含任何个人敏感信息或凭据），因此：

1. **HTTPS / `owner/repo` 零鉴权直连（默认推荐）**：
   - Magpie 可直接填写 `GwenMaxineStacy/agent-skills-adapters`（子路径 `skills`）进行探测、安装与自动更新，无需配置 Token。
   - **可选 API 限额优化**：若高频批量轮询 GitHub API，可在 `Magpie 设置 → Network and sharing → GitHub Token`（或环境变量 `GITHUB_TOKEN` / `GH_TOKEN`）配置最小只读 Fine-grained Token（`Public Repositories (read-only)`），避免匿名 IP 触发 GitHub REST API 60 次/小时速率限制。注意 Magpie 不会自动读取 `gh` CLI 登录态，且严禁在仓库 URL 中拼接明文 Token。
2. **SSH URL（可选）**：
   - 也可使用 `git@github.com:GwenMaxineStacy/agent-skills-adapters.git`，由 Magpie 调用本机 `git` 复用 SSH 配置拉取。

## 2. 动态定位本机 Magpie 技能目录（Windows / macOS / Linux）

Magpie 在 Windows 上默认遵循 XDG 配置目录约定（通常位于 `%USERPROFILE%\.config\magpie\library\skills\`，若设置了 `XDG_CONFIG_HOME` 则位于 `%XDG_CONFIG_HOME%\magpie\library\skills\`），而非固定在 `~/.magpie`。建议通过以下 PowerShell 片段动态解析实际目录，避免硬编码路径出错：

```powershell
$MagpieSkillsDir = @(
  if ($env:XDG_CONFIG_HOME) { Join-Path $env:XDG_CONFIG_HOME "magpie\library\skills" }
  Join-Path $env:USERPROFILE ".config\magpie\library\skills"
  Join-Path $env:USERPROFILE ".magpie\library\skills"
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1

Write-Host "Detected Magpie skills directory: $MagpieSkillsDir"
```

## 3. 本机导入、分配与更新命令

在 Windows 本机（Magpie 服务运行中）可通过 HTTP API 或 CLI 探测并安装 `skills/` 目录下的全部 53 个技能：

```powershell
# 1. 探测仓库中的所有技能（返回 skills/<name> 列表）
curl.exe -X POST http://127.0.0.1:3425/api/library/skills/probe `
  -H "Content-Type: application/json" `
  -d "{\"source\":\"GwenMaxineStacy/agent-skills-adapters\",\"path\":\"skills\"}"

# 2. 安装后同步到目标客户端
magpie library sync

# 3. 单独更新某个技能或批量更新
magpie library skill update <skill-name>

# 4. 为指定技能分配客户端（D 类技能仅分配给 claude-code）
magpie library skill agents git-guardrails-claude-code claude-code
magpie library skill agents claude-handoff claude-code
```

## 4. 推荐安装来源策略（避免同名冲突）

| 技能类别 | 数量 | 推荐安装来源 | 说明 |
|---|---:|---|---|
| **C 类（已做跨 Agent / Windows 递归适配）** | 11 | **必须来自本仓库** (`agent-skills-adapters/skills/<id>`) | 包含针对 Cursor/Windows/Orca 调度与权限边界的最小补丁（含 `poteto-mode` 全部配套文件）及中文 `agents/openai.yaml`。 |
| **B 类（仅增加中文显示元数据）** | 40 | **推荐统一来自本仓库** | `SKILL.md` 正文与官方原版 100% 字节级一致；使用本仓库可在 Orca + Codex 获得中文 UI 并由同一源统一更新，**切勿同时启用官方源与本仓库的同名技能**。 |
| **D 类（Claude Code 专属）** | 2 | **来自本仓库，且仅分配给 `claude-code`** | `git-guardrails-claude-code`、`claude-handoff` 不要分配给 Codex/Pi/AGY，避免无效菜单噪音。 |

## 5. 关键运行细节（源码已核实）

- **附属文件完整保留**：Magpie 的 symlink 与 copy 模式都会完整分发技能目录内的 `agents/openai.yaml`、`references/`、`scripts/`、`playbooks/` 等全部文件。
- **Windows Antigravity 自动兼容**：`yetone/magpie` 已内置针对 `agy` 在 Windows 上忽略目录链接的兼容逻辑（自动改用目录复制）。
- **项目级技能支持**：Magpie 支持将项目技能同步到 `.agents/skills`（Codex/Pi/Cursor/Antigravity）和 `.claude/skills`（Claude Code），并自动同步到 git worktree。
- **本地修改保护**：如果在本机手工修改了 `$MagpieSkillsDir\<name>`（例如 `%USERPROFILE%\.config\magpie\library\skills\<name>`）下的文件，Magpie 的批量更新与自动更新会**自动跳过**该技能以防覆盖；因此所有定制应在本仓库的 `patches/` 或 `locales/` 中提交，不要直接修改本机 Magpie 缓存目录。
