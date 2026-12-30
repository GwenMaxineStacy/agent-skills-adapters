# 客户端技能显示与调用核对

Alma 的 `alma skill list` 可用于检查来源、路径、名称、说明和启用状态。菜单的截断方式、中文显示效果和传入模型的内容需要在对应客户端实测。验收步骤见 [Alma 工作流](../docs/ALMA.md)。

## 已有客户端资料

以下两项沿用 2026-12-18 的历史记录，不能用作当前客户端的实测结论。

| 组合 / 客户端 | 标题（技能名称）来源 | 简介（Subtitle / Description）来源 | 是否读取 `agents/openai.yaml` | 中文显示与模型上下文隔离度 | 现状与可行方案 |
|---|---|---|---|---|---|
| **Magpie Library (`yetone/magpie`)** | `SKILL.md` `name` 经 `[A-Za-z0-9_-]` 清洗（含中文字符时回退目录名，`skills.go` L265） | 仅解析 `SKILL.md` 的 `description`（`readMeta` / `parseMeta`） | UI **不读取**，但分发（symlink / copy）**100% 完整保留** `agents/openai.yaml` 与全部附属目录 | 本身不发给模型；仅做原样分发与 Skill Router 桩生成 | 作为唯一分发源，完整把 `agents/openai.yaml` 分发给 已分配客户端，无需修改 `SKILL.md` |
| **Antigravity (独立 App / IDE / CLI)** | `SKILL.md` `name`（默认目录名，`/` 菜单与模型路由共用） | `SKILL.md` `description`（进入 20,000-token 共享自定义预算） | **否** | 官方文档无 `display_name` 且未记录 `disable-model-invocation`（仅有反向 `disable-slash-command: true`） | 严格保持纯英文 `SKILL.md` 以防污染模型路由；辅以中文速查表 |

## 显示字段

保留英文 ID，按本版清单核对触发策略和双语说明。中文展示字段放在 `agents/openai.yaml`，保留上游的策略、依赖和图标字段。

```yaml
interface:
  display_name: "<中文名称>"
  short_description: "<中文名称>｜<中文简介>"
```

Windows 端另见 [验收清单](../docs/WINDOWS-ACCEPTANCE.md)。
