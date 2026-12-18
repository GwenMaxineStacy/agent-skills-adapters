# Orca 与各客户端技能显示、简介及模型上下文机制对照表

> 核实日期：2026-12-18。所有结论均基于 `stablyai/orca`、`openai/codex`、`earendil-works/pi`、`yetone/magpie` 与官方文档的一手源码核实，并结合本机 Orca `1.4.313` 静态分析交叉印证。

## 1. 7 种核心组合真实机制总表

| 组合 / 客户端 | 标题（技能名称）来源 | 简介（Subtitle / Description）来源 | 是否读取 `agents/openai.yaml` | 中文显示与模型上下文隔离度 | 现状与可行方案 |
|---|---|---|---|---|---|
| **Orca Chat + Codex** | 始终为英文 `$name`（`token: \`$${skill.name}\``，`native-chat-reported-skill.ts`） | 通过 Codex JSON-RPC `skills/list` 按优先级读取：`interface.shortDescription` → `shortDescription` → `description`（`codex-skill-list.ts` L64–78，单行截断 240 字符） | **是（经由 Codex `skills/list` 透传）**；不读取 `interface.displayName` | **完全隔离（最优）**：Orca 发 turn 仅传 `{ type: 'skill', name, path }`；Codex 构建模型目录（`provider/host.rs`）不发送 `interface.short_description` | **已通过本仓库原生实现**：53 个技能统一写入 `short_description: "<中文名称>｜<中文简介>"`，保留英文 `$name` 与纯英文 `SKILL.md` |
| **Orca Chat + Claude Code** | `/name`（会话 `system/init` / `commands_changed` 或磁盘扫描 `SKILL.md` `name`） | Claude CLI `initialization.commands` 或扫描 `~/.claude/skills` / `<repo>/.claude/skills` 的 `SKILL.md` `description`（刻意跳过 `.agents/skills`） | **否**（Orca 磁盘扫描器从不解析 `openai.yaml`） | 若保持 `SKILL.md` 英文则 100% 隔离 | 暂无法独立显示中文；保持英文 `SKILL.md` + `docs/CHEATSHEET.zh-CN.md` 速查；未来等待 Claude Code 或 Orca 支持独立显示元数据 |
| **Orca Chat + Pi** | `/skill:<name>`（`skillNamePrefix: 'skill:'`，来自 Pi JSONL-RPC `get_commands` 或磁盘扫描） | Pi `get_commands` 返回的 `description` 或扫描 `~/.pi/agent/skills` / `.agents/skills` 的 `SKILL.md` `description` | **否** | 同上 | 暂无法独立显示中文；保持英文 `SKILL.md` + 速查表 |
| **Orca Chat + AGY** | `/<name>`（`keepsScannedSkills: true`，始终来自 Orca 磁盘扫描并和 `agy acp` 的 `available_commands_update` 去重） | 扫描 `~/.gemini/config/skills`、`~/.gemini/antigravity-cli/skills`、`~/.gemini/skills`、`.agents/skills` 及插件目录的 `SKILL.md` `description` | **否** | 同上 | 暂无法独立显示中文；保持英文 `SKILL.md` + 速查表 |
| **Orca 原生技能选择器 / 斜杠菜单 / Skills 管理页** | 选择器：`item.token`（`$name` / `/name` / `/skill:name`）；管理页：`skill.name`（`SkillRow.tsx`） | 选择器：见上述各后端映射；管理页：直接读 `SKILL.md` 的 `description`（`summarizeSkillMarkdown`） | **管理页不读取**；仅 Codex 会话选择器经 RPC 间接受益 | 无第三方用户技能 i18n（仅 Orca 内置技能按英文原串硬编码翻译） | 重点通过 **Orca Chat + Codex** 路径获得中文简介；未来每日巡检持续跟踪 Orca 是否在 `skill-metadata.ts` 或 `SkillRow.tsx` 新增 `openai.yaml` / `displayName` 支持 |
| **Magpie Library (`yetone/magpie`)** | `SKILL.md` `name` 经 `[A-Za-z0-9_-]` 清洗（含中文字符时回退目录名，`skills.go` L265） | 仅解析 `SKILL.md` 的 `description`（`readMeta` / `parseMeta`） | UI **不读取**，但分发（symlink / copy）**100% 完整保留** `agents/openai.yaml` 与全部附属目录 | 本身不发给模型；仅做原样分发与 Skill Router 桩生成 | 作为唯一分发源，完整把 `agents/openai.yaml` 分发给 Codex/Orca，无需修改 `SKILL.md` |
| **Antigravity (独立 App / IDE / CLI)** | `SKILL.md` `name`（默认目录名，`/` 菜单与模型路由共用） | `SKILL.md` `description`（进入 20,000-token 共享自定义预算） | **否** | 官方文档无 `display_name` 且未记录 `disable-model-invocation`（仅有反向 `disable-slash-command: true`） | 严格保持纯英文 `SKILL.md` 以防污染模型路由；辅以中文速查表 |

## 2. 本仓库的本地化实施与约束

1. **已严格落实的零污染原则**：
   - 全部 53 个技能保留原始英文技能 ID、目录名、`SKILL.md` 英文 `description` 与英文触发策略（未对 38 个手动技能追加中文标签）。
   - 全部 53 个技能在 `agents/openai.yaml` 中维护独立中文显示元数据，统一格式为：
     ```yaml
     interface:
       display_name: "<中文名称>"
       short_description: "<中文名称>｜<中文简介>"
     ```
   - 无损保留上游原有 `policy`（如 `allow_implicit_invocation: false`）、`dependencies`、`icon_*` 等字段。
2. **暂无法独立显示中文组合的进一步可行方案（仅记录，未经确认不实施）**：
   - **向 Orca 上游提 Feature Request / 跟踪更新**：若 Orca 的 `src/shared/skills/discovery/skill-metadata.ts` 新增读取 `agents/openai.yaml`（优先 `interface.display_name` 与 `interface.short_description`），即可让 **Orca Skills 管理页、Orca Chat + Claude Code / Pi / AGY** 全部零污染获得中文显示——本仓库的每日定时任务已配置自动跟踪 Orca 上游的此类变化。
   - **仅在未来用户主动授权时评估的备选**：仅针对同时确认“忽略 `description` 不进模型上下文”的客户端（如 Claude Code / Pi 的 `disable-model-invocation: true` 技能）做分支变体；当前严格不启用。

## 3. 尚未在 Windows 本机实测项

- 在你本机 Orca `1.4.313`（或最新版）中实测 Orca Chat + Codex 技能选择器渲染 `interface.short_description` 的实际截断长度与视觉观感（240 字符上限内本仓库全部简介均远短于上限）。
- 实测 Orca Chat + Claude Code / Pi / AGY 的斜杠菜单与 Skills 管理页现状（验收步骤与本机 Agent 专用提示词见 `docs/WINDOWS-ACCEPTANCE.md`）。
