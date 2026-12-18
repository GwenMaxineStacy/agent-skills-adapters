# Windows 本机验收清单与专用验收提示词（重点覆盖 Orca）

由于 Gemini 云电脑运行在 Linux 沙箱中，以下真实 Windows 多客户端集成与行为测试需由你的 Windows 本机环境执行。

## 一、Orca 专项本机验收清单

1. **Orca Chat + Codex（重点验证 `agents/openai.yaml`）**
   - [ ] 在 Orca 中新建或打开 Codex 会话，触发技能选择器 / `/` 斜杠菜单。
   - [ ] 核查列表显示：即使标题栏显示英文技能 ID（如 `blast-radius`、`how`、`arena`），简介栏是否完整显示 `修改影响分析｜排查改动在 diff 之外可能破坏的功能并用实测证明安全前提`（来自 `interface.short_description`）。
   - [ ] 发送一条涉及某技能的任务，检查实际发给模型的上下文/抓包日志（如开启 Magpie 观测），确认模型收到的仍是官方英文 `SKILL.md` 正文与英文 ID，未混入中文污染。
   - [ ] 验证 `allow_implicit_invocation: false` 的手动技能不会在普通对话中被 Codex 自动误触发，但可通过 `$skill-name` 或斜杠菜单手动选中。
2. **Orca Chat + Claude Code / Pi / AGY**
   - [ ] 分别在 Orca 中切换 Claude Code、Pi、AGY 会话，打开技能选择器或斜杠菜单，核实技能名称与简介来源（预期显示英文 `SKILL.md` 的 `name` 与 `description`，验证是否已有新版本开始读取 `agents/openai.yaml`）。
   - [ ] 确认 `git-guardrails-claude-code` 与 `claude-handoff` 仅在 Claude Code 会话中可见（已在 Magpie 隔离分配）。
3. **Magpie Library 私有仓库接入与分发**
   - [ ] 配置最小只读 `GITHUB_TOKEN`（或 SSH URL `git@github.com:GwenMaxineStacy/agent-skills-adapters.git`）后，`POST /api/library/skills/probe` 识别全部 53 个技能。
   - [ ] 执行 `magpie library sync`，确认 `~/.magpie/library/skills/blast-radius/agents/openai.yaml` 与 `~/.magpie/library/skills/diagnosing-bugs/scripts/hitl-loop.template.ps1` 完整同步，且无旧版同名技能冲突。
4. **Windows 脚本与重点适配技能实测**
   - [ ] 在 PowerShell 7 / 5.1 中验证 `diagnosing-bugs/scripts/hitl-loop.template.ps1` 语法无错且输出 `KEY=VALUE`。
   - [ ] 在测试仓库实测 `how`（只读探索不改文件）、`arena`/`interrogate`（独立 worktree 与实测复现过滤）、`create-verification-skill`（不硬编码 `.cursor/skills/`）、`poteto-mode`（缺范围外 `principle-*` 不报错且遵守审批边界）。

## 二、可直接交给 Windows 本机 Agent 的 Orca 专项验收提示词

```text
请帮我在当前 Windows 本机验收私有仓库 GwenMaxineStacy/agent-skills-adapters，重点验证 Orca 1.4.313+ 与 Magpie Library 的技能中文显示与跨 Agent 行为。严格遵守只读与最小影响原则：未经我确认，不要删除或覆盖现有其他技能，不要修改任何全局 Agent 指令。

请按顺序执行并如实汇报（严格区分“已实测通过”“实测失败”“需人工目视确认”）：
1. **Magpie 私有源探测与文件核对**：
   - 检查本机 Magpie 版本，只读探测 `GwenMaxineStacy/agent-skills-adapters` 的 `skills` 目录，确认可识别 53 个技能。
   - 抽查已同步目录中的 `blast-radius`、`how`、`arena`、`poteto-mode`、`diagnosing-bugs`、`statechart`：
     - 确认 `agents/openai.yaml` 存在、UTF-8 无乱码，且 `interface.short_description` 为 `中文名称｜中文简介` 格式；
     - 确认 `SKILL.md` 仍为纯英文 `name` 和官方英文 `description`（未追加中文标签）；
     - 确认 `diagnosing-bugs/scripts/hitl-loop.template.ps1` 存在并通过 PowerShell AST 语法检查（`[System.Management.Automation.Language.Parser]::ParseFile`）。
2. **Orca 多后端技能列表核查**：
   - 检查当前安装的 Orca 版本，并在以下 4 种组合中分别核实技能选择器与 `/` 斜杠菜单显示的“名称”和“简介”字段：
     (a) Orca Chat + Codex（重点验证简介是否优先读取 `agents/openai.yaml` 的 `interface.short_description` 并完整显示 `中文名称｜中文简介`）；
     (b) Orca Chat + Claude Code；
     (c) Orca Chat + Pi；
     (d) Orca Chat + AGY（Antigravity）。
   - 若某项需要我在 Orca GUI 中目视确认，请给出最短操作步骤让我核对并回报。
3. **重点适配技能行为抽测**：
   - 在一个临时测试仓库中，分别用只读任务抽测 `how`、`benchmark-checklist` 与 `interrogate` 各一次，记录实际客户端、模型、工具调用与输出，确认：
     - `how` 未修改任何文件，缺少独立子代理时如实说明；
     - `interrogate` 只保留运行命令实证复现的缺陷；
     - 任何技能均未越权自动提交或改写全局指令。
4. **输出简体中文验收报告**：逐项列出通过项、失败项、Orca 各后端真实显示截图/观察结论，以及是否需要调整补丁或本地化策略的建议。
```
