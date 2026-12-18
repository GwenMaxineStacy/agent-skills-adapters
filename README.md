# agent-skills-adapters

面向 Windows 多 Agent 开发环境（Codex、Claude Code、Google Antigravity、AGY CLI、Pi、Orca、Magpie Library）的跨 Agent Skills 兼容适配与中文显示优化仓库。

## 项目用途

对 **Matt Pocock**（39 个技能）和 **Lauren Tan / poteto**（14 个技能）共 **53 个**官方 Agent Skills 进行：
1. **完整兼容性审计**：逐项排查 Cursor/Claude 专属命令、路径、模型名、权限越界与 Windows 平台差异（详见 [`reports/audit-53-skills.md`](reports/audit-53-skills.md)）。
2. **最小可审查补丁**：仅对 11 个存在真实兼容性问题的技能打上最小 unified diff 补丁，40 个通用技能正文与官方上游字节级一致，2 个 Claude Code 专属技能保留专属定位。
3. **中文显示与模型语义隔离（重点适配 Orca + Codex）**：独立维护 53 个技能的简体中文名称与简介，无损写入 `agents/openai.yaml`（`display_name` 为中文名称，`short_description` 为 `中文名称｜中文简介`，利用 Orca 对 Codex `skills/list` 的 `interface.shortDescription` 优先读取机制，在保留英文技能 ID 与官方英文 `SKILL.md` 的前提下让 Orca 技能选择器直接显示完整中文信息），同时自动生成全量中文速查表 [`docs/CHEATSHEET.zh-CN.md`](docs/CHEATSHEET.zh-CN.md)。
4. **可复现构建与自动维护**：通过 `scripts/` 实现固定版本校验、原子构建、16 项静态校验、单元测试与一键回滚，并配合 Gemini 每日定时任务持续跟踪上游。

## 官方上游与当前基线

