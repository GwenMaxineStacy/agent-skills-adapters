> 历史 53 项基线。当前 97 项发布范围与验证方式见 [Orca 版说明](../docs/ORCA.md)。

# 依赖关系、范围外缺失依赖与上游新增技能报告

> 基线：`mattpocock/skills` @ `61703f8f71d6`（39/39 全量纳入）、`cursor/plugins` (`pstack`) @ `6ddd43568b1b`（14/60 纳入）。

## 1. 维护范围内的内部技能依赖

| 技能 | 依赖的范围内技能 | 依赖性质 | 状态 |
|---|---|---|---|
| `interrogate` | `arena`, `in-your-own-words` | 直接工作流依赖 | 完整（均已纳入并适配） |
| `blast-radius` | `arena`（可选，大改动时） | 可选增强 | 完整 |
| `arena` | `poteto-mode`（可选，推理等级参考） | 可选参考 | 完整 |
| `create-verification-skill` | `maintain-verification-skill` | 后续维护推荐 | 完整 |
| `maintain-verification-skill` | `create-verification-skill` | 无目标时引导 | 完整 |
| `grill-me`, `grill-with-docs` | `grilling`, `domain-modeling` | 直接调用/沉淀 | 完整 |
| `implement-spec` | `to-spec`, `to-tickets` | 上下游流水线 | 完整 |
| `ask-matt` | 全部 Matt 工程技能 | 路由指引 | 完整 |

## 2. 维护范围外的缺失技能与外部依赖

以下技能/工具被纳入维护的技能提及，但**不在当前 53 技能清单内**（严格遵守“未经确认不得擅自扩大维护范围”）：

| 触发技能 | 缺失的外部技能 / 插件 | 原用途 | 缺失影响与当前处理 |
|---|---|---|---|
| `poteto-mode` | 24 个 `principle-*` 技能（如 `principle-laziness-protocol`、`principle-prove-it-works` 等） | 详细展开 `poteto-mode/SKILL.md` 已列出的 24 条工程原则 | **低影响**：`poteto-mode/SKILL.md` 第 35–72 行已包含每条原则的核心定义与触发场景；补丁已标明缺失时直接遵循内联定义，无需强读叶节点。 |
| `poteto-mode` | `architect`, `swarm`, `unslop`, `technical-writing`, `no-comments`, `show-me-your-work`, `figure-it-out`, `setup-pstack` | 跨函数边界设计、批量并行修改、去 AI 味、文档写作、去注释、长任务汇报、通用兜底、Cursor 模型配置 | **中影响**：核心开发/审查/验证 playbook 仍可独立运行；其中 `setup-pstack` 仅服务 Cursor 规则文件，在你的 Orca + Magpie 环境中**不需要**。若常用 `poteto-mode`，建议后续评估是否单独增补 `unslop` 和 `architect`。 |
| `poteto-mode` | `cursor-team-kit` 插件（`/deslop`, `control-ui`, `control-cli`） | Cursor 内部团队插件，用于提交前去废话与 UI/CLI 控制 | **Cursor 内部私有/专属依赖**：已通过补丁标注为可选外部工具；在你的环境中由 Browser Subagent / Computer Subagent 与项目验收技能替代。 |
| `blast-radius` | `unslop` | 输出报告去废话 | **极低影响**：补丁已改为“若已安装则用 `unslop`，否则直接保持简洁无废话输出”。 |
| `statechart` | `Node 22.18+` / `Bun` / `Deno`, `mise` + Java + TLC, Lean `v4.34.1`, `pele@1.9.0` | 运行 TLA+ 模型检查、Lean 4 证明审计与 SVG 渲染 | 外部工具链依赖（非技能依赖），首次使用 TLA+ 时需联网由 `mise` 安装 TLC 与 Java。 |
| `diagnosing-bugs` / `wizard` | Git Bash 或 WSL（`wizard`）；PowerShell 5.1/7（`diagnosing-bugs`） | 运行交互式复现或向导脚本 | `diagnosing-bugs` 已补充原生 Windows `.ps1`；`wizard` 保留 Bash 模板并标明 Windows 需 Git Bash/WSL。 |
| `git-guardrails-claude-code` | Claude Code `PreToolUse` Hook + `bash` + `jq` | 强制拦截危险 Git 命令 | 保留 D 类专属定位，不以提示词冒充硬拦截。 |

## 3. 上游范围外技能巡检（供后续决定，未擅自纳入）

- **Matt Pocock (`mattpocock/skills`)**：仓库当前共 **39** 个技能，与你的 39 技能清单 **100% 一致，无新增或遗漏**。
- **Lauren Tan (`cursor/plugins/pstack`)**：仓库当前共 **60** 个技能，除已纳入的 14 个外，其余 46 个分为：
  - **2 个刻意排除的重复技能**：`tdd`、`teach`（已按要求统一采用 Matt Pocock 版本）。
  - **24 个 `principle-*` 原子原则技能**：已在 `poteto-mode` 内联摘要覆盖，单独引入会显著增加技能列表噪音，**不建议纳入**。
  - **20 个独立工作流/辅助技能**：`architect`, `automate-me`, `bro`, `create-formal-verification-skill`, `figure-it-out`, `ketchup`, `ketchup-video`, `maintain-formal-verification-skill`, `make-bot-ui`, `no-comments`, `no-prose`, `poteto-help`, `recall`, `reflect`, `setup-pstack`, `show-me-your-work`, `swarm`, `technical-writing`, `typescript-best-practices`, `unslop`。
  - **最值得未来按需评估的候选（仅建议，待你决定）**：`unslop`（去 AI 味，被 `blast-radius` 与 `poteto-mode` 引用）、`architect`（跨模块接口设计）、`create-formal-verification-skill`（与 `statechart` 配套的形式化验证技能生成）。
