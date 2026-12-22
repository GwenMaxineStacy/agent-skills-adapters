> 历史 53 项基线。当前 97 项发布范围与验证方式见 [Orca 版说明](../docs/ORCA.md)。

# 验证报告（严格区分 5 级验证状态）

> 报告更新时间：2026-12-19（Asia/Shanghai）。本报告严格区分静态检查、洁净室自动化构建测试、云端真实运行测试、真实客户端集成测试与定时任务真实触发状态，不将静态或模拟结果冒充真实客户端通过。

## 1. 验证等级总览

| 验证等级 | 状态 | 范围与证据 |
|---|---|---|
| **1. 静态与洁净室逐文件比对检查** | **已通过** | `python3 scripts/validate.py --upstream-cache ../_upstream_cache --require-upstream-cache --diff-base origin/main` 退出码 `0`：全部 53 个技能目录齐全、ID 唯一、40 位 Git SHA 与 64 位小写 SHA-256 格式完整、相对 `origin/main` 的清单哈希变更 100% 对应真实上游 Git diff、`agents/openai.yaml` 中文显示字段与 `allow_implicit_invocation` 策略一致、洁净室完整构建预期目录树与发布目录 `skills/` 及 `docs/CHEATSHEET.zh-CN.md` 逐文件 SHA-256 精确一致（任何补丁外意外文件改动均被拦截）、非代码相对链接全部存在、2 份 MIT 许可证完整、无凭据或个人信息泄露。 |
| **2. 自动化构建与回归测试套件** | **已通过** | `python3 -m unittest discover -s tests -v` 全部 **12 项**通过：覆盖 PR #1 63 位截断 SHA-256 回归拦截、补丁技能内部未打补丁配套文件篡改与多余文件拦截、程序化更新清单与无关技能哈希漂移拦截、`.release.last-good` 整套耦合状态（`skills/` + `upstream/` + `locales/` + `patches/` + `CHEATSHEET.zh-CN.md`）回滚与 `--restore-git-ref v1.0.0` 标签回滚、中文与空格路径兼容、确定性重复构建哈希一致。 |
| **3. 云端真实运行测试** | **已通过** | 云端 Linux VM + GitHub Actions Ubuntu Runner 已实跑验证：两个官方上游拉取与 `sync_upstream.py --update-manifests` 自动哈希计算、`build.py` 全量构建 53 技能（含 `poteto-mode` 主文件与 20 个配套文件递归补丁）、`wizard/template.sh` `bash -n` 语法校验，以及**精简后的 `skills/statechart` 发布包（排除 443 个纯测试文件后的 56 个文件）在 Node.js v22 下实跑 TLA+（`Login`、`CounterDeadlock`、`TwoPhase`）与 Lean 4（`Clean`、`WithSorry`）状态图/证明树转换与校验，输出 `report.md`、`chart.mmd`、`lemmas.mmd`、`proof.mmd` 与上游预期字节级一致**。 |
| **4. 真实客户端集成测试（Windows 本机）** | **尚未验证** | 云电脑不具备你的 Windows 本机环境（Magpie Library、Orca 1.4.313+、Codex、Claude Code、Antigravity、AGY CLI、Pi）。已修正 Windows 下 Magpie XDG 配置目录动态发现（`%USERPROFILE%\.config\magpie\library\skills\`）并输出可直接交给本机 Agent 的专项验收提示词（见 `docs/WINDOWS-ACCEPTANCE.md`）。 |
| **5. 定时任务首次真实触发** | **已触发并修复加固** | 每日 `09:00` 左右（`Asia/Shanghai`）定时任务已在 2026-12-19 自动触发并创建候选 PR #1；针对审查发现的 63 位哈希截断缺陷及每日全量校验要求，已补齐程序化哈希生成、无关哈希变更拦截、12 项回归测试，并将定时任务升级为**每天强制执行完整上游下载、全量重建与洁净室校验**。 |

## 2. 重点修改技能的行为验证矩阵

| 技能 | 关键改造点 | 当前验证级别 | 本机实测验收标准（见 `docs/WINDOWS-ACCEPTANCE.md`） |
|---|---|---|---|
| `how` | 去除 Cursor `Task`/`generalPurpose` 硬编码，改为宿主授权独立只读子代理 | 1–3 已通过；4 **尚未验证** | 在 Orca + Codex 中调用 `how`，确认只读探索不改文件，且缺少子代理时如实声明不假扮。 |
| `why` | B 类（正文零改动，仅增中文 `openai.yaml`） | 1–3 已通过；4 **尚未验证** | 在含 Git 历史的仓库调用 `why`，确认基于真实 `git log` 解释设计决策并标注推断。 |
| `arena` | 解耦 Cursor 模型配置与 `/tmp`，改为宿主路由与跨平台临时目录/worktree | 1–3 已通过；4 **尚未验证** | 在支持并行子代理的环境中调用 `arena`，验证独立工作树输出、跨厂商评判或单模型如实声明。 |
| `interrogate` | 解耦 `generalPurpose`，复用适配后的 `arena` 与 `in-your-own-words` | 1–3 已通过；4 **尚未验证** | 故意引入一个边界 Bug，确认 `interrogate` 仅保留实际运行复现的缺陷并丢弃空泛评论。 |
| `create-verification-skill` | 解耦 `.cursor/skills/verify-<app>/` 硬编码 | 1–3 已通过；4 **尚未验证** | 在测试仓库调用，确认未强写 `.cursor/skills/`，而是按宿主项目技能约定生成并实跑取证。 |
| `maintain-verification-skill` | 解耦 `.cursor/skills/verify-*/` 发现路径 | 1–3 已通过；4 **尚未验证** | 故意让功能地图一项路由过时，确认能识别文档漂移且不修改产品代码。 |
| `benchmark-checklist` | 保留 Unix 命令并补注 Windows PowerShell/ETW 等效命令 | 1–3 已通过；4 **尚未验证** | 给出一份含死代码消除或单次采样的伪压测，确认按 7 项检查判定为不可信/inconclusive。 |
| `correct` | 补充尊重宿主 Git 提交与全局指令文件修改权限的约束 | 1–3 已通过；4 **尚未验证** | 在含重复错误历史的仓库调用，确认优先提出架构/类型/Lint 方案，未经授权不自动提交或改全局规则。 |
| `poteto-mode` | **递归适配 `SKILL.md`、`worker.md` 与 19 个 `playbooks/*.md`**：对齐 Orca 工作树调度、禁止擅自扩范围/提带外 PR、补齐提交/推送/合并授权门禁、标注 30+ 范围外可选依赖降级 | 1–3 已通过；4 **尚未验证** | 在未安装 `principle-*` 的环境下按 `bug-fix` 或 `feature` 剧本执行，确认 Worker 严守分配工作树与范围边界，不越权自动提交或提 PR。 |
| `statechart` | B 类（排除 443 个纯测试语料 `scripts/test/`，发布 56 个运行时与配置文件） | 1–3 **已实跑 TLA+ / Lean 4 端到端转换验证**；4 **尚未验证** | 在 Windows Node 22.18+ 环境抽测 `statechart` CLI 入口与 Mermaid 转换输出。 |
| `diagnosing-bugs` | 新增原生 Windows `scripts/hitl-loop.template.ps1` | 1–3 已通过；4 **尚未验证** | 在 Windows PowerShell 7 / 5.1 中测试 `hitl-loop.template.ps1` AST 语法及 `KEY=VALUE` 输出。 |
| `wizard` | 同步上游 `349eb107` `.env` 重输修复并补注 Windows Git Bash/WSL 运行说明 | 1–3（含 `bash -n`）已通过；4 **尚未验证** | 在 Windows Git Bash 中验证 `bash -n template.sh` 与交互提示正常。 |
| `git-guardrails-claude-code` | D 类保留 Claude Code 专属定位 | 1–3 已通过；4 **尚未验证** | 仅在 Claude Code 环境测试 `block-dangerous-git.sh` 拦截危险 Git 命令返回退出码 2。 |