| 上游作者 | 官方仓库 | 默认分支 | 当前锁定提交 SHA | 纳入数量 | 许可证 |
|---|---|---|---|---:|---|
| **Matt Pocock** | [mattpocock/skills](https://github.com/mattpocock/skills) | `main` | `61703f8f71d6` | 39 | MIT (`licenses/MATT-POCOCK-MIT.txt`) |
| **Lauren Tan (poteto)** | [cursor/plugins (`pstack`)](https://github.com/cursor/plugins/tree/main/pstack) | `main` | `6ddd43568b1b` | 14 | MIT (`licenses/LAUREN-TAN-PSTACK-MIT.txt`) |

> `tdd` 与 `teach` 统一采用 Matt Pocock 版本。

## 两套技能的职责区别

- **Matt Pocock 技能包（39 个）**：偏重**软件工程全生命周期的标准化方法论**——从需求拷打（`grill-me` / `grilling`）、领域建模（`domain-modeling`）、深模块架构（`codebase-design`）、规约与工单拆解（`to-spec` / `to-tickets`）、红绿重构（`tdd`）、复现回路排障（`diagnosing-bugs`）到软件工厂设计（`software-factory`）与文档/写作体系（`perfect-docs` / `writing-for-agents`）。
- **Lauren Tan `pstack` 技能包（14 个）**：偏重**高强度验证、深度探索与对抗式把关**——查实现原理（`how`）、查历史决策（`why`）、提纯需求与专业术语（`sharpen` / `reframe`）、多候选并行竞争（`arena`）、只认实测复现的对抗审查（`interrogate`）、diff 外破坏面证明（`blast-radius`）、防假加速压测审查（`benchmark-checklist`）、真实运行验收技能生成/维护（`create-verification-skill` / `maintain-verification-skill`）以及 TLA+/Lean 4 形式化状态机检查（`statechart`）。

## 快速查阅与文档导航

- **全部 53 个技能中文速查表（按 15 类场景与易混淆对比）**：[`docs/CHEATSHEET.zh-CN.md`](docs/CHEATSHEET.zh-CN.md)
- **全部 53 个技能兼容性审计报告**：[`reports/audit-53-skills.md`](reports/audit-53-skills.md)
- **7 大客户端中文显示与 Magpie 能力对照表**：[`reports/client-localization-matrix.md`](reports/client-localization-matrix.md)
- **依赖关系、缺失依赖与上游新增技能分析**：[`reports/dependencies-report.md`](reports/dependencies-report.md)
- **5 级验证状态报告**：[`reports/verification-report.md`](reports/verification-report.md)
- **Magpie Library 私有仓库接入与推荐来源**：[`docs/MAGPIE-INTEGRATION.md`](docs/MAGPIE-INTEGRATION.md)
- **Windows 本机验收清单与本机 Agent 验收提示词**：[`docs/WINDOWS-ACCEPTANCE.md`](docs/WINDOWS-ACCEPTANCE.md)
- **上游同步与回滚操作手册**：[`docs/UPDATE-AND-ROLLBACK.md`](docs/UPDATE-AND-ROLLBACK.md)
- **Gemini 每日定时任务独立提示词**：[`docs/GEMINI-SCHEDULED-PROMPT.md`](docs/GEMINI-SCHEDULED-PROMPT.md)

## 安装与更新方式

推荐通过 **Magpie Library** 从本私有仓库的 `skills/` 目录统一安装、分配与更新（无需公开仓库，使用最小只读 `GITHUB_TOKEN` 或 SSH 认证）。详细命令与推荐安装来源见 [`docs/MAGPIE-INTEGRATION.md`](docs/MAGPIE-INTEGRATION.md)。

本地重新构建与校验：

```bash
python3 scripts/build.py --upstream-cache ../_upstream_cache
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

## 兼容性说明

- **40 个 B 类技能**：正文与上游 100% 一致，跨所有目标客户端可用，Codex 额外获得原生中文 UI 名称与简介。
- **11 个 C 类技能**：已解除 Cursor `Task`/模型配置/硬编码 `.cursor/skills/` 依赖，补充 Windows PowerShell 脚本（`diagnosing-bugs`）与诊断命令（`benchmark-checklist`），并对齐宿主权限边界。
- **2 个 D 类技能**（`git-guardrails-claude-code`、`claude-handoff`）：强依赖 Claude Code 专属机制，保留专属定位，建议在 Magpie 中仅分配给 `claude-code`。

## 自动更新、定时任务与回滚

- **定时任务**：由 Gemini 每日定时任务在 `Asia/Shanghai` 每天上午 `09:00` 检查两个上游仓库，发现变化后在独立候选分支运行构建、校验与 `code-review` 并创建/更新 PR，**稳定分支 `main` 始终由人工确认合并**。
- **回滚**：本地可执行 `python3 scripts/build.py --rollback`；线上已合并版本使用 `git revert` 回退至上一个稳定 Tag（详见 [`docs/UPDATE-AND-ROLLBACK.md`](docs/UPDATE-AND-ROLLBACK.md)）。

## 常见问题

1. **为什么在 Claude Code / Antigravity / Pi / Magpie UI 中没有直接显示中文名？**
   源码核实表明，目前仅 OpenAI Codex 原生支持 UI 专用的 `agents/openai.yaml`（不发送给模型）。为避免污染其他客户端的模型触发语义，本仓库默认保持 `SKILL.md` 英文原样，并提供 [`docs/CHEATSHEET.zh-CN.md`](docs/CHEATSHEET.zh-CN.md) 速查。
2. **如果我在本机手动修改了 Magpie 里的技能文件会怎样？**
   Magpie 的批量更新与自动更新会自动跳过被本地修改过的技能以防覆盖；请始终通过本仓库的 `patches/` 或 `locales/` 提交修改。
3. **为什么 `poteto-mode` 提到的 `principle-*` 技能没有一起安装？**
   `poteto-mode/SKILL.md` 已内联全部 24 条原则的核心定义，补丁已将其标记为可选参考，避免把 24 个原子原则全部塞进技能选择器造成噪音。
