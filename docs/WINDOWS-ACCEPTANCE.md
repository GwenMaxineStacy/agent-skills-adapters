# Windows 本机验收清单与专用验收提示词（重点覆盖 Orca 与 Magpie）

由于 Gemini 云电脑运行在 Linux 沙箱中，以下真实 Windows 多客户端集成与行为测试需在你的 Windows 本机环境中执行。

## 一、Orca 与 Magpie 本机验收清单

1. **Magpie Library 公开源探测与动态路径核对**
   - [ ] 通过动态路径解析定位本机 Magpie 技能库目录（Windows 默认位于 `%USERPROFILE%\.config\magpie\library\skills\`，若配置了 `XDG_CONFIG_HOME` 则位于 `%XDG_CONFIG_HOME%\magpie\library\skills\`）。
   - [ ] 调用 `POST /api/library/skills/probe` 探测公开仓库 `GwenMaxineStacy/agent-skills-adapters`（`path: "skills"`），确认无需额外凭证即可识别全部 **53** 个技能。
   - [ ] 切换并执行 `magpie library sync` 后，确认动态定位到的 Magpie 技能目录中 `blast-radius\agents\openai.yaml`、`diagnosing-bugs\scripts\hitl-loop.template.ps1`、`poteto-mode\worker.md` 完整同步，且已停用旧版同名上游源避免重复冲突。
2. **Orca Chat + Codex（重点验证 `agents/openai.yaml` 中文显示与上下文隔离）**
   - [ ] 在 Orca 中新建或打开 Codex 会话，触发技能选择器 / `/` 斜杠菜单。
   - [ ] 核查列表显示：即使标题栏显示英文技能 ID（如 `blast-radius`、`how`、`arena`），简介栏是否完整显示 `修改影响分析｜排查改动在 diff 之外可能破坏的功能并用实测证明安全前提`（来自 `interface.short_description`）。
   - [ ] 发送一条调用某技能的任务，通过会话日志或 Magpie 观测确认发给模型的仍是官方英文 `SKILL.md` 正文与英文 ID，未混入中文 UI 元数据。
   - [ ] 验证 38 个 `allow_implicit_invocation: false` 手动技能不会在普通对话中被 Codex 自动误触发，但可通过 `$skill-name` 或菜单手动调用。
3. **Orca Chat + Claude Code / Pi / AGY**
   - [ ] 分别切换 Claude Code、Pi、AGY 会话，核实技能选择器或斜杠菜单显示英文 `SKILL.md` 的 `name` 与 `description`（并观察新版本是否已开始支持 `agents/openai.yaml`）。
   - [ ] 确认 `git-guardrails-claude-code` 与 `claude-handoff` 仅分配给 `claude-code`，不会出现在 Codex / Pi / AGY 列表中。
4. **Windows 脚本与重点适配技能（含 `poteto-mode` 配套文件）实测**
   - [ ] 在 PowerShell 7 / 5.1 中验证 `diagnosing-bugs\scripts\hitl-loop.template.ps1` AST 语法通过且输出 `KEY=VALUE`。
   - [ ] 在临时测试仓库抽测 `how`（只读子代理探索不改文件）、`interrogate`（只保留实测复现的缺陷）、`poteto-mode`（`worker.md` 与 `playbooks/bug-fix.md` / `autonomous-run.md` 严格遵守 Orca 工作树分配、不擅自扩范围、不未授权自动提交或提 PR）。

## 二、可直接交给 Windows 本机 Agent 的专项验收提示词

```text
请帮我在当前 Windows 本机验收公开仓库 GwenMaxineStacy/agent-skills-adapters，重点验证 Orca 1.4.313+ 与 Magpie Library 的技能中文显示、模型上下文隔离与跨 Agent 行为。严格遵守只读与最小影响原则：未经我确认，不要删除或覆盖现有技能配置，不要修改任何全局 Agent 指令。

请按顺序执行并如实汇报（严格区分“已实测通过”“实测失败”“需人工目视确认”）：
1. **动态发现本机 Magpie 配置目录并探测仓库**：
   - 不要硬编码 `~/.magpie`；先按优先级动态查找本机实际存在的 Magpie 技能目录（依次检查 `$env:XDG_CONFIG_HOME\magpie\library\skills`、`$env:USERPROFILE\.config\magpie\library\skills`、`$env:USERPROFILE\.magpie\library\skills`，若均未命中则通过 `magpie` 配置或进程路径定位），汇报实际命中的路径。
   - 检查本机 Magpie 版本，只读探测公开仓库 `GwenMaxineStacy/agent-skills-adapters` 的 `skills` 目录，确认可识别全部 53 个技能。
   - 若我已同步安装（或在临时克隆目录中），抽查 `blast-radius`、`how`、`arena`、`poteto-mode`、`diagnosing-bugs`、`wizard`、`statechart`：
     - 确认 `agents/openai.yaml` 存在、UTF-8 无乱码，且 `interface.short_description` 为 `中文名称｜中文简介` 格式；
     - 确认 `SKILL.md` 仍为纯英文 `name` 和官方英文 `description`（未追加中文标签）；
     - 确认 `poteto-mode/worker.md` 与 `poteto-mode/playbooks/autonomous-run.md` 已包含宿主工作树边界、禁止擅自扩范围与提交/PR 授权约束；
     - 确认 `diagnosing-bugs/scripts/hitl-loop.template.ps1` 通过 PowerShell AST 语法检查（`[System.Management.Automation.Language.Parser]::ParseFile`）。
2. **Orca 多后端技能列表核查**：
   - 检查当前安装的 Orca 版本，并在以下 4 种组合中分别核实技能选择器与 `/` 斜杠菜单显示的“名称”和“简介”字段：
     (a) Orca Chat + Codex（重点验证简介是否优先读取 `agents/openai.yaml` 的 `interface.shortDescription` 并完整显示 `中文名称｜中文简介`，且模型上下文仅接收英文技能内容）；
     (b) Orca Chat + Claude Code；
     (c) Orca Chat + Pi；
     (d) Orca Chat + AGY（Antigravity）。
   - 若某项需要我在 Orca GUI 中目视确认，请给出最短操作步骤让我核对并回报。
3. **重点适配技能只读抽测**：
   - 在临时测试仓库中分别用只读任务抽测 `how`、`benchmark-checklist` 与 `interrogate` 各一次，记录实际客户端、模型、工具调用与输出，确认无文件篡改、无越权自动提交、无全局指令改写。
4. **输出简体中文验收报告**：逐项列出通过项、失败项、实际检测到的 Magpie 目录、Orca 各后端真实显示结论，以及是否可以正式在 Magpie 中切换全部 53 个技能来源的建议。
```
