# Windows 客户端补充验收

Linux 上的 Alma 流程见 [主机检查](ALMA.md)。本清单只记录 Windows 端需要另行验证的项目。

## 只读检查

1. 用 `magpie data` 和 `magpie library` 查找实际路径和分配。按已安装的子集检查来源、链接或副本及禁用状态，避免写入客户端目录。
2. 在安装 Alma 的设备上记录版本和 `alma skill list` 对应的名称、路径与状态。分开记录菜单显示、实际加载的说明和模型触发行为。对照 `agents/openai.yaml` 的中文显示字段及 `upstream/implicit.json`，不预设各客户端会读取相同字段。
3. 分别记录可用的 Codex、Claude Code、Pi 和 AGY 结果，缺失项标记未测。
4. Windows 脚本与配套文件
   - [ ] 在 PowerShell 7 / 5.1 中验证 `diagnosing-bugs\scripts\hitl-loop.template.ps1` AST 语法通过，另在授权测试环境检查 `KEY=VALUE` 输出。
   - [ ] 在临时测试仓库抽测 `how`（只读子代理探索不改文件）、`interrogate`（只保留实测复现的缺陷）、`poteto-mode`（`worker.md` 与 `playbooks/bug-fix.md` / `autonomous-run.md` 严格遵守 Alma 主会话分配的工作树范围、不擅自扩范围、不未授权自动提交或提 PR）。

## 可交给本机代理的验收提示词

```text
只读核对已安装的 GwenMaxineStacy/agent-skills-adapters 条目。记录版本、来源、分配和禁用状态。不要修改配置或触发同步。
若我已同步安装（或在临时克隆目录中），抽查 `blast-radius`、`how`、`arena`、`poteto-mode`、`diagnosing-bugs`、`wizard`、`statechart`：
     - 确认 `agents/openai.yaml` 存在、UTF-8 无乱码，且 `interface.short_description` 为 `中文名称｜中文简介` 格式；
     - 确认 `SKILL.md` 的英文 ID 与本版说明、触发策略一致；
     - 确认 `poteto-mode/worker.md` 与 `poteto-mode/playbooks/autonomous-run.md` 已包含宿主工作树边界、禁止擅自扩范围与提交/PR 授权约束；
     - 确认 `diagnosing-bugs/scripts/hitl-loop.template.ps1` 通过 PowerShell AST 语法检查（`[System.Management.Automation.Language.Parser]::ParseFile`）。
检查各客户端实际显示和可用的 Alma Lead 命令。仅在已授权的隔离测试环境进行行为抽测。
在临时测试仓库中分别用只读任务抽测 `how`、`benchmark-checklist` 与 `interrogate` 各一次，记录实际客户端、模型、工具调用与输出，确认无文件篡改、无越权自动提交、无全局指令改写。
用简体中文分别报告通过、失败、未测及需要人工目视核对的项目。
```
