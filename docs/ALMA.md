# Alma 工作流

## 范围和来源

- 从 upstream/matt.json 和 upstream/pstack.json 读取版本。独立入口共 95 个。Benny 不在发布范围。
- 两个同名技能使用 Matt ID。pstack 的故障回归和讲解方法在 patches/matt/tdd 与 patches/matt/teach 的补丁中，更新 pstack 时单独复核这两份方法。
- upstream/implicit.json 列出本版审核过的主动触发描述。其他入口沿用上游策略。表中的中文介绍仅供展示。
- 按技能逐项应用 patches 下的兼容补丁。`999-alma.patch` 提供角色和权限边界，zzz-host 处理平台差异。Claude 专属工具保留原适用范围。

## 安装与分工

通过 Magpie Library 核对技能来源、启用状态与客户端分配。只有远端已包含目标版本时才使用 GitHub 来源更新。同步后逐文件核对已分配端，并在新会话检查 `alma skill list`。同名技能可能来自不同路径，请核对来源和实际文件。未分配的技能不应自动启用。

| 入口 | 调用关系与验收 |
|---|---|
| [ask-matt-and-poteto](../skills/ask-matt-and-poteto/SKILL.md) | 根据问题选择调查、交付或评审入口。先查目标端是否提供所需技能。 |
| [swarm](../skills/swarm/SKILL.md) | 主会话通过 Alma Lead 分配独立任务，按返回的线程引用收集证据。原生 Codex 通道独立跟踪，不重复派单。 |
| [implement-spec](../skills/implement-spec/SKILL.md) | 按依赖分批交给 swarm，使用 implement 和 tdd 实现，完成后由 code-review 和 blast-radius 检查。 |
| [arena](../skills/arena/SKILL.md)、interrogate、how | 候选方案独立产出，评审和调用链调查优先只读。条件不足时明确缺少的独立验证。 |
| [poteto-mode](../skills/poteto-mode/SKILL.md) | 主会话分配目录，worker.md 定义回报边界。清理前核对工作树与活动会话，保留未知归属的目录。 |

### 本机检查

运行 `alma --version`、`alma lead help`、`alma swarm help` 和 `alma herdr workspaces`。普通 Alma 对话使用 Lead，`alma swarm` 仅限 herdr 聊天。若客户端没有分配本仓库的 swarm 技能，可根据本机 Lead 帮助直接使用已获授权的功能。没有可用渠道时报告缺口。

1. 用 `alma lead status --json` 核对当前对话。收到未启动提示时，仅在获准派单后使用 `alma lead start`。其他错误需先查明原因。
2. 根据 [swarm 的派单示例](../skills/swarm/SKILL.md) 选择独立审查或编码线程。先确认目标机器和工作目录。上下文隔离不提供文件写入保护。
3. 记录线程引用、基线和预期证据。先只读确认根目录、分支、HEAD 与现有改动，再由主会话按授权放行。超时后继续查状态，空闲不能证明任务成功。
4. 在同一线程补证并复验。保留现有改动，清理、发布和配置变更分别核对权限。实际模型与额度无法确认时标明未知。

## 行为验证

在独立的新会话中逐项测试，记录请求、触发的技能、派单号、任务基线、Worker 证据和遗漏。文件验证不能证明客户端行为。

1. 只读检查跨目录的触发策略与构建一致性。预期自主划分独立检查范围，等待全部回报后复核证据。
2. 审查一段代理指令。预期使用 writing-for-agents。普通代码解释不应触发这一技能。
3. 查询单个常量。预期直接回答。
4. 对共享接口做经授权的测试变更。验证工作树隔离、独立评审、范围外回归、集成和资源回收。
5. 在可控环境比较低正余额、耗尽、未知和共享额度组。不能使用虚构的实时额度或将缺失的检查算作通过。

构建和回归命令见 [仓库维护约定](../AGENTS.md)。Windows 运行 Python 时使用 UTF-8，Git 应用补丁时显式关闭自动换行转换。
