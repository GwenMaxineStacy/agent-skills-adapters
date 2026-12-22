> 历史 53 项基线。当前 97 项发布范围与验证方式见 [Orca 版说明](../docs/ORCA.md)。

# 全部 53 个技能完整兼容性审计报告

- 审计基线：`mattpocock/skills` @ `349eb107553f`（39 技能）、`cursor/plugins` (`pstack`) @ `6ddd43568b1b`（14 技能）
- 审计归类统计：A 类 0 个｜B 类 40 个｜C 类 11 个｜D 类 2 个｜E 类 0 个（合计 53 个）
- 说明：因全部 53 个技能均需提供中文显示元数据，执行正文 100% 保留官方原版的 40 个技能归入 **B 类**；仅 11 个存在真实平台/客户端硬编码问题的技能归入 **C 类**并做最小补丁；2 个强依赖 Claude Code 专属机制的技能归入 **D 类**保留专属定位。

## 逐项审计总表

| 原始 ID | 中文名称 | 作者 | 归类 | 手动触发 | 文件数 | 风险位置（抽样） | 最小适配方案 | 验证状态 |
|---|---|---|---|---|---:|---|---|---|
| `ask-matt` | 技能路由助手 | Matt Pocock | **B** | 是 | 3 | SKILL.md:L21 [shell_unix]; SKILL.md:L90 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `claude-handoff` | Claude 后台交接 | Matt Pocock | **D** | 是 | 2 | 无 | 保留 Claude Code 专属实现（依赖 claude --bg） | 静态+构建通过；本机待测 |
| `code-review` | 双维度代码审查 | Matt Pocock | **B** | 否 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `codebase-design` | 深模块架构设计 | Matt Pocock | **B** | 否 | 4 | DESIGN-IT-TWICE.md:L3 [cursor_task]; SKILL.md:L3 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `diagnosing-bugs` | 疑难缺陷定位 | Matt Pocock | **C** | 否 | 3 | SKILL.md:L20 [shell_unix]; SKILL.md:L35 [shell_unix]; scripts/hitl-loop.template.sh:L1 [shell_unix] | 新增 scripts/hitl-loop.template.ps1 并在 SKILL.md 补注 | 静态+构建通过；本机待测 |
| `domain-modeling` | 领域建模与术语 | Matt Pocock | **B** | 否 | 4 | GLOSSARY-FORMAT.md:L57 [shell_unix]; SKILL.md:L58 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `ea` | 全权执行助理 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `git-guardrails-claude-code` | Git 危险操作护栏 | Matt Pocock | **D** | 否 | 3 | SKILL.md:L2 [claude_tools_hooks]; SKILL.md:L8 [claude_tools_hooks]; SKILL.md:L35 [shell_unix] | 保留 Claude Code 专属实现；Windows 需 Git Bash + jq | 静态+构建通过；本机待测 |
| `grill-me` | 深度追问拷打 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `grill-with-docs` | 追问并沉淀文档 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `grilling` | 决策压力访谈 | Matt Pocock | **B** | 否 | 2 | SKILL.md:L26 [shell_unix]; SKILL.md:L28 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `handoff` | 会话交接摘要 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `implement` | 按工单实现功能 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `implement-spec` | 按规约全量落地 | Matt Pocock | **B** | 是 | 2 | SKILL.md:L27 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `improve-codebase-architecture` | 架构深化体检 | Matt Pocock | **B** | 是 | 3 | SKILL.md:L27 [cursor_task]; SKILL.md:L60 [cursor_task]; SKILL.md:L23 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `loop-me` | 工作流规约访谈 | Matt Pocock | **B** | 是 | 2 | SKILL.md:L5 [shell_unix]; SKILL.md:L12 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `migrate-to-shoehorn` | 测试断言迁移 | Matt Pocock | **B** | 否 | 2 | SKILL.md:L114 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `perfect-docs` | 专业文档体系 | Matt Pocock | **B** | 否 | 8 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `pr` | PR 说明撰写 | Matt Pocock | **B** | 否 | 3 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `prototype` | 一次性原型验证 | Matt Pocock | **B** | 否 | 4 | LOGIC.md:L43 [cursor_task]; SKILL.md:L3 [cursor_task]; LOGIC.md:L54 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `research` | 一手资料调研 | Matt Pocock | **B** | 否 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `retro` | 开发会话复盘 | Matt Pocock | **B** | 是 | 2 | SKILL.md:L41 [claude_tools_hooks]; SKILL.md:L17 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `scaffold-exercises` | 课程练习脚手架 | Matt Pocock | **B** | 否 | 2 | SKILL.md:L8 [git_ops] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `setup-matt-pocock-skills` | 工程技能初始化 | Matt Pocock | **B** | 是 | 7 | SKILL.md:L24 [claude_tools_hooks]; SKILL.md:L25 [claude_tools_hooks]; issue-tracker-github.md:L9 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `setup-ts-deep-modules` | TS 深模块约束 | Matt Pocock | **B** | 是 | 3 | SKILL.md:L93 [claude_tools_hooks]; SKILL.md:L95 [claude_tools_hooks] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `software-factory` | 软件工厂架构 | Matt Pocock | **B** | 是 | 6 | EXAMPLE-TASKS.md:L15 [cursor_task]; EXAMPLE-TASKS.md:L55 [cursor_task]; SKILL.md:L11 [cursor_task] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `tdd` | 测试驱动开发 | Matt Pocock | **B** | 否 | 4 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `teach` | 工作区互动教学 | Matt Pocock | **B** | 是 | 5 | SKILL.md:L16 [cursor_task]; SKILL.md:L30 [shell_unix]; SKILL.md:L55 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `to-questionnaire` | 决策问卷生成 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `to-spec` | 对话转产品规约 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `to-tickets` | 规约拆解工单 | Matt Pocock | **B** | 是 | 2 | SKILL.md:L21 [cursor_task] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `triage` | Issue 与 PR 分诊 | Matt Pocock | **B** | 是 | 4 | AGENT-BRIEF.md:L21 [cursor_task] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `wait-what` | 重讲清晰版本 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `wayfinder` | 大型项目探路图 | Matt Pocock | **B** | 是 | 2 | SKILL.md:L80 [cursor_task]; SKILL.md:L29 [shell_unix]; SKILL.md:L112 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `wizard` | 人工操作向导脚本 | Matt Pocock | **C** | 否 | 3 | SKILL.md:L3 [shell_unix]; SKILL.md:L8 [shell_unix]; template.sh:L1 [shell_unix] | 在 SKILL.md 补注 Windows Git Bash/WSL 运行说明 | 静态+构建通过；本机待测 |
| `writing-beats` | 写作节拍编排 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `writing-for-agents` | Agent 文档编写指南 | Matt Pocock | **B** | 否 | 3 | SKILL.md:L3 [claude_tools_hooks]; SKILL.md:L6 [claude_tools_hooks]; SKILL.md:L72 [shell_unix] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `writing-fragments` | 写作素材挖掘 | Matt Pocock | **B** | 是 | 2 | SKILL.md:L3 [cursor_task]; SKILL.md:L9 [cursor_task] | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `writing-shape` | 逐段打磨成文 | Matt Pocock | **B** | 是 | 2 | 无 | 保留原版正文与触发策略，仅无损更新中文 agents/openai.yaml | 静态+构建通过；本机待测 |
| `arena` | 多方案竞争 | Lauren Tan (poteto) | **C** | 是 | 1 | SKILL.md:L17 [cursor_task]; SKILL.md:L28 [cursor_task]; SKILL.md:L17 [cursor_paths] | 解耦 ~/.cursor/rules/pstack-models.mdc、/tmp 与范围外 principle-* 依赖 | 静态+构建通过；本机待测 |
| `benchmark-checklist` | 性能测试审查 | Lauren Tan (poteto) | **C** | 是 | 1 | SKILL.md:L17 [shell_unix]; SKILL.md:L21 [shell_unix] | 保留 Unix 命令并补注 Windows PowerShell/ETW 等效命令 | 静态+构建通过；本机待测 |
| `blast-radius` | 修改影响分析 | Lauren Tan (poteto) | **C** | 是 | 1 | SKILL.md:L13 [shell_unix]; SKILL.md:L35 [shell_unix] | 将 unslop 标注为可选并内联简洁写作要求 | 静态+构建通过；本机待测 |
| `correct` | 重复错误防范 | Lauren Tan (poteto) | **C** | 是 | 1 | 无 | 补齐提交与指令文件修改的宿主权限/用户授权约束 | 静态+构建通过；本机待测 |
| `create-verification-skill` | 生成验收技能 | Lauren Tan (poteto) | **C** | 是 | 4 | SKILL.md:L9 [cursor_paths]; SKILL.md:L25 [cursor_paths]; SKILL.md:L17 [shell_unix] | 将生成路径解耦为宿主项目技能目录 / Magpie Library | 静态+构建通过；本机待测 |
| `how` | 实现原理分析 | Lauren Tan (poteto) | **C** | 是 | 1 | SKILL.md:L11 [cursor_task]; SKILL.md:L15 [cursor_task] | 将 Cursor Task/subagent_type 改为宿主授权的独立只读子代理 | 静态+构建通过；本机待测 |
| `in-your-own-words` | 目标复述对齐 | Lauren Tan (poteto) | **B** | 是 | 1 | 无 | 仅生成中文 agents/openai.yaml + allow_implicit_invocation: false | 静态+构建通过；本机待测 |
| `interrogate` | 对抗式审查 | Lauren Tan (poteto) | **C** | 是 | 1 | SKILL.md:L17 [cursor_task]; SKILL.md:L3 [shell_unix]; SKILL.md:L25 [shell_unix] | 解耦 generalPurpose 与 Cursor 规则名，复用已适配的 arena 与 in-your-own-words | 静态+构建通过；本机待测 |
| `maintain-verification-skill` | 维护验收技能 | Lauren Tan (poteto) | **C** | 是 | 1 | SKILL.md:L25 [cursor_paths] | 支持多宿主项目技能目录发现 verify-* 技能 | 静态+构建通过；本机待测 |
| `poteto-mode` | Poteto 工程模式 | Lauren Tan (poteto) | **C** | 是 | 42（上游 41 + openai.yaml） | SKILL.md、worker.md 及 19 个 playbooks/*.md [cursor_task / cursor_team_kit / scope_autonomy / macOS_cleanup] | 递归适配 SKILL.md、worker.md 与 19 个 playbooks 的 Orca 工作树调度、范围边界、提交/PR 授权门禁与可选依赖降级 | 洁净室构建+校验通过；本机待测 |
| `reframe` | 专业术语转换 | Lauren Tan (poteto) | **B** | 是 | 1 | 无 | 仅生成中文 agents/openai.yaml + allow_implicit_invocation: false | 静态+构建通过；本机待测 |
| `sharpen` | 提示词优化 | Lauren Tan (poteto) | **B** | 是 | 1 | 无 | 仅生成中文 agents/openai.yaml + allow_implicit_invocation: false | 静态+构建通过；本机待测 |
| `statechart` | 状态机验证 | Lauren Tan (poteto) | **B** | 是 | 56（上游 498 排除 443 个 scripts/test/ 纯测试文件 + openai.yaml） | SKILL.md:L83; scripts/backends/report.ts:L95 | 保留全部 55 个运行时文件（排除零运行时引用的 scripts/test/），生成中文 agents/openai.yaml | 洁净室构建+Node 22 TLA+/Lean 4 端到端实测通过；本机待测 |
| `why` | 历史设计溯源 | Lauren Tan (poteto) | **B** | 是 | 1 | 无 | 仅生成中文 agents/openai.yaml + allow_implicit_invocation: false | 静态+构建通过；本机待测 |

## 重点 C 类与 D 类技能说明

### `claude-handoff`（Claude 后台交接 · D 类）
- **上游路径**：`skills/in-progress/claude-handoff` @ `61703f8f71d6`
- **风险位置**：无
- **受影响客户端**：全部非 Claude Code 客户端
- **最小适配方案**：保留 Claude Code 专属实现（依赖 claude --bg）
- **依赖项**：claude CLI (--bg, agents)

### `diagnosing-bugs`（疑难缺陷定位 · C 类）
- **上游路径**：`skills/engineering/diagnosing-bugs` @ `61703f8f71d6`
- **风险位置**：SKILL.md:L20 [shell_unix], SKILL.md:L35 [shell_unix], scripts/hitl-loop.template.sh:L1 [shell_unix], scripts/hitl-loop.template.sh:L7 [shell_unix]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：新增 scripts/hitl-loop.template.ps1 并在 SKILL.md 补注
- **依赖项**：scripts/hitl-loop.template.sh, scripts/hitl-loop.template.ps1

### `git-guardrails-claude-code`（Git 危险操作护栏 · D 类）
- **上游路径**：`skills/misc/git-guardrails-claude-code` @ `61703f8f71d6`
- **风险位置**：SKILL.md:L2 [claude_tools_hooks], SKILL.md:L8 [claude_tools_hooks], SKILL.md:L35 [shell_unix], scripts/block-dangerous-git.sh:L1 [shell_unix], scripts/block-dangerous-git.sh:L4 [shell_unix], SKILL.md:L3 [git_ops]
- **受影响客户端**：全部非 Claude Code 客户端
- **最小适配方案**：保留 Claude Code 专属实现；Windows 需 Git Bash + jq
- **依赖项**：scripts/block-dangerous-git.sh, jq, Claude Code PreToolUse

### `wizard`（人工操作向导脚本 · C 类）
- **上游路径**：`skills/engineering/wizard` @ `61703f8f71d6`
- **风险位置**：SKILL.md:L3 [shell_unix], SKILL.md:L8 [shell_unix], template.sh:L1 [shell_unix], template.sh:L15 [shell_unix], template.sh:L71 [cursor_task]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：在 SKILL.md 补注 Windows Git Bash/WSL 运行说明
- **依赖项**：template.sh, bash, gh (optional)

### `arena`（多方案竞争 · C 类）
- **上游路径**：`pstack/skills/arena` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L17 [cursor_task], SKILL.md:L28 [cursor_task], SKILL.md:L17 [cursor_paths], SKILL.md:L28 [cursor_paths], SKILL.md:L17 [models], SKILL.md:L28 [models]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：解耦 ~/.cursor/rules/pstack-models.mdc、/tmp 与范围外 principle-* 依赖
- **依赖项**：git worktree, host parallel subagents, poteto-mode (optional)

### `benchmark-checklist`（性能测试审查 · C 类）
- **上游路径**：`pstack/skills/benchmark-checklist` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L17 [shell_unix], SKILL.md:L21 [shell_unix]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：保留 Unix 命令并补注 Windows PowerShell/ETW 等效命令
- **依赖项**：OS profiling tools

### `blast-radius`（修改影响分析 · C 类）
- **上游路径**：`pstack/skills/blast-radius` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L13 [shell_unix], SKILL.md:L35 [shell_unix]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：将 unslop 标注为可选并内联简洁写作要求
- **依赖项**：arena (optional), unslop (out-of-scope, optional)

### `correct`（重复错误防范 · C 类）
- **上游路径**：`pstack/skills/correct` @ `6ddd43568b1b`
- **风险位置**：无
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：补齐提交与指令文件修改的宿主权限/用户授权约束
- **依赖项**：git, CI/lint/typecheck

### `create-verification-skill`（生成验收技能 · C 类）
- **上游路径**：`pstack/skills/create-verification-skill` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L9 [cursor_paths], SKILL.md:L25 [cursor_paths], SKILL.md:L17 [shell_unix], SKILL.md:L27 [shell_unix], references/feature-map-example/README.md:L8 [shell_unix], references/feature-map-example/search.md:L3 [shell_unix]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：将生成路径解耦为宿主项目技能目录 / Magpie Library
- **依赖项**：references/feature-map-example/*, maintain-verification-skill

### `how`（实现原理分析 · C 类）
- **上游路径**：`pstack/skills/how` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L11 [cursor_task], SKILL.md:L15 [cursor_task]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：将 Cursor Task/subagent_type 改为宿主授权的独立只读子代理
- **依赖项**：host read-only subagent

### `interrogate`（对抗式审查 · C 类）
- **上游路径**：`pstack/skills/interrogate` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L17 [cursor_task], SKILL.md:L3 [shell_unix], SKILL.md:L25 [shell_unix]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：解耦 generalPurpose 与 Cursor 规则名，复用已适配的 arena 与 in-your-own-words
- **依赖项**：arena, in-your-own-words, git worktree

### `maintain-verification-skill`（维护验收技能 · C 类）
- **上游路径**：`pstack/skills/maintain-verification-skill` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L25 [cursor_paths]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：支持多宿主项目技能目录发现 verify-* 技能
- **依赖项**：create-verification-skill, host read-only subagents

### `poteto-mode`（Poteto 工程模式 · C 类）
- **上游路径**：`pstack/skills/poteto-mode` @ `6ddd43568b1b`
- **风险位置**：SKILL.md:L20 [cursor_task], SKILL.md:L86 [cursor_task], playbooks/prototype.md:L14 [cursor_task], SKILL.md:L88 [cursor_paths], playbooks/eval.md:L22 [cursor_paths], playbooks/session-pickup.md:L5 [cursor_paths]
- **受影响客户端**：非 Cursor 客户端 / Windows 原生 PowerShell
- **最小适配方案**：递归适配 `SKILL.md`、`worker.md` 与 19 个 `playbooks/*.md`（对齐宿主工作树分配、严禁 Worker 擅自扩范围或提带外 PR、补齐提交/推送/合并授权门禁、兼容 Windows 临时目录与工作树巡检、标注 30+ 范围外可选依赖优雅降级）
- **依赖项**：worker.md, playbooks/*, scripts/*, out-of-scope: 24 principle-*, architect, swarm, unslop, technical-writing, no-comments, show-me-your-work, figure-it-out, setup-pstack, cursor-team-kit
