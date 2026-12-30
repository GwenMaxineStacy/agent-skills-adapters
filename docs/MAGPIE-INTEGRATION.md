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

## 3. 更新现有分配

用 `magpie data` 定位数据目录，用 `magpie library` 和 Library 中的记录核对已安装的来源、技能名、路径、禁用状态和客户端分配。以两份 upstream 清单为准，仓库提供 95 个入口，每台设备可只选其中一部分。

- `magpie library skill update <name>` 从已登记的远端获取内容。本地未发布的修复不会被此命令读取。不要用全量更新或强制覆盖来安装本地改动。
- `magpie library skill pick` 处理客户端自有副本冲突。不要用它把任意检出目录作为客户端副本。
- 先检查 Library 本地编辑是否能保留原来源、已有修改与禁用状态。只有授权范围允许时才运行 `magpie library sync`。它会重新分发 Library 配置，执行前需核对其他来源、指令与 MCP。
- 同步后只读比较目标端的相对路径、文件内容和分配。Alma 中用 `alma skill list` 区分同名来源，界面显示需另行验证。

## 4. 技能选择

统一从 `GwenMaxineStacy/agent-skills-adapters` 的 `skills/<id>` 选择已授权的条目，避免同时启用同名上游版本。使用 [中文速查表](CHEATSHEET.zh-CN.md) 核对平台要求。两个 Claude Code 专属入口仍依赖其原生工具。请保留现有客户端分配，发现不兼容时先报告。

## 5. 关键运行细节（源码已核实）

- **附属文件完整保留**：Magpie 的 symlink 与 copy 模式都会完整分发技能目录内的 `agents/openai.yaml`、`references/`、`scripts/`、`playbooks/` 等全部文件。
- **Windows Antigravity 自动兼容**：`yetone/magpie` 已内置针对 `agy` 在 Windows 上忽略目录链接的兼容逻辑（自动改用目录复制）。
- **项目级技能支持**：Magpie 支持将项目技能同步到 `.agents/skills`（Codex/Pi/Cursor/Antigravity）和 `.claude/skills`（Claude Code），并自动同步到 git worktree。
- **本地修改保护**：如果在本机手工修改了 `$MagpieSkillsDir\<name>`（例如 `%USERPROFILE%\.config\magpie\library\skills\<name>`）下的文件，Magpie 的批量更新与自动更新会**自动跳过**该技能以防覆盖；因此所有定制应在本仓库的 `patches/` 或 `locales/` 中提交，不要直接修改本机 Magpie 缓存目录。
