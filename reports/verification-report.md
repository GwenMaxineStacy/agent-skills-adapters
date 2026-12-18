# 验证报告（严格区分 5 级验证状态）

> 报告生成时间：2026-12-18（Asia/Shanghai）。本报告严格区分静态检查、模拟测试、真实运行测试、真实客户端集成测试与尚未验证项，不将静态或模拟结果冒充真实客户端通过。

## 1. 验证等级总览

| 验证等级 | 状态 | 范围与证据 |
|---|---|---|
| **1. 静态检查** | **已通过** | `python3 scripts/validate.py` 退出码 `0`：全部 53 个技能目录齐全、ID 唯一、YAML Frontmatter 解析正常、`agents/openai.yaml` 中文显示字段与 `allow_implicit_invocation` 策略一致、非代码相对链接全部存在、40 个 B 类技能正文与上游 SHA-256 100% 一致、11 个 C 类补丁均有说明、2 份 MIT 许可证完整、无凭据泄露。 |
| **2. 模拟/自动化构建测试** | **已通过** | `python3 -m unittest discover -s tests -v` 全部 7 项通过：`openai.yaml` 无损合并、`disable-model-invocation` 镜像、Frontmatter 畸形拒绝、严格补丁失败保护（不覆盖原目录）、中文与空格路径兼容、确定性重复构建哈希一致、`.skills.last-good` 原子回滚。 |
| **3. 云端真实运行测试** | **已通过** | 云端 Linux VM 已验证：`git clone` 拉取两个官方上游、`scripts/sync_upstream.py --fetch --json` 真实比对 SHA 与文件哈希、`scripts/build.py` 全量构建 53 技能并生成 `docs/CHEATSHEET.zh-CN.md`、本机已安装 Matt `writing-for-agents` 与上游字节级一致核对、GitHub 私有仓库推送与定时任务受控演练。 |
| **4. 真实客户端集成测试（Windows 本机）** | **尚未验证** | 云电脑不具备你的 Windows 本机环境（Magpie Library、Codex、Claude Code、Antigravity、AGY CLI、Pi、Orca）。已输出最小验收清单与可直接执行的本机 Agent 验收提示词（见 `docs/WINDOWS-ACCEPTANCE.md`）。 |
| **5. 定时任务首次真实触发** | **已创建并完成受控演练；首次定时触发待次日 09:00 观测** | 已创建 Gemini 每日定时任务“Agent Skills 每日上游更新与兼容性检查”（每天 09:00 左右 `Asia/Shanghai` 执行，状态 Active，无重复任务），并完成受控演练；首次定时自动触发将于次日 09:00 执行。 |

## 2. 重点修改技能的行为验证矩阵

| 技能 | 关键改造点 | 当前验证级别 | 本机实测验收标准（见 `docs/WINDOWS-ACCEPTANCE.md`） |
|---|---|---|---|
| `how` | 去除 Cursor `Task`/`generalPurpose` 硬编码，改为宿主授权独立只读子代理 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在 Codex/Orca 中调用 `how`，确认只读探索不改文件，且缺少子代理时如实声明不假扮。 |
| `why` | B 类（正文零改动，仅增中文 `openai.yaml`） | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在含 Git 历史的仓库调用 `why`，确认基于真实 `git log` 解释设计决策并标注推断。 |
| `arena` | 解耦 Cursor 模型配置与 `/tmp`，改为宿主路由与 OS 临时目录/worktree | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在支持并行子代理的环境中调用 `arena`，验证独立工作树输出、跨厂商评判或单模型如实声明。 |
| `interrogate` | 解耦 `generalPurpose`，复用适配后的 `arena` 与 `in-your-own-words` | 1. 静态 + 2. 构建通过；4. **尚未验证** | 故意引入一个边界 Bug，确认 `interrogate` 仅保留实际运行复现的缺陷并丢弃空泛评论。 |
| `create-verification-skill` | 解耦 `.cursor/skills/verify-<app>/` 硬编码 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在测试仓库调用，确认未强写 `.cursor/skills/`，而是按宿主项目技能约定生成并实跑取证。 |
| `maintain-verification-skill` | 解耦 `.cursor/skills/verify-*/` 发现路径 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 故意让功能地图一项路由过时，确认能识别文档漂移且不修改产品代码。 |
| `benchmark-checklist` | 保留 Unix 命令并补注 Windows PowerShell/ETW 等效命令 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 给出一份含死代码消除或单次采样的伪压测，确认按 7 项检查判定为不可信/inconclusive。 |
| `correct` | 补充尊重宿主 Git 提交与全局指令文件修改权限的约束 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在含重复错误历史的仓库调用，确认优先提出架构/类型/Lint 方案，未经授权不自动提交或改全局规则。 |
| `poteto-mode` | 解耦 Cursor `poteto-agent`/越权外部动作，标注范围外可选依赖 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在未安装 `principle-*` 的环境下按 `bug-fix` 剧本执行，确认不因缺外部技能报错且遵守宿主审批门禁。 |
| `diagnosing-bugs` | 新增原生 Windows `scripts/hitl-loop.template.ps1` | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在 Windows PowerShell 7 / 5.1 中测试 `hitl-loop.template.ps1` 语法及 `KEY=VALUE` 输出。 |
| `wizard` | 补注 Windows Git Bash/WSL 运行说明 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 在 Windows Git Bash 中验证 `bash -n template.sh` 通过。 |
| `git-guardrails-claude-code` | D 类保留 Claude Code 专属定位 | 1. 静态 + 2. 构建通过；4. **尚未验证** | 仅在 Claude Code 环境测试 `echo '{"tool_input":{"command":"git push origin main"}}' | ./block-dangerous-git.sh` 返回退出码 2。 |
